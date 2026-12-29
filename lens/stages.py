"""Explainable lifecycle hints from English skill names and descriptions."""

import re

# Phrases are matched before individual words. Keep generic terms like
# "product", "review", "report" and "agent" out of the single-word rules.
_RULES = {
    "Discovery": (
        "discovery",
        "research",
        "interviews",
        "surveys",
        "ideation",
        "brainstorming",
        "customer interview",
        "user interview",
        "user research",
        "ux research",
        "market research",
        "customer feedback",
        "competitive analysis",
        "competitor analysis",
        "product discovery",
        "problem validation",
        "jobs to be done",
        "usability study",
    ),
    "Planning": (
        "prd",
        "prds",
        "roadmap",
        "roadmaps",
        "requirements",
        "backlog",
        "prioritization",
        "planning",
        "sprint planning",
        "product management",
        "product strategy",
        "product requirements",
        "product spec",
        "technical spec",
        "feature spec",
        "user story",
        "user stories",
        "acceptance criteria",
        "project plan",
        "plan review",
        "engineering plan",
        "architecture review",
        "implementation plan",
    ),
    "Design": (
        "design",
        "ui",
        "ux",
        "figma",
        "wireframe",
        "wireframes",
        "prototype",
        "prototypes",
        "prototyping",
        "typography",
        "mockup",
        "mockups",
        "interaction design",
        "visual hierarchy",
        "user interface",
        "user experience",
        "design system",
        "design review",
        "responsive layout",
        "user flow",
        "user flows",
    ),
    "Build": (
        "coding",
        "code",
        "implement",
        "implementation",
        "refactor",
        "refactoring",
        "debug",
        "debugging",
        "backend",
        "frontend",
        "programming",
        "compiler",
        "traceback",
        "sdk",
        "api integration",
        "write code",
        "fix bugs",
        "bug fix",
        "database migration",
        "web development",
        "app development",
        "source code",
        "scaffold",
        "scaffolding",
        "build",
        "profiling",
        "flame graphs",
        "python exception",
    ),
    "Quality": (
        "qa",
        "pytest",
        "tests",
        "testing",
        "test",
        "regression",
        "lint",
        "linting",
        "coverage",
        "benchmark",
        "evaluation",
        "evals",
        "e2e",
        "playwright",
        "quality assurance",
        "code review",
        "pull request review",
        "security audit",
        "accessibility audit",
        "unit tests",
        "integration tests",
        "test suite",
        "test cases",
        "test failures",
        "visual regression",
        "schema drift",
        "evaluate",
        "precision at k",
        "breaking api changes",
        "unsupported claims",
    ),
    "Launch": (
        "launch",
        "deploy",
        "deployment",
        "deployments",
        "deploying",
        "ship",
        "release",
        "releases",
        "rollout",
        "changelog",
        "release notes",
        "release candidate",
        "release checklist",
        "product launch",
        "ci cd",
        "continuous delivery",
        "continuous deployment",
        "app store",
        "canary deployment",
        "feature flags",
    ),
    "Operations": (
        "operations",
        "observability",
        "monitoring",
        "alerting",
        "telemetry",
        "oncall",
        "outage",
        "outages",
        "incident",
        "incidents",
        "postmortem",
        "runbook",
        "runbooks",
        "sre",
        "uptime",
        "on call",
        "incident response",
        "production issue",
        "production outage",
        "service health",
        "customer support",
        "error tracking",
    ),
    "Growth": (
        "growth",
        "marketing",
        "analytics",
        "retention",
        "conversion",
        "conversions",
        "funnel",
        "funnels",
        "cohorts",
        "seo",
        "acquisition",
        "churn",
        "attribution",
        "campaigns",
        "a b test",
        "a b testing",
        "ab testing",
        "product analytics",
        "web analytics",
        "email marketing",
        "content marketing",
        "go to market",
        "conversion rate",
        "landing page",
        "search engine optimization",
        "ad campaign",
    ),
}

STAGES = (*_RULES, "Cross-functional")
_STAGE = {term: stage for stage, terms in _RULES.items() for term in terms}
_WIDTH = max(len(term.split()) for term in _STAGE)


def _matches(text: str):
    """Yield non-overlapping phrases, preserving their first appearance."""
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    words = re.findall(r"[a-z0-9]+", text.lower())
    i = 0
    while i < len(words):
        for width in range(min(_WIDTH, len(words) - i), 0, -1):
            term = " ".join(words[i : i + width])
            if term in _STAGE:
                yield term
                i += width
                break
        else:
            i += 1


def classify(name: str, description: str) -> tuple[str, list[str]]:
    """Return a primary stage and its evidence, or abstain on ties or no match.

    Each distinct term votes once. Phrases get three points, words get one.
    Name matches get double weight. A tie returns the tied stages' evidence.
    """
    votes = {}
    for text, weight in ((name, 2), (description, 1)):
        for term in _matches(text):
            votes.setdefault(term, weight * (3 if " " in term else 1))
    if not votes:
        return "Cross-functional", []

    scores = {}
    for term, points in votes.items():
        stage = _STAGE[term]
        scores[stage] = scores.get(stage, 0) + points
    best = max(scores.values())
    winners = [stage for stage, score in scores.items() if score == best]
    primary = winners[0] if len(winners) == 1 else "Cross-functional"
    return primary, [term for term in votes if _STAGE[term] in winners]
