# Truthwright Tracker

Optional companion to the **truthwright** plugin. It adds a local MCP server (one Python 3.10+ file, standard library only) that gives the Truthwright skills exact, durable state on your computer:

- your profile and master resume,
- a SQLite application tracker with validated status changes and duplicate detection,
- deterministic ATS keyword coverage,
- follow-up dates, pipeline stats and CSV export.

## Install

```
/plugin marketplace add basilcm/truthwright
/plugin install truthwright-tracker@truthwright
```

It installs `truthwright` too if you don't have it. Needs `python3` on your PATH. Data is stored in `~/.truthwright` (override with `TRUTHWRIGHT_HOME`). For other MCP apps, see the [integrations guide](../../docs/INTEGRATIONS.md).
