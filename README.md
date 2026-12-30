# Skill Lens

A reference for moving agent skills between Claude Code, Codex and Antigravity. I wanted to know which parts of a skill I’d need to change before using it with another tool.

[Catalog](https://aminreza3303.github.io/skill-lens/) · [CSV](https://aminreza3303.github.io/skill-lens/skills.csv) · [JSON](https://aminreza3303.github.io/skill-lens/skills.json) · [گزارش فارسی](REPORT.fa.md)

## What changes when you switch hosts?

I checked 1,000 public skills by reading their instructions and scanning the accompanying code. I didn’t run the skills. For 216, the scan found no dependency markers. Another 643 had setup notes for all three tools. The remaining 141 need a closer look in at least one environment.

| Environment | Candidate | Check setup | Review first |
| --- | ---: | ---: | ---: |
| Claude Code | 216 | 748 | 36 |
| OpenAI Codex | 216 | 660 | 124 |
| Antigravity | 216 | 647 | 137 |

### Which files change status?

[Compare any two environments](https://aminreza3303.github.io/skill-lens/compare.html). Choose a product stage, select a cell to inspect the skills behind it, or swap direction to follow the same set of files back.

Moving from Claude Code to Codex adds 88 entries to the review total. **122 files actually change status.** The net change hides two groups.

| Status change | Skills | Example to check |
| --- | ---: | --- |
| [Setup → Review](https://aminreza3303.github.io/skill-lens/compare.html?from=claude&to=codex&cell=setup-review) | 105 | [Figma implementation](https://aminreza3303.github.io/skill-lens/?skill=figma-implement-design) mentions Claude on line 18. |
| [Review → Setup](https://aminreza3303.github.io/skill-lens/compare.html?from=claude&to=codex&cell=review-setup) | 17 | [Jupyter Notebook](https://aminreza3303.github.io/skill-lens/?skill=jupyter-notebook) references Codex on line 30. |

Use **All changes CSV** to get both groups in one file. Use **Selection CSV** for the full selected cell, including skills beyond the first 20. Both exports respect the product stage. For example, [Build skills moving from Codex to Antigravity](https://aminreza3303.github.io/skill-lens/compare.html?from=codex&to=antigravity&cell=setup-review&stage=Build) gives six new reviews and three changes in the opposite direction.

Each row includes both statuses, the source commit link and the matching evidence. A reviewer can record an owner, a decision and notes in the downloaded sheet. The browser builds the file locally.

The other 878 keep their status. The comparison uses the [same inventory](docs/skills.json) on both sides. A lower review level still leaves any runtime and credential checks in place.

A shared instruction format can hide dependencies on one host. Open [Playwright](https://aminreza3303.github.io/skill-lens/?skill=playwright). The OpenAI skill uses a Codex-specific path. Check the runtime on Codex and map that path on other hosts.

There are false positives too. [Figma implementation](https://aminreza3303.github.io/skill-lens/?skill=figma-implement-design) mentions a Claude-specific filename in a conditional instruction. The rule flags the mention even though some tasks never use that branch. Check the cited line before discarding a skill.

The counts reflect the mix of sources and the markers we looked for. They cannot establish which product works best. Codex here means the coding agent. A normal ChatGPT conversation or an arbitrary GPT model has not been evaluated.

## Where the skills fit

| Discovery | Planning | Design | Build | Quality | Launch | Operations | Growth | Cross-functional |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 63 | 55 | 94 | 302 | 181 | 28 | 56 | 73 | 148 |

Build and Quality account for 483 entries in this sample. Of the 148 entries without a clear primary stage, 120 lacked a strong cue and 28 tied. The dataset includes 156 recorded stage adjustments with reasons. Those adjustments affect the lifecycle filters only.

<details>
<summary>Example · Retrying a request after a lost response</summary>

A customer sends a request. The service finishes the work, but the reply never arrives. The customer clicks retry. This is how I’d use the catalog to plan the feature, starting with what the customer can see. The workflow is hypothetical.

| Stage | Skill | What to check |
| --- | --- | --- |
| Discovery | [market-research](https://aminreza3303.github.io/skill-lens/?skill=market-research) | How do similar services distinguish a timeout from a failed request? |
| Planning | [to-prd](https://aminreza3303.github.io/skill-lens/?skill=to-prd) | Define when a retry counts as the same request and how long the result stays available. |
| Design | [frontend-design](https://aminreza3303.github.io/skill-lens/?skill=frontend-design) | Show what the customer sees while the outcome is still unknown. |
| Build | [backend-patterns](https://aminreza3303.github.io/skill-lens/?skill=backend-patterns) | Reuse the request ID to retrieve completed work and prevent a second charge. |
| Quality | [webapp-testing](https://aminreza3303.github.io/skill-lens/?skill=webapp-testing) | Drop the reply after completion. Retry twice and verify one result and one billing entry. |
| Launch | [vercel-deploy](https://aminreza3303.github.io/skill-lens/?skill=vercel-deploy) | Test the retry screen in a preview using simulated billing. |
| Operations | [incident-management](https://aminreza3303.github.io/skill-lens/?skill=incident-management) | Decide who investigates when two charges share a request ID. |
| Growth | [growth-loops](https://aminreza3303.github.io/skill-lens/?skill=growth-loops) | Check whether customers who recover their work come back to start another task. |

</details>

## Method

The scan covers 1,000 instruction files, 329 code files in 81 skill directories and six dependency manifests.

1. **Freeze the inputs.** [Four repositories](SOURCES.md) contributed 19 Anthropic entries, 35 OpenAI entries, 307 ECC entries and 639 Agentic Awesome Skills entries. [The manifest](data/manifest.json) records exact commits and paths. No private inventory enters the public dataset.
2. **Assign a stage.** [The classifier](lens/stages.py) matches English terms in the directory name and description. A phrase earns three points and a word earns one. Name matches count twice. Ties go to Cross-functional. With no matches we use a mapped source category if available. [Reviewed exceptions](data/stage-review.json) record a replacement and reason. A primary stage helps filtering. Many skills span multiple stages.
3. **Look for prerequisites.** [The static rules](lens/compat.py) check front matter, declarations, host-specific paths and tool names, script extensions, credential references, runtimes and dependency manifests. Each flag retains its first occurrence. Credential mentions can be examples or warnings. The scanner never checks a credential.
4. **Triage per environment.** A host-specific marker triggers setup for that host and review for the others. A metadata issue triggers review everywhere. Other signals trigger setup. Review takes precedence. Candidate means no configured marker matched. Absence of a flag is no guarantee of safety, portability or quality.

See [the summary](docs/summary.json) for source and stage counts. The sample is intentionally skewed toward community collections. Some dependencies are described only in external documentation. Instructions and code may change after the pinned revisions.

## Reproduce the report

Python 3.10+ and Git are required. The fetch step uses a fresh directory, downloads pinned files from GitHub and never runs upstream code.

```sh
git clone https://github.com/aminreza3303/skill-lens.git
cd skill-lens
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m lens.fetch ../skill-inputs
python -m lens.audit ../skill-inputs
python -m unittest discover -s tests
git diff --exit-code -- docs/skills.csv docs/skills.json docs/summary.json
python -m http.server 8080 --bind 127.0.0.1 --directory docs
```

Run the browser logic tests with `node --test tests/rank.test.js tests/*.test.mjs` on Node.js 20+.

The [automated checks](https://github.com/aminreza3303/skill-lens/actions/workflows/ci.yml) compare all 16 CSV columns with the JSON export for every skill. They check each citation against that skill’s pinned file list and validate line number formatting. They don’t fetch the upstream text or verify what a cited line says.

Open [localhost:8080](http://127.0.0.1:8080/). The checked-in files also work without fetching the inputs. Serve the docs directory directly to use the catalog.

For a separate private inventory with BM25 ranking, see [local search](SEARCH.md) or [try fictional data](https://aminreza3303.github.io/skill-lens/demo/).

[MIT software license](LICENSE) · [Sources, attribution and data terms](SOURCES.md)
