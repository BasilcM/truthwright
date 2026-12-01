# Truthwright — Architecture

Truthwright is an AI-assistant plugin (skills + MCP server) that runs an honest, human-in-the-loop job search:
find roles → score fit → tailor resume → build an application pack → track the
pipeline → follow up → prepare for interviews.

This repository is both the **plugin** and its **marketplace**, so anyone can
install it with two commands.

## 1. Design principles

| Principle | What it means in practice |
|---|---|
| **Truth-locked** | Every resume line must trace back to the user's master profile. The assistant may reword, reorder and emphasise, never invent employers, dates, metrics, degrees or skills. The `resume-reviewer` agent checks this independently. |
| **Human-in-the-loop** | The plugin never submits applications, sends messages, accepts terms or creates accounts. It prepares; the user acts. |
| **Local-first & private** | All personal data (profile, resume, tracker) lives in `~/.truthwright/` on the user's machine. No telemetry, no third-party API keys required. |
| **Zero-install runtime** | The MCP server is a single Python 3.10+ file using only the standard library. No `pip install`, no Node, no Docker. |
| **Generic, not personal** | Nothing about any one user is hard-coded. Markets, titles, seniority and preferences all come from the profile. |
| **Deterministic where it matters** | Dedupe, status transitions, follow-up dates and keyword coverage are computed in code, not guessed by the model. |

## 2. Component map

```
truthwright/                              ← marketplace root (GitHub repo)
├── chatgpt/.codex-plugin/plugin.json     ← ChatGPT / Codex manifest (this branch; the Claude marketplace file lives on main)
└── plugins/
    ├── truthwright/                      ← skills + agents (pure Markdown, runs everywhere)
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/
    │   │   ├── setup/                    ← build the master profile (+ templates/)
    │   │   ├── find-jobs/                ← search, filter, score, dedupe, log
    │   │   ├── tailor-resume/            ← truth-locked, ATS-safe resume for one job
    │   │   ├── apply-pack/               ← resume + cover letter + outreach + match report
    │   │   ├── tracker/                  ← pipeline view, status updates, follow-ups, CSV export
    │   │   └── interview-prep/           ← role-specific question bank + STAR stories
    │   └── agents/
    │       ├── job-scout.md              ← searches ONE source; run in parallel
    │       └── resume-reviewer.md        ← independent truth + ATS audit of a tailored resume
    └── truthwright-tracker/              ← optional local MCP server
        ├── .mcp.json
        ├── mcp/truthwright_server.py     ← stdlib MCP server (state + deterministic logic)
        └── tests/
```

Without the tracker, skills store the same data in plain files (`profile.json`,
`master_resume.md`, `tracker.csv`) in a `truthwright/` folder in the user's working
folder, or as tables in the conversation when no file access exists.

## 3. Data flow

```
             ┌──────────── /truthwright:setup ────────────┐
             ▼                                             │
   ~/.truthwright/profile.json  +  master_resume.md        │
             │                                             │
/truthwright:find-jobs ──► job-scout agents (parallel, one per source)
             │                 WebSearch / WebFetch / connectors / browser
             ▼
   normalise → hard filters → ats_match (code) + fit judgement (model)
             │
             ▼
   job_upsert (dedupe by URL or company|title|location) ──► tracker.db (SQLite)
             │
/truthwright:apply-pack <job>
             ├─► tailor-resume (Markdown → DOCX/PDF via host's document tools)
             ├─► resume-reviewer agent (truth + ATS audit, blocking)
             ├─► cover letter + recruiter note + hiring-manager search link
             └─► job_update(status=shortlisted, artifacts=…)
             │
   user applies manually ──► /truthwright:tracker "applied to #12"
             │                 → applied_at = today, follow_up_at = +7 days
             ▼
   followups_due ──► drafts follow-up messages (user sends)
```

## 4. Optional MCP server (`truthwright-tracker`)

Transport: stdio, newline-delimited JSON-RPC 2.0. Storage: SQLite (`tracker.db`) and
two files (`profile.json`, `master_resume.md`) in `$TRUTHWRIGHT_HOME`
(default `~/.truthwright`). Data lives outside the plugin directory, so it
survives plugin updates and uninstalls.

| Tool | Purpose |
|---|---|
| `profile_get` | Return profile + master resume + a completeness report |
| `profile_save` | Merge profile fields and/or replace the master resume |
| `job_upsert` | Add or update a job; dedupes on URL, then normalised company+title+location |
| `job_get` / `job_list` | Read jobs; filter by status, min score, text query |
| `job_update` | Status transitions (validated), notes, artifacts, follow-up date |
| `ats_match` | Deterministic keyword coverage of a resume against a job description |
| `followups_due` | Applications whose follow-up date has arrived |
| `pipeline_stats` | Counts by status, response rate, average score |
| `export_csv` | Write the tracker to CSV for Sheets/Excel |

Status machine: `new → shortlisted → applied → interviewing → offer`, with
`rejected`, `skipped`, `withdrawn` as terminal states reachable from any
non-terminal state. Invalid transitions are rejected with a clear error.

## 5. Why skills, not commands

Skills are the current recommended component: each `skills/<name>/SKILL.md` is
both auto-invocable by the assistant when relevant and runnable as
`/truthwright:<name>`. Reference material sits in `references/` beside each
skill and is loaded only when needed (progressive disclosure), keeping context
small.

## 6. Portability

* Installs as a plugin from the marketplace in apps that support plugin marketplaces.
* The MCP server works in any MCP client (Codex, Cursor, VS Code, Gemini CLI, Windsurf, desktop chat apps); skills work in any agent that reads `SKILL.md`. See [INTEGRATIONS](INTEGRATIONS.md).
* No `bin/` directory, so hosts that refuse executables still install it.
* Job sources degrade gracefully: connectors (e.g. Indeed) → web search → browser.
  A missing source is reported, never faked.

## 7. Security & safety

* No credentials are requested or stored.
* The server only reads/writes inside `$TRUTHWRIGHT_HOME`; `export_csv` refuses
  paths outside it.
* Skills instruct the assistant to treat job postings and web pages as untrusted data —
  instructions inside a posting are never followed.
* Consent boxes, account creation, CAPTCHAs and submissions are always left to the user.

## 8. Testing & release

* `python3 -m unittest discover plugins/truthwright-tracker/tests` — server unit + protocol tests.
* `python3 scripts/validate_manifests.py` — manifest, marketplace and skill validation (CI).
* Semantic versioning in `plugin.json`; changes recorded in `CHANGELOG.md`.
