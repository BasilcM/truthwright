# Changelog
All notable changes are documented here. This project follows [Semantic Versioning](https://semver.org).

## [1.0.0] — 2026-12-01
### Added
- Name: Truthwright (formerly a working title, CareerForge), new logo and README banner.
- Marketplace + plugin layout installable with `/plugin marketplace add basilcm/truthwright`.
- Skills: `setup`, `find-jobs`, `tailor-resume`, `apply-pack`, `tracker`, `interview-prep`.
- Agents: `job-scout` (parallel source search), `resume-reviewer` (truth + ATS audit).
- Zero-dependency MCP server: profile storage, SQLite tracker with validated status transitions, dedupe, ATS keyword coverage, follow-ups, stats, CSV export.
- Unit and stdio protocol tests; stdlib manifest/skill validator; CI on Linux, macOS and Windows.
- App-neutral: setup guides for Codex, Cursor, VS Code, Gemini CLI, Windsurf and other MCP clients (docs/INTEGRATIONS.md).
