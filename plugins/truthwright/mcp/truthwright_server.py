#!/usr/bin/env python3
"""Truthwright MCP server.

A zero-dependency (Python 3.10+ standard library only) Model Context Protocol
server that gives an AI assistant durable, deterministic state for a job search:

* the user's master profile and resume,
* a SQLite application tracker with validated status transitions,
* deterministic ATS keyword coverage,
* follow-up scheduling and pipeline statistics.

Transport: stdio, newline-delimited JSON-RPC 2.0.
Data directory: $TRUTHWRIGHT_HOME (default ~/.truthwright).
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import traceback
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

SERVER_NAME = "truthwright"
SERVER_VERSION = "1.0.0"
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")

STATUSES = (
    "new", "shortlisted", "applied", "interviewing", "offer",
    "rejected", "skipped", "withdrawn",
)
TERMINAL = {"rejected", "skipped", "withdrawn"}
# Allowed forward moves; any non-terminal status may also move to a terminal one.
TRANSITIONS: Dict[str, set] = {
    "new": {"shortlisted", "applied"},
    "shortlisted": {"new", "applied"},
    "applied": {"interviewing", "offer"},
    "interviewing": {"offer"},
    "offer": set(),
    "rejected": set(),
    "skipped": {"new"},      # allow un-skipping
    "withdrawn": set(),
}
DEFAULT_FOLLOW_UP_DAYS = 7

PROFILE_REQUIRED = ("name", "target_titles", "locations", "years_experience", "core_skills")


# --------------------------------------------------------------------------- #
# Storage
# --------------------------------------------------------------------------- #
def data_home() -> Path:
    raw = os.environ.get("TRUTHWRIGHT_HOME") or "~/.truthwright"
    home = Path(raw).expanduser().resolve()
    home.mkdir(parents=True, exist_ok=True)
    return home


def today() -> dt.date:
    override = os.environ.get("TRUTHWRIGHT_TODAY")  # used by tests
    return dt.date.fromisoformat(override) if override else dt.date.today()


def now_iso() -> str:
    return dt.datetime.now().replace(microsecond=0).isoformat()


class Store:
    def __init__(self, home: Optional[Path] = None) -> None:
        self.home = home or data_home()
        self.db = sqlite3.connect(str(self.home / "tracker.db"))
        self.db.row_factory = sqlite3.Row
        self._migrate()

    def _migrate(self) -> None:
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                dedupe_key    TEXT UNIQUE NOT NULL,
                url           TEXT,
                company       TEXT NOT NULL,
                title         TEXT NOT NULL,
                location      TEXT DEFAULT '',
                remote        TEXT DEFAULT '',
                source        TEXT DEFAULT '',
                posted_at     TEXT DEFAULT '',
                salary        TEXT DEFAULT '',
                description   TEXT DEFAULT '',
                score         INTEGER,
                verdict       TEXT DEFAULT '',
                why           TEXT DEFAULT '',
                gaps          TEXT DEFAULT '',
                status        TEXT NOT NULL DEFAULT 'new',
                applied_at    TEXT DEFAULT '',
                follow_up_at  TEXT DEFAULT '',
                contact       TEXT DEFAULT '',
                artifacts     TEXT DEFAULT '[]',
                notes         TEXT DEFAULT '',
                created_at    TEXT NOT NULL,
                updated_at    TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id     INTEGER NOT NULL REFERENCES jobs(id),
                at         TEXT NOT NULL,
                kind       TEXT NOT NULL,
                detail     TEXT DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
            """
        )
        self.db.commit()

    # -- profile ----------------------------------------------------------- #
    @property
    def profile_path(self) -> Path:
        return self.home / "profile.json"

    @property
    def resume_path(self) -> Path:
        return self.home / "master_resume.md"

    def load_profile(self) -> Dict[str, Any]:
        if self.profile_path.exists():
            return json.loads(self.profile_path.read_text(encoding="utf-8"))
        return {}

    def load_resume(self) -> str:
        return self.resume_path.read_text(encoding="utf-8") if self.resume_path.exists() else ""

    # -- jobs -------------------------------------------------------------- #
    def log(self, job_id: int, kind: str, detail: str = "") -> None:
        self.db.execute(
            "INSERT INTO events(job_id, at, kind, detail) VALUES (?,?,?,?)",
            (job_id, now_iso(), kind, detail),
        )

    def get(self, job_id: int) -> Optional[Dict[str, Any]]:
        row = self.db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return row_to_job(row) if row else None


