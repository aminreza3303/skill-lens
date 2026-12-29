# Skill Lens

**1,000 agent skills across the product lifecycle.** Pick a stage, compare Claude Code, OpenAI Codex and Antigravity, and follow each portability flag back to a file and line.

[Explore the catalog](https://aminreza3303.github.io/skill-lens/) · [CSV](https://aminreza3303.github.io/skill-lens/skills.csv) · [JSON](https://aminreza3303.github.io/skill-lens/skills.json) · [گزارش فارسی](REPORT.fa.md)

[![Portability signals for the three coding environments](comparison.png)](https://aminreza3303.github.io/skill-lens/)

## What changes when you switch hosts?

**216** skills triggered no rule. **643** raised setup signals in all three environments. **141** triggered a review in at least one environment. These are static findings from 1,000 instruction files, 329 code files in 81 skill directories and six dependency manifests. No third-party skill was installed or run.

| Environment | Candidate | Check setup | Review first |
| --- | ---: | ---: | ---: |
| Claude Code | 216 | 748 | 36 |
| OpenAI Codex | 216 | 660 | 124 |
| Antigravity | 216 | 647 | 137 |

A shared instruction format can hide dependencies on one host. Open [Playwright](https://aminreza3303.github.io/skill-lens/?skill=playwright). The OpenAI skill uses a Codex-specific path. Check the runtime on Codex and map that path on other hosts.

There are false positives too. [Figma implementation](https://aminreza3303.github.io/skill-lens/?skill=figma-implement-design) mentions a Claude-specific filename in a conditional instruction. The rule flags the mention even though some tasks never use that branch. Check the cited line before discarding a skill.

The counts reflect the mix of sources and the markers we looked for. They cannot establish which product works best. Codex here means the coding agent. A normal ChatGPT conversation or an arbitrary GPT model has not been evaluated.

## Where the skills fit

| Discovery | Planning | Design | Build | Quality | Launch | Operations | Growth | Cross-functional |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 63 | 55 | 94 | 302 | 181 | 28 | 56 | 73 | 148 |

Build and Quality account for 483 entries in this sample. Of the 148 entries without a clear primary stage, 120 lacked a strong cue and 28 tied. The dataset includes 156 recorded stage adjustments with reasons. Those adjustments affect the lifecycle filters only.

## One product, eight handoffs

Imagine a team building a shared inbox for support requests. The following is a suggested workflow using entries from the catalog. Each step has a deliverable the next person can check.

| Stage | Skill | Deliverable |
| --- | --- | --- |
| Discovery | [market-research](https://aminreza3303.github.io/skill-lens/?skill=market-research) | Compare how three competing inboxes handle duplicate replies. Link each claim to evidence. |
| Planning | [to-prd](https://aminreza3303.github.io/skill-lens/?skill=to-prd) | Define when a reply belongs to one owner and what happens on timeout. |
| Design | [frontend-design](https://aminreza3303.github.io/skill-lens/?skill=frontend-design) | Show the assignment state and the conflict message to both operators. |
| Build | [backend-patterns](https://aminreza3303.github.io/skill-lens/?skill=backend-patterns) | Specify a claim operation that rejects a second owner. |
| Quality | [webapp-testing](https://aminreza3303.github.io/skill-lens/?skill=webapp-testing) | Race two sessions and capture which reply reached the customer. |
| Launch | [vercel-deploy](https://aminreza3303.github.io/skill-lens/?skill=vercel-deploy) | Prepare a preview for the support team and record a rollback point. |
| Operations | [incident-management](https://aminreza3303.github.io/skill-lens/?skill=incident-management) | Assign an incident owner if duplicate replies rise after rollout. |
| Growth | [growth-loops](https://aminreza3303.github.io/skill-lens/?skill=growth-loops) | Test whether inviting a teammate leads to repeat shared-inbox use. |

## Method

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

Open [localhost:8080](http://127.0.0.1:8080/). The checked-in files also work without fetching the inputs. Serve the docs directory directly to use the catalog.

For a separate private inventory with BM25 ranking, see [local search](SEARCH.md) or [try fictional data](https://aminreza3303.github.io/skill-lens/demo/).

[MIT software license](LICENSE) · [Sources, attribution and data terms](SOURCES.md)
