---
name: interview-prep
description: Prepare the user for an interview at a specific tracked job — company and role research, likely technical, system-design and behavioural questions, STAR stories built only from their real experience, questions to ask, and a mock-interview mode. Use when the user has an interview coming up, asks to prepare or practise for an interview, or moves a job to interviewing.
argument-hint: "<job id> [round: screening | technical | system design | behavioural | hiring manager] [mock]"
---

# Interview prep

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
