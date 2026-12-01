# CareerForge plugin

CareerForge is an honest, human-in-the-loop job-search copilot. It builds your master profile, finds fresh roles that match it, scores fit, tailors truth-locked ATS resumes, prepares full application packs, tracks your pipeline with follow-up reminders and helps you prepare for interviews. It never applies on your behalf and never invents facts about you.

## Install

```
/plugin marketplace add basilcm/careerforge
/plugin install careerforge@careerforge
```

Other apps (Codex, Cursor, VS Code, Gemini CLI, desktop chat apps): see [INTEGRATIONS](../../docs/INTEGRATIONS.md).

Needs `python3` (3.10+) on your PATH. No API keys or packages.

## Use

Start with `/careerforge:setup`, then `/careerforge:find-jobs`, `/careerforge:apply-pack top 3`, `/careerforge:tracker` and `/careerforge:interview-prep <id>`.

Your data stays in `~/.careerforge` (override with `CAREERFORGE_HOME`). See the [repository README](../../README.md) and [architecture](../../docs/ARCHITECTURE.md).
