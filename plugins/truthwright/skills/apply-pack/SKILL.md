---
name: apply-pack
description: Build a complete application pack for one or more tracked jobs — tailored resume, fit report, cover letter, recruiter/hiring-manager outreach note and form-answer cheat sheet — ready for the user to submit themselves. Use when the user asks to apply, prepare an application, write a cover letter or outreach for a job, or "get me ready for job #12".
argument-hint: "<job id(s) | 'top N' | job URL>"
---

# Application pack

Everything the user needs to apply in under five minutes, for each job. **The user submits.** You never press apply, send messages, tick consent boxes, create accounts or solve CAPTCHAs.

## 0. Resolve the jobs
`$ARGUMENTS` may be ids (`12 15`), `top 5` (→ `job_list` with status `new`/`shortlisted`, best first, at or above the profile's `min_score`), or a URL/JD (→ `job_upsert`). Confirm the list in one line before doing more than 5.

## For each job
1. **Fit report** (5–8 lines): score and verdict, top matches, real gaps, and red flags (visa, seniority, language, location, contract type, unrealistic requirements).
   If the score is below 60, ask whether to continue before writing anything else.
2. **Tailored resume**: run the **tailor-resume** skill.
3. **Cover letter** (≤ 250 words, only when the job asks for one or the user wants one): opening names the role and one specific reason for *this* company (from the posting or company site, not generic praise); a middle with two proof points from the master resume mapped to their needs; a short close. No clichés ("I am writing to express…"), no invented facts.
4. **Outreach note** (≤ 300 characters, LinkedIn connection note style) to the recruiter or hiring manager, plus a ready search link to find them:
   `https://www.linkedin.com/search/results/people/?keywords=<company>%20<team or "talent acquisition">` — the user picks and sends.
5. **Form cheat sheet**: answers to common screening questions drawn from the profile (notice period, work authorization, sponsorship, salary expectation if the user set one, years with key skills, relocation, links). Mark anything not in the profile as "ASK USER" — never guess.
6. **Track**: `job_update` with status `shortlisted`, `artifacts_add` for each file, `notes_append` "apply pack ready".

## Output
Deliver files with the host's file tools (a folder per job: `<Company>_<Role>/`) and finish with a compact table: `#id · company · role · score · pack contents · apply link`.
Remind the user, once, to run `/truthwright:tracker applied <id>` after they submit, so follow-ups get scheduled.
