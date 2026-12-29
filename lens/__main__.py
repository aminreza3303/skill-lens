"""Build a private, offline skill inventory or the fictional example site."""

import argparse
import json
from pathlib import Path

from .inventory import collect, locations

HERE = Path(__file__).parent
PROJECT = HERE.parent


def render(rows: list[dict], demo: bool) -> str:
    payload = json.dumps({"demo": demo, "rows": rows}, ensure_ascii=False)
    # HTML parsers recognize closing script tags even inside JSON strings.
    payload = payload.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    page = (HERE / "page.html").read_text(encoding="utf-8")
    for name in ("style.css", "rank.js", "app.js"):
        page = page.replace("{{" + name + "}}", (HERE / name).read_text(encoding="utf-8"))
    return page.replace("{{inventory}}", payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--demo", action="store_true", help="use the fictional demo inventory only")
    modes.add_argument("--root", action="append", type=Path, help="scan only these skill folders")
    parser.add_argument("--out", type=Path, help="private report directory outside the checkout")
    args = parser.parse_args()
    if args.demo:
        if args.out:
            parser.error("demo builds only write docs/demo/index.html")
        out = PROJECT / "docs" / "demo"
        rows = json.loads((PROJECT / "examples/demo.json").read_text(encoding="utf-8"))
    else:
        out = (args.out or Path.home() / "SkillLens").expanduser().resolve()
        if out == PROJECT or PROJECT in out.parents:
            parser.error("keep local skill metadata outside the source repository")
        roots = list(locations(Path.home()))
        if args.root:
            roots = [(str(p.expanduser()), p.expanduser()) for p in args.root]
            if any(not p.is_dir() for _, p in roots):
                parser.error("each --root must be a directory")
        rows = collect(roots)
        if not rows:
            parser.error("no SKILL.md files found")
    out.mkdir(parents=True, exist_ok=True, mode=0o700)
    page = out / ("index.html" if args.demo else "inventory.html")
    page.write_text(render(rows, args.demo), encoding="utf-8")
    if not args.demo:
        data = out / "inventory.json"
        data.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for path in (data, page):
            path.chmod(0o600)
    print(f"{len(rows)} distinct names in {page}")


if __name__ == "__main__":
    main()
