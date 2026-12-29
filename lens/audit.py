"""Recompute the public dataset from the four pinned source checkouts."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
import subprocess

from .compat import assess
from .stages import classify, STAGES

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ("claude", "codex", "antigravity")
STATES = ("candidate", "setup", "review")
MANIFESTS = {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Pipfile", "Gemfile"}
CATEGORIES = {
    "Discovery": "research market-research",
    "Planning": "product project-management business",
    "Design": "design graphic-design accessibility",
    "Build": "programming-languages frontend data-engineering agent-tooling llm-development architecture skill-authoring development developer-tools backend mobile agent-orchestration version-control ai-ml database ai-agents mcp api-integration",
    "Quality": "testing code-quality debugging agent-evaluation test-automation",
    "Operations": "operations reliability monitoring cloud devops containers",
    "Growth": "seo marketing social-media sales analytics conversion-optimization",
}
FALLBACK = {category: stage for stage, cats in CATEGORIES.items() for category in cats.split()}


def read_snapshot(directory, source):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(directory), *args])

    if git("rev-parse", "HEAD").decode().strip() != source["commit"]:
        raise ValueError(f"Wrong revision for {directory}")
    # Read the committed blobs, never execute files or trust working-tree paths.
    specs = [skill["dir"] + "/" + f for skill in source["skills"] for f in skill["files"]]
    proc = subprocess.run(
        ["git", "-C", str(directory), "cat-file", "--batch"],
        input="".join("HEAD:" + p + "\n" for p in specs).encode(),
        stdout=subprocess.PIPE,
        check=True,
    )
    data = proc.stdout
    offset = 0
    files = {}
    for path in specs:
        end = data.index(b"\n", offset)
        fields = data[offset:end].split()
        if len(fields) != 3 or fields[1] != b"blob":
            raise ValueError("Missing source file " + path)
        size = int(fields[-1])
        files[path] = (
            fields[0].decode(),
            data[end + 1 : end + 1 + size].decode("utf-8-sig", "replace"),
        )
        offset = end + size + 2
    return files


def audit(source_dir, manifest):
    seen = set()
    overrides = json.loads((ROOT / "data/stage-review.json").read_text(encoding="utf-8"))
    for key, source in manifest.items():
        files = read_snapshot(source_dir / key, source)
        for item in source["skills"]:
            folder = item["dir"]
            slug = folder.split("/")[-1]
            blob, text = files[folder + "/SKILL.md"]
            if blob in seen:
                raise ValueError("Repeated instructions: " + folder)
            seen.add(blob)
            scripts = {f: files[folder + "/" + f][1] for f in item["files"] if f != "SKILL.md"}
            result = assess(slug, text, scripts)
            description = metadata_description(text)
            stage, cues = classify(slug, description)
            category = item.get("category", "")
            rule = "keywords" if stage != "Cross-functional" else "tie" if cues else "no cue"
            if not cues and category in FALLBACK:
                stage = FALLBACK[category]
                rule = "source category"
            reason = ""
            if slug in overrides:
                stage, reason = overrides[slug]
                rule = "editorial"
            yield {
                "reason": reason,
                "name": slug,
                "stage": stage,
                "rule": rule,
                "cues": cues,
                "category": category,
                "source": source["repo"],
                "url": f"https://github.com/{source['repo']}/blob/{source['commit']}/{folder}/SKILL.md",
                "blob": blob,
                "code": sum(Path(f).name not in MANIFESTS for f in scripts),
                "manifests": sum(Path(f).name in MANIFESTS for f in scripts),
                **result,
            }


def metadata_description(text):
    import yaml

    try:
        parts = text[:65536].split("---", 2)
        if len(parts) != 3 or parts[0].strip():
            return ""
        data = yaml.safe_load(parts[1])
        desc = data.get("description") if isinstance(data, dict) else None
        return desc if isinstance(desc, str) else ""
    except (ValueError, RecursionError, yaml.YAMLError):
        return ""


def summary(rows):
    return {
        "skills": len(rows),
        "withCode": sum(bool(r["code"]) for r in rows),
        "codeFiles": sum(r["code"] for r in rows),
        "manifests": sum(r["manifests"] for r in rows),
        "stages": dict(Counter(r["stage"] for r in rows)),
        "stageRules": dict(Counter(r["rule"] for r in rows)),
        "sources": dict(Counter(r["source"] for r in rows)),
        "hosts": {h: dict(Counter(r["compat"][h] for r in rows)) for h in HOSTS},
        "allCandidates": sum(all(s == "candidate" for s in r["compat"].values()) for r in rows),
        "flags": dict(Counter(k for r in rows for k in r["flags"]).most_common()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "data/manifest.json").read_text())
    rows = sorted(audit(args.source_dir, manifest), key=lambda r: r["name"].lower())
    if len({r["name"].lower() for r in rows}) != 1000:
        raise ValueError("Expected exactly 1000 unique folders")
    out = ROOT / "docs"
    result = summary(rows)
    print(json.dumps(result, indent=2))
    (out / "skills.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    with (out / "skills.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "name",
                "stage",
                "rule",
                "reason",
                "cues",
                "category",
                "source",
                *HOSTS,
                "code",
                "manifests",
                "flags",
                "evidence",
                "url",
                "blob",
            ]
        )
        for r in rows:
            values = [
                r["name"],
                r["stage"],
                r["rule"],
                r["reason"],
                ", ".join(r["cues"]),
                r["category"],
                r["source"],
                *(r["compat"][h] for h in HOSTS),
                r["code"],
                r["manifests"],
                ", ".join(r["flags"]),
                " | ".join(r["evidence"]),
                r["url"],
                r["blob"],
            ]
            writer.writerow(
                [
                    "'" + s if isinstance(s, str) and s.startswith(("=", "+", "-", "@")) else s
                    for s in values
                ]
            )


if __name__ == "__main__":
    main()
