---
name: apply-pack
description: "Build a complete application pack for one or more tracked jobs — tailored resume, fit report, cover letter, recruiter/hiring-manager outreach note and form-answer cheat sheet — ready for the user to submit themselves. Use when the user asks to apply, prepare an application, write a cover letter or outreach for a job, or \"get me ready for job #12\"."
argument-hint: "<job id(s) | 'top N' | job posting>"
---

# Application pack

Everything the user needs to apply in under five minutes, for each job. **The user submits.** You never press apply, send messages, tick consent boxes, create accounts or solve CAPTCHAs.


## Where data lives
- **Truthwright Tracker available** (tools such as `profile_get`, `job_upsert`, `job_update`, `ats_match`, `followups_due` are available): use those tools. They store everything on the user's computer and compute dedupe, dates and keyword coverage exactly.
- **Otherwise** keep the same data in plain files in a `truthwright/` folder in the user's working folder (ask once where if unclear): `profile.json`, `master_resume.txt` (Markdown text) and `tracker.csv` with the columns `id,status,score,company,title,location,posting_page,posted_at,applied_at,follow_up_at,verdict,why,gaps,notes`. Read a file before changing it, never delete rows, treat a job as a duplicate when the posting page or company+title+location matches, and set `follow_up_at` to the applied date + 7 days. Wherever these steps name a tracker tool, do the same thing with these files; for `ats_match`, list the job's key terms and check each against the resume yourself.
- **No file access** (plain chat): keep the profile and tracker as tables in the conversation and offer to save them as a file or spreadsheet at the end.

## 0. Resolve the jobs
The request may name ids (`12 15`), `top 5` (→ `job_list` with status `new`/`shortlisted`, best first, at or above the profile's `min_score`), or a posting / pasted job description (→ `job_upsert`). Confirm the list in one line before doing more than 5.

## For each job
1. **Fit report** (5–8 lines): score and verdict, top matches, real gaps, and red flags (visa, seniority, language, location, contract type, unrealistic requirements).
   If the score is below 60, ask whether to continue before writing anything else.
2. **Tailored resume**: run the **tailor-resume** skill.
3. **Cover letter** (≤ 250 words, only when the job asks for one or the user wants one): opening names the role and one specific reason for *this* company (from the posting or company site, not generic praise); a middle with two proof points from the master resume mapped to their needs; a short close. No clichés ("I am writing to express…"), no invented facts.
4. **Outreach note** (≤ 300 characters, LinkedIn connection note style) to the recruiter or hiring manager, plus the search terms to find them on LinkedIn (company name with the team or "talent acquisition"). The user picks the person and sends the note.
5. **Form cheat sheet**: answers to common screening questions drawn from the profile (notice period, work authorization, sponsorship, salary expectation if the user set one, years with key skills, relocation, online profiles). Mark anything not in the profile as "ASK USER" — never guess.
6. **Track**: `job_update` with status `shortlisted`, `artifacts_add` for each file, `notes_append` "apply pack ready".

## Output
Deliver files with the host's file tools (a folder per job: `<Company>_<Role>/`) and finish with a compact table: `#id · company · role · score · pack contents · posting page`.
Remind the user, once, to run `/truthwright:tracker applied <id>` after they submit, so follow-ups get scheduled.
