---
name: setup
description: Create or update the user's CareerForge job-search profile and master resume. Use when the user first installs CareerForge, says "set up my profile", shares a resume to use for job hunting, or changes target roles, locations, seniority or preferences. Other CareerForge skills call this when profile_get reports missing fields.
argument-hint: "[path to resume file, or blank to be interviewed]"
---

# CareerForge setup

Build the **master profile**: the single source of truth every other CareerForge skill uses. Nothing outside it may appear on a tailored resume, so accuracy here matters more than speed.

## 1. Load what exists
Call the `profile_get` tool (CareerForge MCP server). If `complete` is true, show a short summary and ask what to change. Otherwise continue with only the `missing` items.

## 2. Collect the resume
In order of preference:
1. A file path in `$ARGUMENTS` or an attached file (PDF, DOCX, MD, TXT): read it with the host's document tools.
2. A resume pasted in chat.
3. A connected source the user names (e.g. an Indeed or LinkedIn profile through a connector).
4. Otherwise interview the user, one section at a time: roles (company, title, dates, location), 3–6 achievement bullets each with numbers *they* supply, education, certifications, projects, links.

Convert it to clean Markdown using `${CLAUDE_PLUGIN_ROOT}/templates/master_resume.template.md` as the shape. Keep every fact the user gave; the master resume should be **longer** than any one-page tailored resume, holding every bullet worth choosing from.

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

See `${CLAUDE_PLUGIN_ROOT}/templates/profile.example.json` for the full shape.

## 4. Confirm, then save
Show the profile as a compact table and the resume headings. Fix anything the user corrects. Then call `profile_save` with `profile` and `master_resume_markdown`. Confirm with `profile_get` that `complete` is true.

## Rules
- Record only what the user said or confirmed. Never estimate metrics, dates or skill levels.
- Do not store government IDs, bank details or passwords, even if the resume contains them; strip them before saving.
- Close with one line: what they can run next (`/careerforge:find-jobs`).
