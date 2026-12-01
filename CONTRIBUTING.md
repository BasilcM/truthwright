# Contributing

Thanks for helping improve Truthwright!

## Ground rules
1. **Truth-locked stays non-negotiable.** No change may let the assistant add facts that are not in the user's master profile.
2. **Human-in-the-loop stays non-negotiable.** No auto-apply, auto-send, consent-ticking or account creation.
3. **Zero runtime dependencies** for the MCP server (Python 3.10+ standard library).
4. **Nothing user-specific** in skills, agents or defaults.

## Workflow
1. Fork, create a branch: `feat/<thing>` or `fix/<thing>`.
2. Make the change; add or update tests in `plugins/truthwright-tracker/tests/`.
3. Run:
   ```bash
   python3 -m unittest discover -s plugins/truthwright-tracker/tests -v
   python3 scripts/validate_manifests.py
   ```
4. Add a line under *Unreleased* in `CHANGELOG.md`.
5. Open a pull request describing the user-visible change.

## Writing skills
- Keep `SKILL.md` focused on the workflow; move long reference material into `references/`.
- Write the `description` for discovery: say what it does and the phrases that should trigger it.
- Reference bundled files with paths relative to the skill folder, so skills work in any agent.

## Releasing (maintainers)
Bump `version` in `plugins/truthwright/.claude-plugin/plugin.json` and `SERVER_VERSION` in the server, update the changelog, tag `vX.Y.Z`. Users get the update on their next `/plugin marketplace update`.
