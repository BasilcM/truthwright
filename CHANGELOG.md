# Changelog
All notable changes are documented here. This project follows [Semantic Versioning](https://semver.org).

## [Unreleased]
### Added
- ChatGPT / Codex plugin package: `chatgpt/` manifest and `scripts/build_chatgpt_zip.py`.
### Changed
- `chatgpt-plugin` branch carries no Claude marketplace file (`.claude-plugin/` at the root); the validator now checks plugin folders directly and validates the Codex manifest.
- Job search uses only authorized sources: official job-board apps/connectors and public posting pages found by web search. No browser automation, sign-in or bulk crawling (aligns with the ChatGPT plugin guidelines).

## [1.1.0] — 2026-12-01
### Changed
- Split into two plugins: `truthwright` (skills and agents, pure Markdown, works on every Claude surface and the plugin directory) and the optional `truthwright-tracker` (local MCP server).
- Skills fall back to plain files (`profile.json`, `master_resume.md`, `tracker.csv`) when the tracker isn't installed.
- ATS match ignores place names.

## [1.0.0] — 2026-12-01
### Added
- Name: Truthwright (formerly a working title, CareerForge), new logo and README banner.
- Marketplace + plugin layout installable with `/plugin marketplace add basilcm/truthwright`.
- Skills: `setup`, `find-jobs`, `tailor-resume`, `apply-pack`, `tracker`, `interview-prep`.
- Agents: `job-scout` (parallel source search), `resume-reviewer` (truth + ATS audit).
- Zero-dependency MCP server: profile storage, SQLite tracker with validated status transitions, dedupe, ATS keyword coverage, follow-ups, stats, CSV export.
- Unit and stdio protocol tests; stdlib manifest/skill validator; CI on Linux, macOS and Windows.
- App-neutral: setup guides for Codex, Cursor, VS Code, Gemini CLI, Windsurf and other MCP clients (docs/INTEGRATIONS.md).
