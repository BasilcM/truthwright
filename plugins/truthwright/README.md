# Truthwright plugin

Truthwright is an honest, human-in-the-loop job-search copilot. It builds your master profile, finds fresh roles that match it, scores fit, tailors truth-locked ATS resumes, prepares full application packs, tracks your pipeline with follow-up reminders and helps you prepare for interviews. It never applies on your behalf and never invents facts about you.

## Install

```
/plugin marketplace add basilcm/truthwright
/plugin install truthwright@truthwright
```

Other apps (Codex, Cursor, VS Code, Gemini CLI, desktop chat apps): see [INTEGRATIONS](../../docs/INTEGRATIONS.md).

Needs `python3` (3.10+) on your PATH. No API keys or packages.

## Use

Start with `/truthwright:setup`, then `/truthwright:find-jobs`, `/truthwright:apply-pack top 3`, `/truthwright:tracker` and `/truthwright:interview-prep <id>`.

Your data stays in `~/.truthwright` (override with `TRUTHWRIGHT_HOME`). See the [repository README](../../README.md) and [architecture](../../docs/ARCHITECTURE.md).
