<p align="center"><img src="docs/assets/banner.png" alt="Truthwright: the honest AI job-search copilot" width="100%"></p>

# Truthwright

**An honest, human-in-the-loop AI job-search copilot. Works with any AI app that supports plugins, Agent Skills or MCP.**

Truthwright finds fresh roles that fit you, scores them, tailors a truth-locked ATS resume for each one, builds the full application pack, tracks your pipeline and gets you ready for interviews. **It never applies on your behalf and never invents anything about you.**

[![CI](https://github.com/basilcm/truthwright/actions/workflows/ci.yml/badge.svg)](https://github.com/basilcm/truthwright/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)

---

## Why "Truthwright"?

A *wright* is a maker: a shipwright builds ships, a playwright writes plays. Truthwright crafts job applications, but only from the truth. Every resume line traces back to your real experience, and nothing is sent without you.

## Install

Truthwright comes as two plugins:

| Plugin | What it is | Where it runs |
|---|---|---|
| **truthwright** | The skills and agents: setup, find-jobs, tailor-resume, apply-pack, tracker, interview-prep | Everywhere: chat, desktop, CLI and other AI apps |
| **truthwright-tracker** *(optional)* | A local MCP server that stores your profile and tracker in SQLite and computes dedupe, ATS keyword match and follow-up dates exactly | On your computer (needs Python 3.10+) |

Without the tracker, the skills keep your profile and tracker in plain files (`truthwright/profile.json`, `master_resume.md`, `tracker.csv`) in your working folder.

**From the Claude plugin marketplace** (published from the `main` branch):

```
/plugin marketplace add basilcm/truthwright
/plugin install truthwright@truthwright
/plugin install truthwright-tracker@truthwright      # optional
```

**ChatGPT and Codex plugin directory:** build the package with `python3 scripts/build_chatgpt_zip.py` (skills-only, same skills).

**Codex, Cursor, VS Code, Gemini CLI, Windsurf and other MCP apps:** ready-to-paste configs are in [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Quick start

```
/truthwright:setup ~/Documents/my_resume.pdf
/truthwright:find-jobs
/truthwright:apply-pack top 3
/truthwright:tracker applied 12
/truthwright:interview-prep 12 technical
```

## What's inside

| Skill (`/truthwright:<name>` in plugin apps) | What it does |
|---|---|
| `/truthwright:setup` | Builds your master profile and master resume (from a file or a short interview) |
| `/truthwright:find-jobs` | Searches connectors, company ATS boards and job sites in parallel; filters by freshness, seniority, location and visa; scores fit 0–100; dedupes; logs to your tracker |
| `/truthwright:tailor-resume` | One-job, ATS-safe resume using **only** facts from your master resume, audited by an independent reviewer agent |
| `/truthwright:apply-pack` | Fit report, tailored resume, cover letter, recruiter note, hiring-manager search link and a form-answer cheat sheet |
| `/truthwright:tracker` | Pipeline view, status updates, follow-ups due with drafted messages, stats, CSV export |
| `/truthwright:interview-prep` | Company brief, likely questions, STAR stories from your real experience, mock-interview mode |

| Agent | Role |
|---|---|
| `job-scout` | Searches one source; many run in parallel |
| `resume-reviewer` | Independent truth + ATS audit; blocks fabricated or stretched claims |

The optional **Truthwright Tracker** MCP server (one stdlib-only Python file) gives your assistant durable state and deterministic logic: profile storage, a SQLite tracker with validated status transitions, URL/company-aware dedupe, ATS keyword coverage, follow-up scheduling and pipeline stats.

## Principles

- **Truth-locked.** Rewording and reordering, yes. New employers, dates, metrics or skills, never.
- **You stay in control.** No auto-apply, no messages sent, no consent boxes ticked, no accounts created.
- **Local-first.** Your data lives in `~/.truthwright/` on your machine (override with `TRUTHWRIGHT_HOME`). No telemetry. See [PRIVACY](docs/PRIVACY.md).
- **Works with what you have.** Uses any job-board, email or browser connectors you've enabled, and falls back to web search.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

```
chatgpt/.codex-plugin/plugin.json      ChatGPT / Codex manifest (skills-only package)
scripts/build_chatgpt_zip.py           builds the ChatGPT package ZIP
plugins/truthwright/                   skills + agents (pure Markdown, runs everywhere)
  .claude-plugin/plugin.json           plugin manifest
  skills/<skill>/SKILL.md              workflows (+ references/, templates/)
  agents/*.md                          job-scout, resume-reviewer
plugins/truthwright-tracker/           optional local MCP server
  .mcp.json                            registers the server
  mcp/truthwright_server.py            tracker + ATS + profile (Python stdlib)
  tests/                               unit & protocol tests
scripts/validate_manifests.py          manifest + skill validator
```

## Development

```bash
git clone https://github.com/basilcm/truthwright && cd truthwright
python3 scripts/validate_manifests.py
python3 -m unittest discover -s plugins/truthwright-tracker/tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Releases follow [SemVer](https://semver.org); see [CHANGELOG.md](CHANGELOG.md).

## Disclaimer

Truthwright helps you prepare applications; you are responsible for what you submit. Respect each job site's terms of service. Fit scores are estimates, not predictions of hiring outcomes.

## License

[MIT](LICENSE) © 2026 Basil Chacko Mathew