def row_to_job(row: sqlite3.Row, brief: bool = False) -> Dict[str, Any]:
    job = dict(row)
    job.pop("dedupe_key", None)
    try:
        job["artifacts"] = json.loads(job.get("artifacts") or "[]")
    except json.JSONDecodeError:
        job["artifacts"] = []
    if brief:
        job.pop("description", None)
    return job


# --------------------------------------------------------------------------- #
# Normalisation & matching
# --------------------------------------------------------------------------- #
_COMPANY_SUFFIX = re.compile(
    r"\b(inc|llc|ltd|limited|pvt|private|gmbh|corp|corporation|co|plc|ag|bv|sa|pty)\b\.?", re.I
)
_TRACKING_PARAMS = re.compile(r"[?&](utm_[^=&]+|ref|refid|trk|trackingid|src|source)=[^&#]*", re.I)


def norm_text(value: str) -> str:
    value = (value or "").lower()
    value = re.sub(r"[^a-z0-9+#]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def norm_company(value: str) -> str:
    return norm_text(_COMPANY_SUFFIX.sub(" ", value or ""))


def norm_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    url = _TRACKING_PARAMS.sub("", url)
    url = re.sub(r"^https?://(www\.)?", "", url, flags=re.I)
    return url.rstrip("/?#&").lower()


def dedupe_key(company: str, title: str, location: str, url: str) -> str:
    # company|title|location is the stable identity; the same job is often
    # syndicated under several URLs, so URL is only a fallback.
    if company and title:
        return "ctl:" + "|".join([norm_company(company), norm_text(title), norm_text(location)])
    return "url:" + norm_url(url)


# Curated lexicon of multi-word and symbol-bearing terms that naive tokenising
# would split or drop. Single-word skills are discovered from the JD itself.
PHRASES = [
    "machine learning", "deep learning", "natural language processing", "computer vision",
    "large language models", "generative ai", "gen ai", "prompt engineering", "fine tuning",
    "retrieval augmented generation", "vector database", "feature engineering",
    "data engineering", "data pipelines", "data modeling", "data visualization",
    "statistical modeling", "time series", "a/b testing", "reinforcement learning",
    "mlops", "llmops", "ci/cd", "unit testing", "system design", "rest api", "rest apis",
    "microservices", "distributed systems", "event driven", "project management",
    "stakeholder management", "product management", "agile", "scrum",
    "google cloud", "amazon web services", "power bi", "spark streaming",
    "scikit-learn", "hugging face", "c++", "c#", ".net", "node.js", "next.js", "react native",
    "sql server", "big query", "bigquery", "aws lambda", "sagemaker", "bedrock", "vertex ai",
    "azure openai", "langchain", "langgraph", "llamaindex", "multi agent", "agentic ai",
]
STOPWORDS = set(
    """a about above across after again against all also am an and any are as at be because been
    before being below between both but by can could did do does doing down during each etc few for
    from further had has have having he her here hers him his how i if in into is it its itself just
    me more most my no nor not now of off on once only or other our ours out over own same she should
    so some such than that the their them then there these they this those through to too under
    until up very was we were what when where which while who whom why will with would you your
    yours role team work working company candidate candidates job position experience experienced
    years year strong ability able skills skill knowledge understanding including include includes
    preferred required requirements responsibilities responsible plus bonus good great excellent
    using use new across within will must may etc e g ie eg looking join help build building
    support supporting ensure across key level senior junior lead well based environment
    opportunity apply benefits salary equal employer status degree bachelor master related
    field fields minimum least one two three four five six seven eight nine ten other others
    us about hiring nice must know engineer engineers scientist scientists analyst developer
    manager specialist data day days per hour hours month months time full part remote hybrid
    onsite office location locations world global best fast growing growth mission impact
    """.split()
)
_TOKEN = re.compile(r"[a-z][a-z0-9+#./-]*[a-z0-9+#]|[a-z]")


_CAPITALISED = re.compile(r"(?<![.!?:\n]\s)(?<!^)\b([A-Z][A-Za-z0-9+#.]*[A-Za-z0-9+#]|[a-z]+[A-Z][A-Za-z0-9]*)")


def _proper_terms(text: str) -> set:
    """Tokens written capitalised mid-sentence (Python, AWS, PyTorch): likely tools/tech."""
    out = set()
    for m in _CAPITALISED.finditer(text):
        start = m.start()
        before = text[max(0, start - 2):start]
        if start == 0 or before.endswith(("\n", ". ", "! ", "? ")) or before == "\n":
            continue
        out.add(m.group(1).lower().strip("."))
    return out


def extract_terms(text: str, max_terms: int = 40) -> List[str]:
    text = re.sub(r"\s+", " ", text or "")
    proper = _proper_terms(text)
    low = " " + text.lower() + " "
    found: Dict[str, int] = {}
    phrase_words: set = set()
    for phrase in PHRASES:
        n = len(re.findall(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", low))
        if n:
            found[phrase] = n * 3  # multi-word domain terms weigh more
            if " " in phrase:
                phrase_words.update(phrase.split())
    for tok in _TOKEN.findall(low):
        tok = tok.strip("./-")
        if len(tok) < 2 or tok in STOPWORDS or tok.isdigit():
            continue
        if tok in phrase_words or tok in PHRASES:
            continue
        found[tok] = found.get(tok, 0) + 1
    ranked = sorted(found.items(), key=lambda kv: (-kv[1], kv[0]))
    # Single tokens that appear once are usually noise; keep them only if short list.
    terms = [t for t, c in ranked
             if c >= 2 or " " in t or t in proper or re.search(r"[0-9+#./]", t) or len(ranked) < 15]
    return terms[:max_terms]


def contains_term(haystack: str, term: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", haystack) is not None


def ats_match(job_description: str, resume_text: str, exclude: Optional[set] = None) -> Dict[str, Any]:
    exclude = exclude or set()
    terms = [t for t in extract_terms(job_description) if t not in exclude]
    resume_low = " " + re.sub(r"\s+", " ", resume_text or "").lower() + " "
    matched = [t for t in terms if contains_term(resume_low, t)]
    missing = [t for t in terms if t not in matched]
    coverage = round(100 * len(matched) / len(terms)) if terms else 0
    years = [int(y) for y in re.findall(r"(\d{1,2})\s*\+?\s*(?:-\s*\d{1,2}\s*)?years?", job_description.lower())]
    return {
        "coverage_pct": coverage,
        "matched": matched,
        "missing": missing,
        "years_mentioned": sorted(set(years)),
        "note": (
            "Keyword coverage only. Add a missing term to the resume ONLY if the user "
            "genuinely has that experience; never pad."
        ),
    }


# --------------------------------------------------------------------------- #
# Tool implementations
# --------------------------------------------------------------------------- #
class ToolError(Exception):
    pass


def _parse_date(value: str, field: str) -> str:
    try:
        return dt.date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise ToolError(f"{field} must be YYYY-MM-DD, got {value!r}") from exc


def t_profile_get(store: Store, _: Dict[str, Any]) -> Dict[str, Any]:
    profile = store.load_profile()
    resume = store.load_resume()
    missing = [k for k in PROFILE_REQUIRED if not profile.get(k)]
    if not resume.strip():
        missing.append("master_resume")
    return {
        "data_dir": str(store.home),
        "profile": profile,
        "master_resume": resume,
        "complete": not missing,
        "missing": missing,
    }


def t_profile_save(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    updates = args.get("profile") or {}
    if not isinstance(updates, dict):
        raise ToolError("profile must be an object")
    profile = store.load_profile()
    for key, value in updates.items():
        if value is None:
            profile.pop(key, None)
        else:
            profile[key] = value
    profile["updated_at"] = now_iso()
    store.profile_path.write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.get("master_resume_markdown") is not None:
        store.resume_path.write_text(args["master_resume_markdown"], encoding="utf-8")
    return t_profile_get(store, {})


JOB_FIELDS = (
    "url", "company", "title", "location", "remote", "source", "posted_at", "salary",
    "description", "score", "verdict", "why", "gaps", "contact", "notes",
)


def t_job_upsert(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    company = (args.get("company") or "").strip()
    title = (args.get("title") or "").strip()
    url = (args.get("url") or "").strip()
    if not company or not title:
        raise ToolError("company and title are required")
    if args.get("score") is not None:
        score = int(args["score"])
        if not 0 <= score <= 100:
            raise ToolError("score must be 0-100")
        args["score"] = score
    key = dedupe_key(company, title, args.get("location", ""), url)
    existing = store.db.execute("SELECT * FROM jobs WHERE dedupe_key=?", (key,)).fetchone()
    if existing is None and url:
        # Same posting reached through a different (or tracking-laden) URL.
        nurl = norm_url(url)
        for row in store.db.execute("SELECT * FROM jobs WHERE url != ''"):
            if norm_url(row["url"]) == nurl:
                existing = row
                break
    ts = now_iso()
    if existing is not None:
        sets, vals = [], []
        for field in JOB_FIELDS:
            if field in args and args[field] not in (None, "") and field not in ("company", "title"):
                sets.append(f"{field}=?")
                vals.append(args[field])
        if sets:
            sets.append("updated_at=?")
            vals.extend([ts, existing["id"]])
            store.db.execute(f"UPDATE jobs SET {', '.join(sets)} WHERE id=?", vals)
            store.log(existing["id"], "updated", ",".join(s.split("=")[0] for s in sets[:-1]))
            store.db.commit()
        return {"created": False, "duplicate_of": existing["id"], "job": row_to_job(
            store.db.execute("SELECT * FROM jobs WHERE id=?", (existing["id"],)).fetchone(), brief=True)}
    cols = ["dedupe_key", "created_at", "updated_at"] + [f for f in JOB_FIELDS if f in args]
    vals = [key, ts, ts] + [
        args[f] if args[f] is not None else (None if f == "score" else "")
        for f in JOB_FIELDS if f in args
    ]
    cur = store.db.execute(
        f"INSERT INTO jobs({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})", vals
    )
    store.log(cur.lastrowid, "created", args.get("source", ""))
    store.db.commit()
    return {"created": True, "job": row_to_job(
        store.db.execute("SELECT * FROM jobs WHERE id=?", (cur.lastrowid,)).fetchone(), brief=True)}


def t_job_get(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    job = store.get(int(args["id"]))
    if not job:
        raise ToolError(f"No job with id {args['id']}")
    job["history"] = [dict(r) for r in store.db.execute(
        "SELECT at, kind, detail FROM events WHERE job_id=? ORDER BY id", (job["id"],))]
    return job


def t_job_list(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    where, vals = [], []
    statuses = args.get("status")
    if statuses:
        if isinstance(statuses, str):
            statuses = [statuses]
        bad = [s for s in statuses if s not in STATUSES]
        if bad:
            raise ToolError(f"Unknown status {bad}; valid: {list(STATUSES)}")
        where.append(f"status IN ({', '.join('?' * len(statuses))})")
        vals.extend(statuses)
    if args.get("min_score") is not None:
        where.append("score >= ?")
        vals.append(int(args["min_score"]))
    if args.get("query"):
        where.append("(company LIKE ? OR title LIKE ? OR location LIKE ? OR notes LIKE ?)")
        vals.extend([f"%{args['query']}%"] * 4)
    sql = "SELECT * FROM jobs"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY COALESCE(score, -1) DESC, id DESC LIMIT ?"
    vals.append(max(1, min(int(args.get("limit", 50)), 500)))
    jobs = [row_to_job(r, brief=True) for r in store.db.execute(sql, vals)]
    return {"count": len(jobs), "jobs": jobs}


def t_job_update(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    job_id = int(args["id"])
    job = store.get(job_id)
    if not job:
        raise ToolError(f"No job with id {job_id}")
    sets: Dict[str, Any] = {}
    new_status = args.get("status")
    if new_status and new_status != job["status"]:
        if new_status not in STATUSES:
            raise ToolError(f"Unknown status {new_status!r}; valid: {list(STATUSES)}")
        cur = job["status"]
        allowed = TRANSITIONS[cur] | (TERMINAL if cur not in TERMINAL and cur != "offer" else set())
        if cur == "offer":
            allowed = {"withdrawn"}
        if new_status not in allowed and not args.get("force"):
            raise ToolError(
                f"Cannot move job {job_id} from {cur!r} to {new_status!r}. "
                f"Allowed: {sorted(allowed) or 'none'}. Pass force=true to override."
            )
        sets["status"] = new_status
        if new_status == "applied":
            applied = _parse_date(args["applied_at"], "applied_at") if args.get("applied_at") else today().isoformat()
            sets["applied_at"] = applied
            days = int(args.get("follow_up_days", DEFAULT_FOLLOW_UP_DAYS))
            sets["follow_up_at"] = (dt.date.fromisoformat(applied) + dt.timedelta(days=days)).isoformat()
        if new_status in TERMINAL or new_status == "offer":
            sets["follow_up_at"] = ""
        store.log(job_id, "status", f"{cur} -> {new_status}")
    if args.get("follow_up_at") is not None:
        sets["follow_up_at"] = _parse_date(args["follow_up_at"], "follow_up_at") if args["follow_up_at"] else ""
    for field in ("score", "verdict", "why", "gaps", "contact", "salary"):
        if args.get(field) is not None:
            sets[field] = args[field]
    if args.get("notes_append"):
        stamp = today().isoformat()
        sets["notes"] = (job["notes"] + "\n" if job["notes"] else "") + f"[{stamp}] {args['notes_append']}"
        store.log(job_id, "note", args["notes_append"][:200])
    if args.get("artifacts_add"):
        arts = list(job["artifacts"]) + [a for a in args["artifacts_add"] if a not in job["artifacts"]]
        sets["artifacts"] = json.dumps(arts)
    if not sets:
        raise ToolError("Nothing to update")
    sets["updated_at"] = now_iso()
    store.db.execute(
        f"UPDATE jobs SET {', '.join(k + '=?' for k in sets)} WHERE id=?", list(sets.values()) + [job_id]
    )
    store.db.commit()
    return store.get(job_id)


def t_ats_match(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    jd = args.get("job_description") or ""
    places = list(store.load_profile().get("locations") or [])
    if args.get("job_id"):
        job = store.get(int(args["job_id"])) or {}
        jd = jd or job.get("description", "")
        places.append(job.get("location", ""))
    # Place names are not skills: keep them out of keyword coverage.
    exclude = {w for place in places for w in norm_text(str(place)).split()}
    exclude |= {"hybrid", "onsite", "remote", "india", "usa", "uk"}
    if not jd.strip():
        raise ToolError("Provide job_description or a job_id whose description is stored")
    resume = args.get("resume_text") or store.load_resume()
    if not resume.strip():
        raise ToolError("No resume_text given and no master resume saved; run setup first")
    return ats_match(jd, resume, exclude)


def t_followups_due(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    horizon = (today() + dt.timedelta(days=int(args.get("days_ahead", 0)))).isoformat()
    rows = store.db.execute(
        "SELECT * FROM jobs WHERE follow_up_at != '' AND follow_up_at <= ? "
        "AND status IN ('applied','interviewing') ORDER BY follow_up_at",
        (horizon,),
    )
    jobs = [row_to_job(r, brief=True) for r in rows]
    return {"as_of": today().isoformat(), "count": len(jobs), "jobs": jobs}


def t_pipeline_stats(store: Store, _: Dict[str, Any]) -> Dict[str, Any]:
    counts = {s: 0 for s in STATUSES}
    for row in store.db.execute("SELECT status, COUNT(*) c FROM jobs GROUP BY status"):
        counts[row["status"]] = row["c"]
    applied_total = sum(counts[s] for s in ("applied", "interviewing", "offer", "rejected", "withdrawn"))
    responded = counts["interviewing"] + counts["offer"] + counts["rejected"]
    avg = store.db.execute("SELECT AVG(score) a FROM jobs WHERE score IS NOT NULL").fetchone()["a"]
    week_ago = (today() - dt.timedelta(days=7)).isoformat()
    this_week = store.db.execute(
        "SELECT COUNT(*) c FROM jobs WHERE applied_at >= ?", (week_ago,)).fetchone()["c"]
    return {
        "by_status": counts,
        "total": sum(counts.values()),
        "applications": applied_total,
        "applied_last_7_days": this_week,
        "response_rate_pct": round(100 * responded / applied_total) if applied_total else None,
        "interview_rate_pct": round(100 * (counts["interviewing"] + counts["offer"]) / applied_total)
        if applied_total else None,
        "avg_fit_score": round(avg) if avg is not None else None,
    }


def t_export_csv(store: Store, args: Dict[str, Any]) -> Dict[str, Any]:
    name = args.get("filename") or f"truthwright-export-{today().isoformat()}.csv"
    if "/" in name or "\\" in name or name.startswith("."):
        raise ToolError("filename must be a plain file name; exports are written to the data directory")
    if not name.endswith(".csv"):
        name += ".csv"
    path = store.home / name
    cols = ["id", "status", "score", "company", "title", "location", "remote", "source", "posted_at",
            "url", "applied_at", "follow_up_at", "contact", "verdict", "why", "gaps", "notes"]
    rows = store.db.execute(f"SELECT {', '.join(cols)} FROM jobs ORDER BY id").fetchall()
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(cols)
        writer.writerows([list(r) for r in rows])
    return {"path": str(path), "rows": len(rows)}


# --------------------------------------------------------------------------- #
# Tool registry (schemas shown to the model)
# --------------------------------------------------------------------------- #
def _obj(props: Dict[str, Any], required: Optional[List[str]] = None) -> Dict[str, Any]:
    schema: Dict[str, Any] = {"type": "object", "properties": props, "additionalProperties": False}
    if required:
        schema["required"] = required
    return schema


S = {"type": "string"}
STATUS_ENUM = {"type": "string", "enum": list(STATUSES)}

TOOLS: Dict[str, Dict[str, Any]] = {
    "profile_get": {
        "fn": t_profile_get,
        "description": "Return the user's Truthwright profile, master resume (Markdown) and which required "
                       "fields are missing. Call this before searching, scoring or tailoring.",
        "schema": _obj({}),
        "readOnly": True,
    },
    "profile_save": {
        "fn": t_profile_save,
        "description": "Merge fields into the profile (set a field to null to delete it) and/or replace the "
                       "master resume. Only save facts the user stated or confirmed.",
        "schema": _obj({
            "profile": {"type": "object", "description":
                        "Fields such as name, email, phone, links, headline, target_titles[], locations[], "
                        "remote_ok, years_experience, seniority, core_skills[], industries[], "
                        "work_authorization, visa_sponsorship_needed, salary_expectation, notice_period, "
                        "company_preferences{include[],exclude[],types[]}, languages[], deal_breakers[]."},
            "master_resume_markdown": {"type": "string", "description": "Full master resume in Markdown."},
        }),
    },
    "job_upsert": {
        "fn": t_job_upsert,
        "description": "Add a job to the tracker, or update it if it already exists (dedupes on normalised "
                       "company+title+location, then on URL). Returns created=false with duplicate_of when "
                       "it was already tracked.",
        "schema": _obj({
            "company": S, "title": S, "location": S, "url": S,
            "remote": {"type": "string", "description": "onsite | hybrid | remote"},
            "source": {"type": "string", "description": "e.g. LinkedIn, Indeed, company site"},
            "posted_at": {"type": "string", "description": "ISO date or the site's relative text"},
            "salary": S, "description": {"type": "string", "description": "Job description text"},
            "score": {"type": "integer", "minimum": 0, "maximum": 100},
            "verdict": {"type": "string", "description": "strong | good | stretch | poor"},
            "why": S, "gaps": S, "contact": S, "notes": S,
        }, ["company", "title"]),
    },
    "job_get": {
        "fn": t_job_get,
        "description": "Get one tracked job with its full description and history.",
        "schema": _obj({"id": {"type": "integer"}}, ["id"]),
        "readOnly": True,
    },
    "job_list": {
        "fn": t_job_list,
        "description": "List tracked jobs (without descriptions), best score first.",
        "schema": _obj({
            "status": {"anyOf": [STATUS_ENUM, {"type": "array", "items": STATUS_ENUM}]},
            "min_score": {"type": "integer"}, "query": S,
            "limit": {"type": "integer", "default": 50},
        }),
        "readOnly": True,
    },
    "job_update": {
        "fn": t_job_update,
        "description": "Update a job: validated status transition (applied sets applied_at and a follow-up "
                       "date), score/verdict, contact, notes (appended with a date), artifact paths.",
        "schema": _obj({
            "id": {"type": "integer"}, "status": STATUS_ENUM,
            "applied_at": {"type": "string", "description": "YYYY-MM-DD, defaults to today"},
            "follow_up_days": {"type": "integer", "default": DEFAULT_FOLLOW_UP_DAYS},
            "follow_up_at": {"type": "string", "description": "YYYY-MM-DD, or empty to clear"},
            "score": {"type": "integer", "minimum": 0, "maximum": 100},
            "verdict": S, "why": S, "gaps": S, "contact": S, "salary": S,
            "notes_append": S,
            "artifacts_add": {"type": "array", "items": {"type": "string"}},
            "force": {"type": "boolean", "description": "Override transition rules (user asked explicitly)"},
        }, ["id"]),
    },
    "ats_match": {
        "fn": t_ats_match,
        "description": "Deterministic keyword coverage of a resume against a job description: matched and "
                       "missing terms and a coverage %. Uses the master resume when resume_text is omitted.",
        "schema": _obj({"job_description": S, "job_id": {"type": "integer"}, "resume_text": S}),
        "readOnly": True,
    },
    "followups_due": {
        "fn": t_followups_due,
        "description": "Applications whose follow-up date is today or earlier (or within days_ahead).",
        "schema": _obj({"days_ahead": {"type": "integer", "default": 0}}),
        "readOnly": True,
    },
    "pipeline_stats": {
        "fn": t_pipeline_stats,
        "description": "Counts by status, applications in the last 7 days, response and interview rates.",
        "schema": _obj({}),
        "readOnly": True,
    },
    "export_csv": {
        "fn": t_export_csv,
        "description": "Export the tracker to a CSV file in the Truthwright data directory.",
        "schema": _obj({"filename": S}),
    },
}


# --------------------------------------------------------------------------- #
# JSON-RPC / MCP plumbing
# --------------------------------------------------------------------------- #
class Server:
    def __init__(self, store: Optional[Store] = None) -> None:
        self._store = store

    @property
    def store(self) -> Store:
        if self._store is None:
            self._store = Store()
        return self._store

    def handle(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = msg.get("method")
        mid = msg.get("id")
        if mid is None:  # notification
            return None
        try:
            result = self._dispatch(method, msg.get("params") or {})
            return {"jsonrpc": "2.0", "id": mid, "result": result}
        except _RpcError as err:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": err.code, "message": str(err)}}

    def _dispatch(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method == "initialize":
            requested = params.get("protocolVersion")
            version = requested if requested in SUPPORTED_PROTOCOLS else SUPPORTED_PROTOCOLS[0]
            return {
                "protocolVersion": version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": (
                    "Truthwright stores the user's job-search profile and application tracker. "
                    "Call profile_get first. Never invent resume facts. Never submit applications."
                ),
            }
        if method == "ping":
            return {}
        if method == "tools/list":
            tools = []
            for name, spec in TOOLS.items():
                tool = {"name": name, "description": spec["description"], "inputSchema": spec["schema"]}
                if spec.get("readOnly"):
                    tool["annotations"] = {"readOnlyHint": True}
                tools.append(tool)
            return {"tools": tools}
        if method == "tools/call":
            name = params.get("name")
            spec = TOOLS.get(name)
            if spec is None:
                raise _RpcError(-32602, f"Unknown tool: {name}")
            try:
                payload = spec["fn"](self.store, dict(params.get("arguments") or {}))
                text = json.dumps(payload, indent=2, ensure_ascii=False, default=str)
                return {"content": [{"type": "text", "text": text}], "isError": False}
            except (ToolError, KeyError, ValueError, TypeError) as exc:
                detail = f"missing argument {exc}" if isinstance(exc, KeyError) else str(exc)
                return {"content": [{"type": "text", "text": f"Error: {detail}"}], "isError": True}
        raise _RpcError(-32601, f"Method not found: {method}")


class _RpcError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


def serve(stdin=sys.stdin, stdout=sys.stdout) -> None:
    server = Server()
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            try:
                out = server.handle(msg) if isinstance(msg, dict) else None
            except Exception:  # never crash the transport
                traceback.print_exc(file=sys.stderr)
                out = {"jsonrpc": "2.0", "id": msg.get("id"),
                       "error": {"code": -32603, "message": "Internal error"}}
        if out is not None:
            stdout.write(json.dumps(out) + "\n")
            stdout.flush()


if __name__ == "__main__":
    serve()
