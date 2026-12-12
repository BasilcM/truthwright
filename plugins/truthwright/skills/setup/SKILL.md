---
name: setup
description: "Create or update the user's Truthwright job-search profile and master resume. Use when the user first starts with Truthwright, says \"set up my profile\", shares a resume to use for job hunting, or changes target roles, locations, seniority or preferences. Other Truthwright skills call this when profile_get reports missing fields."
argument-hint: "[path to resume file, or blank to be interviewed]"
---

# Truthwright setup

Build the **master profile**: the single source of truth every other Truthwright skill uses. Nothing outside it may appear on a tailored resume, so accuracy here matters more than speed.


## Where data lives
- **Truthwright Tracker available** (tools such as `profile_get`, `job_upsert`, `job_update`, `ats_match`, `followups_due` are available): use those tools. They store everything on the user's computer and compute dedupe, dates and keyword coverage exactly.
- **Otherwise** keep the same data in plain files in a `truthwright/` folder in the user's working folder (ask once where if unclear): `profile.json`, `master_resume.txt` (Markdown text) and `tracker.csv` with the columns `id,status,score,company,title,location,posting_page,posted_at,applied_at,follow_up_at,verdict,why,gaps,notes`. Read a file before changing it, never delete rows, treat a job as a duplicate when the posting page or company+title+location matches, and set `follow_up_at` to the applied date + 7 days. Wherever these steps name a tracker tool, do the same thing with these files; for `ats_match`, list the job's key terms and check each against the resume yourself.
- **No file access** (plain chat): keep the profile and tracker as tables in the conversation and offer to save them as a file or spreadsheet at the end.

## 1. Load what exists
Call the `profile_get` tool (Truthwright MCP server). If `complete` is true, show a short summary and ask what to change. Otherwise continue with only the `missing` items.

## 2. Collect the resume
In order of preference:
1. A file the user names or attaches (PDF, DOCX, MD, TXT): read it with the host's document tools.
2. A resume pasted in chat.
3. A connected source the user names (e.g. an Indeed or LinkedIn profile through a connector).
4. Otherwise interview the user, one section at a time: roles (company, title, dates, location), 3–6 achievement bullets each with numbers *they* supply, education, certifications, projects, online profiles.

Convert it to clean Markdown using the master resume template in `templates/` (in this skill folder) as the shape. Keep every fact the user gave; the master resume should be **longer** than any one-page tailored resume, holding every bullet worth choosing from.

## 3. Collect search preferences
Ask only for what is missing, in one compact message (offer sensible defaults the user can accept with "yes"):

| Field | Notes |
|---|---|
| `target_titles` | 2–5 titles, e.g. "Senior Data Scientist", "ML Engineer" |
| `locations`, `remote_ok` | Cities/countries; whether remote counts |
| `years_experience`, `seniority` | Used for the ±2-year band in scoring |
| `core_skills` | 8–15 strongest skills, in the user's words |
| `work_authorization`, `visa_sponsorship_needed` | Per country if relevant |
| `company_preferences` | `types` (product, startup, GCC, agency…), `include`, `exclude` |
| `salary_expectation`, `notice_period` | Optional; only used to filter and to answer forms |
| `deal_breakers` | e.g. "no night shifts", "no on-call" |
| `freshness_hours` | Default 48 |
| `min_score` | Shortlist threshold, default 75 |

See `templates/profile.example.json` for the full shape.

## 4. Confirm, then save
Show the profile as a compact table and the resume headings. Fix anything the user corrects. Then call `profile_save` with `profile` and `master_resume_markdown`. Confirm with `profile_get` that `complete` is true.

## Rules
- Record only what the user said or confirmed. Never estimate metrics, dates or skill levels.
- Do not store government IDs, bank details or passwords, even if the resume contains them; strip them before saving.
- Close with one line: what they can run next (`/truthwright:find-jobs`).
