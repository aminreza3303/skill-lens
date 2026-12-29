import json
from pathlib import Path
import re
import unittest

from lens.__main__ import render, PROJECT


class ReportTests(unittest.TestCase):
    def test_metadata_cannot_terminate_script(self):
        rows = [{"name": "</script><script>alert(1)</script>", "description": "<b>test</b>"}]
        page = render(rows, demo=False)
        payload = re.search(r'application/json">(.*?)</script>', page)[1]
        self.assertNotIn("<", payload)
        self.assertEqual(json.loads(payload)["rows"], rows)

    def test_published_page_is_demo_only(self):
        rows = json.loads((PROJECT / "examples/demo.json").read_text(encoding="utf-8"))
        published = (PROJECT / "docs/demo/index.html").read_text(encoding="utf-8")
        self.assertTrue(all(not row["paths"] for row in rows))
        self.assertNotIn(str(Path.home()) + "/", published)
        self.assertEqual(published, render(rows, demo=True))
