"""Static triage only. Never read paths, execute commands, or quote source lines."""

from pathlib import PurePosixPath
import re

import yaml

_HOSTS = ("claude", "codex", "antigravity")
_HEADER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?$", re.M | re.S)

# Require concrete host markers. A product name by itself may be a comparison.
_HOST_RULES = {
    "claude": r"\.claude[/\\]|\bCLAUDE_(?:PLUGIN_ROOT|PROJECT_DIR|CONFIG_DIR|SKILL_DIR)\b"
    r"|\b(?:AskUserQuestion|TodoWrite|EnterPlanMode|ExitPlanMode)\b"
    r"|\bclaude\s+(?:mcp|plugin|--|-p\b)|\bCLAUDE\.md\b",
    "codex": r"\.codex[/\\]|\bCODEX_(?:HOME|SKILL_DIR|THREAD_ID)\b"
    r"|\bcodex\s+(?:exec|mcp|app-server|--)|\bmcp__codex_",
    "antigravity": r"\.gemini[/\\]antigravity\b|\.agent[/\\](?:workflows|skills)[/\\]"
    r"|\bANTIGRAVITY_(?:HOME|SKILLS_DIR)\b"
    r"|\b(?:notify_user|task_boundary|browser_subagent)\b",
}
for _host in _HOSTS:
    _name = r"claude(?: code)?" if _host == "claude" else _host
    _HOST_RULES[_host] += (
        rf"|\b(?:requires?|only (?:in|on)|must use|run (?:in|on))\s+{_name}\b"
        rf"|\b{_name}(?:[- ]only|\s+(?:is )?required)\b"
    )

_RULES = {
    "MCP tools": r"\bmcp__|\bmcp\s+(?:server|tool)s?\b",
    "Credentials": r"\b(?:[a-z0-9]+_)*(?:api[_ -]?key|access[_ -]?token|auth[_ -]?token|"
    r"client[_ -]?secret|private[_ -]?key|password|credentials?)s?\b"
    r"|\b(?:[a-z0-9]+_)+token\b|\b(?:oauth2?|gh auth login)\b",
    "Python": r"\b(?:python(?:3(?:\.\d+)?)?|pip3?|uv run)\b(?=\s+[-\w./$]|$)|\.py\b",
    "Node.js": r"\b(?:npm|npx|pnpm|yarn|node)\s+[-\w@./$]|\.[cm]?js\b",
    "Bun": r"\bbunx?\s+[-\w@./$]",
    "Shell": r"(?:^|\s|/|\x60)(?:ba|z|da|k|fi)?sh\b|\.(?:ba|z)?sh\b",
    "PowerShell": r"\b(?:powershell|pwsh)\b|\.ps1\b",
    "Docker": r"\bdocker(?:-compose)?\s+(?:run|build|compose|exec|pull|up)\b",
    "External tools": r"\b(?:requires?|needs?|install)\s+(?:the\s+)?(?:[\w-]+\s+)?(?:CLI|tools?)\b"
    r"|\b(?:curl|wget|jq|ffmpeg|pandoc|gh|kubectl)\s+[-\w./$]",
}
_SUFFIX = {
    ".py": "Python",
    ".js": "Node.js",
    ".mjs": "Node.js",
    ".cjs": "Node.js",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".ps1": "PowerShell",
    ".rb": "Ruby",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
}
_MANIFESTS = {"requirements.txt", "package.json", "pyproject.toml", "Pipfile", "Gemfile", "go.mod"}
_TOOLS = {"allowed-tools", "required-tools", "tools", "requires", "dependencies"}


def _metadata(folder, text, mark):
    header = _HEADER.match(text[:65536])
    if not header:
        mark("Missing or oversized header")
        return
    try:
        # Reject aliases before construction so merge keys cannot expand unboundedly.
        if any(isinstance(t, yaml.tokens.AliasToken) for t in yaml.scan(header[1])):
            mark("YAML alias")
            return
        data = yaml.safe_load(header[1])
        if not isinstance(data, dict):
            mark("Invalid metadata")
            return
        keys = yaml.compose(header[1], Loader=yaml.SafeLoader).value
    except (yaml.YAMLError, RecursionError, ValueError, OverflowError):
        mark("Invalid YAML")
        return

    lines = {}
    for key, _ in keys:
        line = key.start_mark.line + 2
        if key.value in lines:
            mark("Duplicate field", line)
        lines[key.value] = line
        if key.value in _TOOLS and data.get(key.value):
            mark("Tool declarations", line, review=False)
    for field in ("name", "description"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            mark("Missing " + field, lines.get(field, 1))
        elif field == "name" and value.strip() != folder:
            mark("Name mismatch", lines[field])


def assess(folder: str, text: str, scripts: dict[str, str]) -> dict:
    """Return the first source location per signal. Review overrides setup."""
    evidence = {}
    review_hosts = set()
    text = text.removeprefix("\ufeff")

    def mark(label, line=1, *, review=True, file="SKILL.md"):
        evidence.setdefault(label, f"{label} · {file}:{line}")
        if review:
            review_hosts.update(_HOSTS)

    _metadata(folder, text, mark)
    for path, source in [("SKILL.md", text), *sorted(scripts.items())]:
        file = PurePosixPath(path.replace("\\", "/"))
        runtime = _SUFFIX.get(file.suffix.lower())
        manifest = file.name in _MANIFESTS
        if file.is_absolute() or ".." in file.parts or re.search(r"[\x00-\x1f]|^[a-zA-Z]:", path):
            file = PurePosixPath("script")
        if runtime:
            mark(runtime, file=file, review=False)
        if manifest:
            mark("Dependency manifest", file=file, review=False)
        for line, content in enumerate(source.splitlines(), 1):
            for host, pattern in _HOST_RULES.items():
                label = host.title() + " integration"
                if label not in evidence and re.search(pattern, content, re.I):
                    mark(label, line, file=file, review=False)
                    review_hosts.update(h for h in _HOSTS if h != host)
            for label, pattern in _RULES.items():
                if label not in evidence and re.search(pattern, content, re.I):
                    mark(label, line, file=file, review=False)

    default = "setup" if evidence else "candidate"
    return {
        "compat": {host: "review" if host in review_hosts else default for host in _HOSTS},
        "flags": list(evidence),
        "evidence": list(evidence.values()),
    }
