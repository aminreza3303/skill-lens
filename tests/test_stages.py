import unittest

from lens.stages import STAGES, classify


class StageTests(unittest.TestCase):
    def test_every_stage_has_an_example(self):
        examples = {
            "Discovery": ("field-notes", "Summarize user interviews and market research."),
            "Planning": ("PRD-writer", "Draft product requirements and acceptance criteria."),
            "Design": ("ux", "Prototype a responsive layout in Figma."),
            "Build": ("coding", "Refactor backend code."),
            "Quality": ("test-suite", "Write regression tests for the backend."),
            "Launch": ("ship", "Deploy a release candidate."),
            "Operations": ("on-call", "Triage an incident after a deployment."),
            "Growth": ("metrics", "Measure conversion and retention with product analytics."),
            "Cross-functional": ("format", "Summarize a document."),
        }
        self.assertEqual(set(STAGES), set(examples))
        for expected, args in examples.items():
            with self.subTest(stage=expected):
                self.assertEqual(classify(*args)[0], expected)

    def test_phrases_suppress_misleading_shorter_matches(self):
        self.assertEqual(classify("ux-research", ""), ("Discovery", ["ux research"]))
        self.assertEqual(classify("codeReview", ""), ("Quality", ["code review"]))
        self.assertEqual(classify("A/B_test", ""), ("Growth", ["a b test"]))
        self.assertEqual(classify("implementation-plan", ""), ("Planning", ["implementation plan"]))

    def test_name_counts_more_and_repetition_does_not_inflate_votes(self):
        self.assertEqual(classify("deploy", "Test test TEST deploy."), ("Launch", ["deploy"]))

    def test_evidence_is_stable_and_only_includes_winning_terms(self):
        args = ("marketing", "Track analytics, design and SEO for marketing.")
        self.assertEqual(classify(*args), ("Growth", ["marketing", "analytics", "seo"]))

    def test_ties_keep_evidence(self):
        self.assertEqual(
            classify("helper", "Design and deploy."), ("Cross-functional", ["design", "deploy"])
        )

    def test_no_partial_words_or_matches_across_fields(self):
        self.assertEqual(classify("", ""), ("Cross-functional", []))
        self.assertEqual(classify("contest", "A membership proposal"), ("Cross-functional", []))
        self.assertEqual(classify("release", "notes"), ("Launch", ["release"]))
