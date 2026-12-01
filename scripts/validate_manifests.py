#!/usr/bin/env python3
"""Validate the marketplace, plugin manifest, MCP config, skills and agents.

Standard library only. Exit code 1 on any error.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []


def err(msg):
    errors.append(msg)


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        err(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
        return {}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        err(f"{path.relative_to(ROOT)}: missing YAML frontmatter")
        return {}, text
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"')
    return fields, text[m.end():]


KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

MARKET = ROOT / ".claude-plugin" / "marketplace.json"
if MARKET.exists():
    market = load_json(MARKET)
    for key in ("name", "owner", "plugins"):
        if key not in market:
            err(f"marketplace.json: missing '{key}'")
else:
    # Branches without a Claude marketplace (e.g. chatgpt-plugin): validate every plugin folder.
    market = {"plugins": [
        {"name": d.name, "source": f"./plugins/{d.name}"}
        for d in sorted((ROOT / "plugins").iterdir()) if (d / ".claude-plugin" / "plugin.json").exists()
    ]}

for entry in market.get("plugins", []):
    source = entry.get("source", "")
    if ".." in source:
        err(f"marketplace entry {entry.get('name')}: source contains '..'")
    pdir = (ROOT / source).resolve()
    if not pdir.is_dir():
        err(f"marketplace entry {entry.get('name')}: source not found: {source}")
        continue
    manifest = load_json(pdir / ".claude-plugin" / "plugin.json")
    if manifest.get("name") != entry.get("name"):
        err(f"plugin name '{manifest.get('name')}' != marketplace entry '{entry.get('name')}'")
    if not KEBAB.match(manifest.get("name", "")):
        err("plugin name must be kebab-case")
    for key in ("version", "description", "author", "license"):
        if key not in manifest:
            err(f"plugin.json: missing '{key}'")
    icon = manifest.get("icon")
    if icon and not (pdir / icon).is_file():
        err(f"plugin.json: icon not found: {icon}")

    mcp = load_json(pdir / ".mcp.json") if (pdir / ".mcp.json").exists() else {}
    for name, server in mcp.get("mcpServers", {}).items():
        for arg in server.get("args", []):
            local = arg.replace("${CLAUDE_PLUGIN_ROOT}/", "")
            if local != arg and not (pdir / local).is_file():
                err(f".mcp.json server {name}: file not found: {local}")

    skills = sorted((pdir / "skills").glob("*/SKILL.md"))
    if not skills and not mcp:
        err(f"{entry.get('name')}: no skills or MCP servers found")
    for skill in skills:
        fields, body = frontmatter(skill)
        rel = skill.relative_to(ROOT)
        if fields.get("name") != skill.parent.name:
            err(f"{rel}: name '{fields.get('name')}' must match folder '{skill.parent.name}'")
        if len(fields.get("description", "")) < 40:
            err(f"{rel}: description missing or too short")
        for ref in re.findall(r"`((?:references|templates)/[^`\s]+)`", body):
            if not (skill.parent / ref).exists():
                err(f"{rel}: referenced file not found: {ref}")
    for agent in sorted((pdir / "agents").glob("*.md")):
        fields, _ = frontmatter(agent)
        if not fields.get("name") or not fields.get("description"):
            err(f"{agent.relative_to(ROOT)}: needs name and description")

# ChatGPT / Codex package manifest (chatgpt/.codex-plugin/plugin.json), when present.
CODEX = ROOT / "chatgpt" / ".codex-plugin" / "plugin.json"
if CODEX.exists():
    cm = load_json(CODEX)
    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", cm.get("name", "")) or len(cm.get("name", "")) > 64:
        err("codex plugin.json: name must be lowercase letters, numbers and single hyphens (max 64)")
    if not re.match(r"^\d+\.\d+\.\d+$", cm.get("version", "")):
        err("codex plugin.json: version must be semantic, e.g. 1.0.0")
    if not cm.get("description") or len(cm["description"]) > 4000:
        err("codex plugin.json: description is required (max 4000 characters)")
    if not cm.get("author", {}).get("name"):
        err("codex plugin.json: author.name is required")
    ui = cm.get("interface", {})
    for key, limit in (("displayName", 30), ("shortDescription", 30), ("longDescription", 4000), ("developerName", 80)):
        if not ui.get(key) or len(ui[key]) > limit:
            err(f"codex plugin.json: interface.{key} is required (max {limit} characters)")
    for key in ("category", "composerIcon", "logo"):
        if not ui.get(key):
            err(f"codex plugin.json: interface.{key} is required")
    if not isinstance(ui.get("capabilities"), list):
        err("codex plugin.json: interface.capabilities must be a list ([] if none)")
    if "mcpServers" in cm or (ROOT / "chatgpt" / ".mcp.json").exists():
        err("codex package is skills-only: remove MCP configuration")

if errors:
    print("Validation failed:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print(f"Validation passed ({len(market.get('plugins', []))} plugins, "
      f"{sum(1 for _ in ROOT.glob('plugins/*/skills/*/SKILL.md'))} skills)")
