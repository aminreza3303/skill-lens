import unittest

from lens.compat import assess


DOC = "---\nname: sketch\ndescription: >\n  Draw a rough outline.\n---\n"


class CompatibilityTests(unittest.TestCase):
    def test_candidate_with_plain_markdown(self):
        text = "\ufeff" + DOC.replace("\n", "\r\n") + "Compare Codex, Claude and Antigravity."
        result = assess("sketch", text, {})
        self.assertEqual(set(result["compat"].values()), {"candidate"})
        self.assertEqual(result["evidence"], [])

    def test_invalid_headers_and_fields_require_review_even_with_scripts(self):
        for text in (
            "No header",
            "---\nname: [\n---",
            "---\n- sketch\n---",
            "---\nname: sketch\n---",
            "---\ndescription: Hello\n---",
            "---\nname: sketch\ndescription: 42\n---",
            "---\nname: &x sketch\ndescription: *x\n---",
            "---\nname: test\nname: sketch\ndescription: hi\n---",
            "---\nname: !!python/object:example {}\ndescription: hi\n---",
        ):
            with self.subTest(text=text):
                result = assess("sketch", text, {"run.py": "raise Exception()"})
                self.assertEqual(set(result["compat"].values()), {"review"})

    def test_name_mismatch_locates_field(self):
        result = assess("renamed", DOC, {})
        self.assertIn("Name mismatch", result["flags"])
        self.assertIn("SKILL.md:2", result["evidence"][0])
        self.assertEqual(set(result["compat"].values()), {"review"})

    def test_explicit_host_markers(self):
        for host, line in [
            ("claude", "Call AskUserQuestion now."),
            ("codex", "Read $CODEX_HOME/skills/sketch."),
            ("claude", "Requires Claude Code."),
            ("codex", "Codex-only command."),
            ("antigravity", "Use ~/.gemini/antigravity/skills."),
        ]:
            with self.subTest(host=host):
                result = assess("sketch", DOC + line, {})
                for key, status in result["compat"].items():
                    self.assertEqual(status, "setup" if key == host else "review")
                self.assertIn("SKILL.md:6", result["evidence"][0])

    def test_conflicting_host_markers(self):
        result = assess("sketch", DOC + "Load ~/.claude/skills", {"run.sh": "codex exec"})
        self.assertEqual(set(result["compat"].values()), {"review"})

    def test_declarations_and_runtime_markers(self):
        text = DOC.replace("name:", "allowed-tools: [Read, Write]\nname:")
        result = assess("sketch", text + "bash launch.sh\nnode convert.js\nmcp__demo\n", {})
        self.assertEqual(set(result["compat"].values()), {"setup"})
        self.assertTrue(
            {"Tool declarations", "Shell", "Node.js", "MCP tools"} <= set(result["flags"])
        )

    def test_evidence_does_not_copy_script_contents(self):
        result = assess(
            "sketch",
            DOC,
            {
                "scripts/render.py": 'raise RuntimeError()\nDEMO_API_KEY="invented-secret"\n',
                "scripts/requirements.txt": "example",
            },
        )
        self.assertEqual(set(result["compat"].values()), {"setup"})
        self.assertIn("Credentials · scripts/render.py:2", result["evidence"])
        self.assertIn("Python", result["flags"])
        self.assertIn("Dependency manifest", result["flags"])
        self.assertNotIn("invented-secret", repr(result))

    def test_first_signal_only_and_no_traversal_paths(self):
        result = assess("sketch", DOC, {"../other.sh": "#!/bin/sh\nbash task.sh\n"})
        self.assertEqual(result["flags"], ["Shell"])
        self.assertNotIn("../", repr(result))
