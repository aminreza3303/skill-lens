# Source ledger

This is a fixed, purposive sample of public skill directories. The unit is a single SKILL.md blob. The [manifest](data/manifest.json) is the sampling frame. It lists every input filename and pins the four repositories to immutable Git revisions.

- [anthropics/skills at 719bc4d770](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070) supplied 19 entries.
- [openai/skills at 49f948faa9](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431) supplied 35 entries.
- [affaan-m/ECC at b5aa19e15c](https://github.com/affaan-m/ECC/tree/b5aa19e15c8fd370319ea22f8d1104d42aa0af34) supplied 307 entries.
- [sickn33/agentic-awesome-skills at 59dcd9ffad](https://github.com/sickn33/agentic-awesome-skills/tree/59dcd9ffad12a0b5e52a708f90e5a9de94aa04a8) supplied 639 entries.

## Selection and coverage

The sample starts with top-level skills from Anthropic, curated skills from OpenAI and top-level skills from ECC. We skipped a set of specialist domains and repeated directory names. The remaining places came from Agentic Awesome Skills, formerly Antigravity Awesome Skills. We restricted that pool to product-adjacent categories with an upstream “safe” tag and sampled in a fixed shuffled order with priority for product work. The upstream tag was a sampling condition, not an assurance of safety. We omitted repeated plugin mirrors. The final set has 1,000 distinct case-insensitive directory names and 1,000 distinct SKILL.md Git blob IDs. Different texts could still describe similar behavior.

ECC and Agentic Awesome Skills are community collections. Their large share makes this a poor basis for estimating platform market share, comparing vendors or predicting a pass rate. We did not source this dataset from private installations.

Each record links to the original instructions. We examined the main Markdown file, including its front matter, and indexed code files and dependency manifests listed in the manifest. The code check covers common Python, JavaScript, TypeScript, shell, notebook and other source extensions. The scan omits most supporting documentation, binaries, assets, external services and code downloaded during installation. A row with zero indexed code files can still contain commands or require software.

## Attribution and use

The [Agentic Awesome Skills content notice](https://github.com/sickn33/agentic-awesome-skills/blob/59dcd9ffad12a0b5e52a708f90e5a9de94aa04a8/LICENSE-CONTENT) identifies original non-code content under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with third-party exceptions. We retained its directory identifiers and category labels, selected a subset and added independent stage labels, static signals and evidence locations. See the [upstream attribution ledger](https://github.com/sickn33/agentic-awesome-skills/blob/59dcd9ffad12a0b5e52a708f90e5a9de94aa04a8/docs/sources/sources.md). Review the pinned per-skill terms before using any referenced skill.

The MIT license in this repository covers our software. Our original reports, annotations and dataset contributions are available under CC BY 4.0. Upstream instructions and scripts remain with their authors and are not bundled here.
