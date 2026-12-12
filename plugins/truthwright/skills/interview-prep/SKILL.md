---
name: interview-prep
description: "Prepare the user for an interview at a specific tracked job — company and role research, likely technical, system-design and behavioural questions, STAR stories built only from their real experience, questions to ask, and a mock-interview mode. Use when the user has an interview coming up, asks to prepare or practise for an interview, or moves a job to interviewing."
argument-hint: "<job id> [round: screening | technical | system design | behavioural | hiring manager] [mock]"
---

# Interview prep


## Where data lives
- **Truthwright Tracker available** (tools such as `profile_get`, `job_upsert`, `job_update`, `ats_match`, `followups_due` are available): use those tools. They store everything on the user's computer and compute dedupe, dates and keyword coverage exactly.
- **Otherwise** keep the same data in plain files in a `truthwright/` folder in the user's working folder (ask once where if unclear): `profile.json`, `master_resume.txt` (Markdown text) and `tracker.csv` with the columns `id,status,score,company,title,location,posting_page,posted_at,applied_at,follow_up_at,verdict,why,gaps,notes`. Read a file before changing it, never delete rows, treat a job as a duplicate when the posting page or company+title+location matches, and set `follow_up_at` to the applied date + 7 days. Wherever these steps name a tracker tool, do the same thing with these files; for `ats_match`, list the job's key terms and check each against the resume yourself.
- **No file access** (plain chat): keep the profile and tracker as tables in the conversation and offer to save them as a file or spreadsheet at the end.

## 1. Context
`job_get` for the job (description, notes with interview dates/rounds) and `profile_get` for the master resume. Research the company with web search: what it builds, recent news (last 6 months), engineering blog/tech stack, interview-process reports. Cite sources; mark anything uncertain.

## 2. Prep brief (deliver as a document the user keeps)
1. **Company & role in 5 bullets**: product, business model, team the role sits in, why they're hiring, recent news worth mentioning.
2. **Your pitch** (60–90 seconds), from the master resume, aimed at this role.
3. **Likely questions** for the requested round (10–15), each with what the interviewer is testing and an answer outline drawn from the user's real experience. Include 2–3 questions on the user's known gaps with honest bridging answers.
4. **STAR stories** (4–6): Situation, Task, Action, Result, each from a real master-resume item, mapped to the competencies the job emphasises. Where a result lacks a number, ask the user rather than inventing one.
5. **Questions to ask them** (5), specific to the team and role.
6. **Logistics checklist**: time zone, format, who's interviewing (search their public profiles only if the user asks), what to have open.

## 3. Mock mode (`mock` in arguments)
Ask one question at a time, wait for the answer, then give tight feedback: what landed, what was missing, a stronger version in ≤ 80 words, and a 1–5 score. After 5–8 questions, summarise the top three improvements.

## 4. Track
`job_update` with `notes_append` "prep brief created" and `artifacts_add` for the document.
