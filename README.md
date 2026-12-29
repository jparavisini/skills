# Joe Paravisini's Skills

[![skills.sh](https://skills.sh/b/jparavisini/skills)](https://skills.sh/jparavisini/skills)

Minimal, compounding, precise agent skills that extend your own judgment, personality, and preferences into the LLMs you work with.

Every skill follows the [Agent Skills spec](https://agentskills.io/specification). CI validates each skill on every push.

## Skills

| Skill                                                          | What it does                                                                                              |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| [catch-me-up](skills/catch-me-up/SKILL.md)                     | Summarizes a stale session: blocker, goal, decisions, remaining work.                                                       |
| [dafuq](skills/dafuq/SKILL.md)                                 | Rebuilds a long, vague agent response so it leads with the decision you must make.                                          |
| [disambiguate](skills/disambiguate/SKILL.md)                   | Rewrites skills, prompts, and agent instructions for precision: canonical terms, explicit overrides, and testable rules.    |
| [generalize](skills/generalize/SKILL.md)                       | Strips personal, org-specific, and machine-specific couplings from a skill or instruction file to make it public-ready.     |
| [improve-yourself](skills/improve-yourself/SKILL.md)           | Reviews the current session for agent problems with quoted evidence, then hands them to `tune-agent-setup`.                 |
| [minimize](skills/minimize/SKILL.md)                           | Cuts a skill or prompt to the fewest words that still pass its tests, checked with subagent runs.                           |
| [strategic-programming](skills/strategic-programming/SKILL.md) | Applies John Ousterhout's _A Philosophy of Software Design_ when you plan or review software design.                        |
| [timeless-docs](skills/timeless-docs/SKILL.md)                 | Keeps comments, docs, and agent instructions to the current truth, and sweeps a repo for stale history.                     |
| [tune-agent-setup](skills/tune-agent-setup/SKILL.md)           | Turns agent problems into minimal setup fixes at the cheapest layer (design, check, verification, prose, or user step).     |
| [unix-philosophy](skills/unix-philosophy/SKILL.md)             | Applies the Unix philosophy (McIlroy, Raymond's _TAUP_, `clig.dev`) when designing or reviewing CLI tools, pipelines, and composable agent skills. |

## Bundles

### Semantic knowledge systems (`skms-*`)

Eight composable skills for choosing a vendor-agnostic W3C/RDF stack and building a Semantic Knowledge Management System across six ordered Library and Information Science stages (`vocabulary -> metadata -> taxonomy -> thesaurus -> ontology -> graph`). Start with `skms-pipeline` for an end-to-end build, `skms-stack` for tool selection alone, or invoke any stage skill directly.

| Skill                                            | Role         | What it does                                                                                                                                      |
| ------------------------------------------------ | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| [skms-pipeline](skills/skms-pipeline/SKILL.md)   | Orchestrator | Assesses SKMS maturity and orchestrates the six-stage build inside a continuous data-prep and measurement loop.                                   |
| [skms-stack](skills/skms-stack/SKILL.md)         | Tooling      | Selects a vendor-agnostic W3C/RDF stack (formats, authoring tools, storage, validation CLIs) matched to stage and team maturity.                  |
| [skms-vocabulary](skills/skms-vocabulary/SKILL.md) | Stage 1    | Builds a deduplicated, disambiguated, defined controlled vocabulary using ANSI/NISO Z39.19 guidance and W3C SKOS labels.                                   |
| [skms-metadata](skills/skms-metadata/SKILL.md)   | Stage 2      | Designs a domain metadata standard (structural, descriptive, administrative) bound to controlled vocabularies with JSON Schema or SHACL checks.   |
| [skms-taxonomy](skills/skms-taxonomy/SKILL.md)   | Stage 3      | Structures a controlled vocabulary into an acyclic W3C SKOS parent–child hierarchy aligned with ANSI/NISO Z39.19 and ISO 25964-1.                 |
| [skms-thesaurus](skills/skms-thesaurus/SKILL.md) | Stage 4      | Enriches a SKOS scheme with alternate labels, associative links and evidence for mappings across vocabularies.              |
| [skms-ontology](skills/skms-ontology/SKILL.md)   | Stage 5      | Tests an RDFS or OWL 2 schema against example facts, expected inferences and competency questions.                      |
| [skms-graph](skills/skms-graph/SKILL.md)         | Stage 6      | Synthesizes prior stages into a layered W3C RDF 1.1 knowledge graph with SHACL validation, SPARQL competency queries, and visualization views.    |

The skills use [SKOS](https://www.w3.org/TR/skos-reference/), [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/), [RDFS](https://www.w3.org/TR/rdf-schema/), [OWL 2](https://www.w3.org/TR/owl2-overview/), [SHACL](https://www.w3.org/TR/shacl/) and [SPARQL](https://www.w3.org/TR/sparql11-query/). The stage order and release gates are project conventions. Start with a decision, an expected answer and a counterexample. Stop once the required checks pass.

Install the bundle:

```bash
npx skills add jparavisini/skills \
  --skill skms-pipeline --skill skms-stack \
  --skill skms-vocabulary --skill skms-metadata \
  --skill skms-taxonomy --skill skms-thesaurus \
  --skill skms-ontology --skill skms-graph
```

## Output style

[action-first](output-styles/action-first.md) shapes every response so you can act on it: the next action first, numbered steps, no preamble or closer. `dafuq` applies the same rules to one response.

The Claude Code plugin installs it. Select it with `/output-style`. In other agents, paste it into `AGENTS.md`.

## Install

Install with the [skills CLI](https://skills.sh) for Claude Code, Codex, Cursor, and other agents:

```bash
npx skills add jparavisini/skills
```

Install one skill, for every project:

```bash
npx skills add jparavisini/skills --skill dafuq -g
```

Or install everything as a Claude Code plugin:

```
/plugin marketplace add jparavisini/skills
/plugin install skills@jparavisini
```

## Layout

Each skill is one directory under `skills/`. The directory name matches the `name` field in its SKILL.md.

```
skills/skill-name/
├── SKILL.md      # required: frontmatter + instructions
├── scripts/      # optional: executable code
├── references/   # optional: docs loaded on demand
└── assets/       # optional: templates, data files
```

Each output style is one Markdown file under `output-styles/`.

`skills.sh.json` groups the skills on the [skills.sh page](https://skills.sh/jparavisini/skills). Add each new skill to a group there.

## Validate locally

Run the SKMS examples across all six stages. The tests use the [registry](skills/skms-vocabulary/assets/registry.ttl) to check allowed values, map a [source record](skills/skms-metadata/assets/document.json) into RDF and verify the exact [query answer](skills/skms-graph/assets/guides.rq).

```bash
uv run --python 3.12 tests/test_skms.py
```

Validate every skill against the Agent Skills spec.

```bash
for skill in skills/*/; do
  uvx --from 'git+https://github.com/agentskills/agentskills.git@83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref' \
    skills-ref validate "$skill"
done
```

## Credits

`strategic-programming` condenses John Ousterhout's [_A Philosophy of Software Design_](https://web.stanford.edu/~ouster/cgi-bin/book.php). The ideas and terms are his. Read the book.

`unix-philosophy` draws on Doug McIlroy (_Bell System Technical Journal_, 1978), Peter H. Salus (_A Quarter Century of UNIX_, 1994), Eric S. Raymond ([_The Art of Unix Programming_](http://www.catb.org/~esr/writings/taoup/html/), 2003), and [Command Line Interface Guidelines](https://clig.dev/).

## License

MIT. See [LICENSE](LICENSE).
