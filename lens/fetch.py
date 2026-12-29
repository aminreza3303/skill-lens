"""Fetch only the locked public inputs. Does not install or run the skills."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

from .audit import ROOT

SOURCES = {
    "anthropics": "anthropics/skills",
    "openai": "openai/skills",
    "ecc": "affaan-m/ECC",
    "sickn33": "sickn33/agentic-awesome-skills",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "data/manifest.json").read_text())
    for key, source in manifest.items():
        repo = SOURCES[key]
        rev = source["commit"]
        if source["repo"] != repo or not re.fullmatch("[a-f0-9]{40}", rev):
            raise ValueError("Unexpected source or revision")
        folder = args.destination / key
        folder.mkdir(parents=True, exist_ok=False)

        def git(*args):
            subprocess.run(["git", "-C", str(folder), *args], check=True)

        git("init", "-q")
        git("remote", "add", "origin", f"https://github.com/{repo}.git")
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "--depth=1", "--no-tags", "--filter=blob:none", "origin", rev)
        git("update-ref", "HEAD", rev)
        # Sparse checkout batches downloads and avoids fetching unrelated assets.
        patterns = []
        for skill in source["skills"]:
            for file in skill["files"]:
                path = skill["dir"] + "/" + file
                if (
                    ".." in PurePosixPath(path).parts
                    or not path.startswith("skills/")
                    or "\n" in path
                ):
                    raise ValueError("Unexpected input path")
                patterns.append("/" + path)
        (folder / ".git/info/sparse-checkout").write_text("\n".join(patterns) + "\n")
        git("config", "core.sparseCheckout", "true")
        git("config", "core.sparseCheckoutCone", "false")
        git("read-tree", "-mu", "HEAD")


if __name__ == "__main__":
    main()
