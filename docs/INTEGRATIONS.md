# Using Truthwright in different AI apps

Truthwright has two parts, and each works on its own:

1. **Skills** (`plugins/truthwright/skills/*/SKILL.md`): plain-Markdown workflows in the open Agent Skills format.
2. **MCP server** (`plugins/truthwright-tracker/mcp/truthwright_server.py`): a local stdio server using the open Model Context Protocol. It needs only `python3` (3.10+).

First clone the repo somewhere permanent:

```bash
git clone https://github.com/basilcm/truthwright ~/truthwright
```

The server path used below is then `~/truthwright/plugins/truthwright-tracker/mcp/truthwright_server.py`. Use the absolute path (e.g. `/Users/you/truthwright/...` or `C:\\Users\\you\\truthwright\\...`) where an app doesn't expand `~`.

## Apps with plugin marketplaces

```
/plugin marketplace add basilcm/truthwright
/plugin install truthwright@truthwright
/plugin install truthwright-tracker@truthwright   # optional local tracker
```

The first installs the skills and agents; the second adds the local MCP tracker.

## MCP clients

| App | Config file | Snippet |
|---|---|---|
| OpenAI Codex CLI / IDE | `~/.codex/config.toml` | see TOML below |
| Cursor | `~/.cursor/mcp.json` | JSON (`mcpServers`) below |
| VS Code (Copilot agent mode) | `.vscode/mcp.json` | JSON (`servers`) below |
| Gemini CLI | `~/.gemini/settings.json` | JSON (`mcpServers`) below |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | JSON (`mcpServers`) below |
| Desktop chat apps with local MCP support | the app's MCP config | JSON (`mcpServers`) below |

**TOML (Codex):**
```toml
[mcp_servers.truthwright]
command = "python3"
args = ["/ABSOLUTE/PATH/truthwright/plugins/truthwright-tracker/mcp/truthwright_server.py"]
```

**JSON with `mcpServers`:**
```json
{
  "mcpServers": {
    "truthwright": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/truthwright/plugins/truthwright-tracker/mcp/truthwright_server.py"]
    }
  }
}
```

**JSON for VS Code:**
```json
{
  "servers": {
    "truthwright": {
      "type": "stdio",
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/truthwright/plugins/truthwright-tracker/mcp/truthwright_server.py"]
    }
  }
}
```

On Windows, use `python` (or `py`) instead of `python3` if that's how Python is installed.

Optional: set `"env": {"TRUTHWRIGHT_HOME": "/path/to/data"}` to keep data somewhere other than `~/.truthwright`.

## Skills in other agents

- **Agents that support Agent Skills (`SKILL.md`)**: copy the folders in `plugins/truthwright/skills/` into the agent's skills directory (check your agent's docs for the location). Each skill only refers to files inside its own folder, so it works as-is.
- **Any other agent or chat app**: paste the relevant `SKILL.md` as instructions (or add it to your project's `AGENTS.md` / custom instructions), and connect the MCP server above.

## Web chat apps (e.g. ChatGPT on the web)

Web chat apps can only connect to **remote** MCP servers over HTTPS, while Truthwright's server runs locally on your computer. Until a hosted HTTP version exists, use Truthwright in a desktop/CLI app from the tables above, or paste a `SKILL.md` into a project's instructions to get the workflow without the tracker.
