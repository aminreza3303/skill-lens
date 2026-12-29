# Skill Lens

Find an agent skill by describing a task. Compare two ranking rules, inspect each word’s contribution and see where duplicate names came from. The result is a single searchable HTML file that works offline.

[Try the fictional catalog](https://aminreza3303.github.io/skill-lens/demo/) · [Inspect the ranker](lens/rank.js) · [Review the evaluation queries](examples/queries.json)

[![A search for retrieval quality shows the score contributed by recall, MRR and other matching words](preview.png)](https://aminreza3303.github.io/skill-lens/demo/)

## An experiment you can repeat

Choose **Check citations** in the demo. The intended result, `citation-check`, lands third with BM25. Switch to **Word overlap** and it moves to second. Select a result to see which terms contributed to its score.

| Ranking rule | Correct first | In the first three | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| BM25 | 14/16 | 16/16 | 0.927 |
| Word overlap | 14/16 | 16/16 | 0.938 |

These are 16 hand-written tasks over 22 fictional skills. Both methods find the right skill first equally often. Simple overlap has a small edge on the remaining queries. This is a reproducible example, too small to choose a universal winner. Add queries from your own workflow before choosing a default.

## Build a private inventory

Use Python 3.10+ from the repository root.

```sh
git clone https://github.com/aminreza3303/skill-lens.git
cd skill-lens
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m lens
```

Open `~/SkillLens/inventory.html` in your browser. The companion `inventory.json` contains the same rows. Running the command again refreshes these files. To restrict scanning, pass one or more directories explicitly.

```sh
python -m lens --root ~/.codex/skills --root ~/.agents/skills --out ~/MySkillReport
```

The default [directory list](lens/inventory.py) covers common agent folders and some plugin caches. Discovery checks the root, one and two levels below it, plus nested browser skills. It skips common vendor paths. A file in a plugin cache does not establish that the plugin is active or authenticated.

**Keep both reports private.** They include descriptions and absolute paths. Scan trusted directories only. The scanner follows skill symlinks, reads YAML metadata from a bounded prefix of each SKILL.md and never launches the skill. Missing or malformed headers fall back to the folder name with a warning. The viewer has no remote scripts or data requests.

## How ranking works

- Resolve aliases to the same path once. Group names case-insensitively and keep each source and description for inspection. Search uses the first nonempty description for a name, even when filtering by source.
- Match full Unicode tokens from the name and description. Exact names take precedence. Scores still show the underlying ranking rule.
- Word overlap gives each shared query token one point. BM25 gives rarer terms more weight, saturates repeated terms and adjusts for document length. It uses k₁ = 1.2 and b = 0.75. The source filter changes the corpus and therefore the statistics.
- Break equal scores by name. A query with no matching words returns no results. The ranker has no synonym expansion, translation or embedding service.

## Test and rebuild

```sh
python -m lens --demo
python -m unittest discover -s tests
node --test tests/rank.test.js
node tests/evaluate.js
```

The JavaScript checks use Node.js 20+ and the same ranking function as the report. The evaluator prints each expected skill’s rank. A missed result contributes zero to reciprocal rank. The demo build uses only [examples/demo.json](examples/demo.json). A test checks the published HTML against a fresh build and verifies that the example contains no local paths.

[MIT license](LICENSE)
