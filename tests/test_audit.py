import csv
import json
import unittest

from lens.audit import ROOT, HOSTS, STATES, STAGES, summary
from lens.fetch import SOURCES


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / "docs/skills.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads((ROOT / "data/manifest.json").read_text())

    def test_unique_sources_and_files(self):
        names = {r["name"].lower() for r in self.rows}
        self.assertEqual(len(names), 1000)
        self.assertEqual(len(self.rows), 1000)
        self.assertEqual(len({r["blob"] for r in self.rows}), 1000)
        urls = set()
        for key, source in self.manifest.items():
            self.assertEqual(SOURCES[key], source["repo"])
            self.assertRegex(source["commit"], r"^[0-9a-f]{40}$")
            for item in source["skills"]:
                self.assertIn("SKILL.md", item["files"])
                urls.add(
                    f"https://github.com/{source['repo']}/blob/{source['commit']}/{item['dir']}/SKILL.md"
                )
        self.assertEqual(urls, {r["url"] for r in self.rows})

    def test_evidence_refers_to_files_pinned_for_that_skill(self):
        # A global set of URLs cannot catch swapped rows or citations borrowed
        # from another skill. Check each published location against its own pin.
        pins = {
            (source["repo"], item["dir"].split("/")[-1]): (source["commit"], item)
            for source in self.manifest.values()
            for item in source["skills"]
        }
        for row in self.rows:
            with self.subTest(skill=row["name"]):
                commit, item = pins[row["source"], row["name"]]
                self.assertEqual(
                    row["url"],
                    f"https://github.com/{row['source']}/blob/{commit}/{item['dir']}/SKILL.md",
                )
                self.assertEqual(row["code"] + row["manifests"], len(item["files"]) - 1)
                self.assertEqual(len(row["flags"]), len(set(row["flags"])))
                for flag, citation in zip(row["flags"], row["evidence"], strict=True):
                    label, location = citation.split(" · ", 1)
                    path, line = location.rsplit(":", 1)
                    self.assertEqual(label, flag)
                    self.assertIn(path, item["files"])
                    self.assertRegex(line, r"^[1-9][0-9]*$")

    def test_evidence_and_hosts(self):
        for row in self.rows:
            self.assertIn(row["stage"], STAGES)
            self.assertEqual(set(row["compat"]), set(HOSTS))
            self.assertTrue(set(row["compat"].values()) <= set(STATES))
            self.assertEqual(len(row["flags"]), len(row["evidence"]))
            self.assertEqual(not row["flags"], set(row["compat"].values()) == {"candidate"})
            self.assertNotIn("/Users/", str(row))
            if row["rule"] == "editorial":
                self.assertTrue(row["reason"])

    def test_summary_and_csv(self):
        expected = json.loads((ROOT / "docs/summary.json").read_text())
        self.assertEqual(summary(self.rows), expected)
        with (ROOT / "docs/skills.csv").open(encoding="utf-8-sig", newline="") as f:
            entries = list(csv.DictReader(f))
        self.assertEqual(len(entries), len(self.rows))
        for csvrow, row in zip(entries, self.rows):
            with self.subTest(skill=row["name"]):
                expected = {
                    **row,
                    **row["compat"],
                    "cues": ", ".join(row["cues"]),
                    "flags": ", ".join(row["flags"]),
                    "evidence": " | ".join(row["evidence"]),
                }
                del expected["compat"]
                for key, value in expected.items():
                    text = str(value)
                    expected[key] = "'" + text if text.startswith(("=", "+", "-", "@")) else text
                self.assertEqual(csvrow, expected)

    def test_stage_review_is_consistent(self):
        fixes = json.loads((ROOT / "data/stage-review.json").read_text())
        final = {r["name"]: [r["stage"], r["reason"]] for r in self.rows if r["rule"] == "editorial"}
        self.assertEqual(fixes, final)
