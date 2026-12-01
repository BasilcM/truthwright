#!/usr/bin/env python3
"""Build the ChatGPT / Codex plugin ZIP from this repository.

Combines chatgpt/ (Codex manifest and README), the shared icon with the shared skills in
plugins/truthwright/skills, so both directories ship the same skills.

Usage: python3 scripts/build_chatgpt_zip.py [output.zip]
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "truthwright-chatgpt.zip"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sources = [(p, p.relative_to(ROOT / "chatgpt")) for p in (ROOT / "chatgpt").rglob("*") if p.is_file()]
    skills = ROOT / "plugins" / "truthwright" / "skills"
    sources += [(p, Path("skills") / p.relative_to(skills)) for p in skills.rglob("*") if p.is_file()]
    sources.append((ROOT / "LICENSE", Path("LICENSE")))
    icon = ROOT / "plugins" / "truthwright" / ".claude-plugin" / "icon.png"  # 1024x1024 PNG
    sources += [(icon, Path("assets/icon.png")), (icon, Path("assets/logo.png"))]
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for src, arc in sorted(sources, key=lambda s: str(s[1])):
            if src.name == ".DS_Store" or "__pycache__" in src.parts:
                continue
            zf.write(src, arc.as_posix())
    print(f"Wrote {OUT} ({len(sources)} files)")


if __name__ == "__main__":
    main()
