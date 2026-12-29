"""Read declarations only. Never import a skill or follow its instructions."""

from collections.abc import Iterable, Iterator
from pathlib import Path
import re

import yaml


def locations(home: Path) -> Iterator[tuple[str, Path]]:
    for source, directory in (
        ("Codex", ".codex/skills"),
        ("Agents", ".agents/skills"),
        ("Claude Code", ".claude/skills"),
        ("OpenCode", ".config/opencode/skills"),
        ("Hermes", ".hermes/skills"),
        ("GapCode", ".gapcode/skills"),
        ("Gemini", ".gemini/skills"),
        ("Antigravity", ".gemini/antigravity/builtin/skills"),
        ("Antigravity", ".gemini/antigravity/builtin/contrib/skills"),
        ("OpenClaw", ".openclaw/skills"),
    ):
        yield source, home / directory
    for label, pattern in (
        ("Codex plugin cache", ".codex/plugins/cache/*/*/*/skills"),
        ("Claude plugin cache", ".claude/plugins/cache/*/*/*/skills"),
        ("Antigravity plugins", ".gemini/config/plugins/*/skills"),
        ("OpenClaw", ".openclaw/workspace*/skills"),
    ):
        for root in sorted(home.glob(pattern)):
            yield label, root


def discover(root: Path) -> Iterator[Path]:
    """Bound depth to avoid pulling dependency trees and fixture packs into the index."""
    excluded = {"node_modules", "vendor", ".git", ".venv", "__pycache__"}
    for glob in ("SKILL.md", "*/SKILL.md", "*/*/SKILL.md", "*/browser-skills/*/SKILL.md"):
        for path in sorted(root.glob(glob)):
            if not excluded.intersection(path.relative_to(root).parts) and path.is_file():
                yield path


def read_header(file: Path) -> tuple[str, str, str | None]:
    fallback = file.parent.name
    try:
        with file.open("rb") as stream:
            text = stream.read(65536).decode("utf-8-sig", errors="replace")
        header = re.match(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?$", text, re.M | re.S)
        if not header:
            return fallback, "", "missing or oversized header"
        data = yaml.safe_load(header[1])
        if not isinstance(data, dict):
            return fallback, "", "invalid metadata"
        name, desc = data.get("name"), data.get("description")
        if not isinstance(name, str) or not name.strip():
            return fallback, "", "missing name"
        if not isinstance(desc, str) or not desc.strip():
            return name.strip(), "", "missing description"
        return name.strip(), " ".join(desc.split()), None
    except (OSError, yaml.YAMLError, RecursionError, ValueError):
        return fallback, "", "unreadable file or invalid YAML"


def collect(roots: Iterable[tuple[str, Path]]) -> list[dict]:
    records = {}
    cache = {}
    for source, root in roots:
        for file in discover(root):
            real = file.resolve()
            if real not in cache:
                cache[real] = read_header(file)
            name, description, warning = cache[real]
            item = records.setdefault(
                name.casefold(),
                {
                    "name": name,
                    "description": description,
                    "sources": [],
                    "paths": [],
                    "warnings": [],
                    "variants": [],
                },
            )
            if not item["description"]:
                item["description"] = description
            if source not in item["sources"]:
                item["sources"].append(source)
            if str(real) not in item["paths"]:
                item["paths"].append(str(real))
                item["variants"].append({"path": str(real), "description": description})
                if warning:
                    item["warnings"].append(warning)
    return [records[key] for key in sorted(records)]
