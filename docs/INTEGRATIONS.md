# Using CareerForge in different AI apps

CareerForge has two parts, and each works on its own:

1. **Skills** (`plugins/careerforge/skills/*/SKILL.md`): plain-Markdown workflows in the open Agent Skills format.
2. **MCP server** (`plugins/careerforge/mcp/careerforge_server.py`): a local stdio server using the open Model Context Protocol. It needs only `python3` (3.10+).

First clone the repo somewhere permanent:

```bash
git clone https://github.com/basilcm/careerforge ~/careerforge
```

The server path used below is then `~/careerforge/plugins/careerforge/mcp/careerforge_server.py`. Use the absolute path (e.g. `/Users/you/careerforge/...` or `C:\\Users\\you\\careerforge\\...`) where an app doesn't expand `~`.

## Apps with plugin marketplaces

```
/plugin marketplace add basilcm/careerforge
/plugin install careerforge@careerforge
```

This installs the skills, agents and MCP server together.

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
[mcp_servers.careerforge]
command = "python3"
args = ["/ABSOLUTE/PATH/careerforge/plugins/careerforge/mcp/careerforge_server.py"]
```

**JSON with `mcpServers`:**
```json
{
  "mcpServers": {
    "careerforge": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/careerforge/plugins/careerforge/mcp/careerforge_server.py"]
    }
  }
}
```

**JSON for VS Code:**
```json
{
  "servers": {
    "careerforge": {
      "type": "stdio",
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/careerforge/plugins/careerforge/mcp/careerforge_server.py"]
    }
  }
}
```

On Windows, use `python` (or `py`) instead of `python3` if that's how Python is installed.

Optional: set `"env": {"CAREERFORGE_HOME": "/path/to/data"}` to keep data somewhere other than `~/.careerforge`.

## Skills in other agents

- **Agents that support Agent Skills (`SKILL.md`)**: copy the folders in `plugins/careerforge/skills/` into the agent's skills directory (check your agent's docs for the location). Each skill only refers to files inside its own folder, so it works as-is.
- **Any other agent or chat app**: paste the relevant `SKILL.md` as instructions (or add it to your project's `AGENTS.md` / custom instructions), and connect the MCP server above.

## Web chat apps (e.g. ChatGPT on the web)

Web chat apps can only connect to **remote** MCP servers over HTTPS, while CareerForge's server runs locally on your computer. Until a hosted HTTP version exists, use CareerForge in a desktop/CLI app from the tables above, or paste a `SKILL.md` into a project's instructions to get the workflow without the tracker.
