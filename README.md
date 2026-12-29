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

Install all eight skills together. Start with `skms-pipeline` for a roadmap, a build or an improvement. Describe the outcome and give an example. Reuse working parts and run only the skills the task needs.

| Skill | Use it to |
| --- | --- |
| [skms-pipeline](skills/skms-pipeline/SKILL.md) | Agree on the smallest useful change and how to verify it. |
| [skms-stack](skills/skms-stack/SKILL.md) | Test tools against the workload, including standalone tool decisions. |
| [skms-vocabulary](skills/skms-vocabulary/SKILL.md) | 1. Discover terms, resolve meanings and keep stable IDs across label changes. |
| [skms-metadata](skills/skms-metadata/SKILL.md) | 2. Define record fields, map source values and test constraints. |
| [skms-taxonomy](skills/skms-taxonomy/SKILL.md) | 3. Organize concepts and test the hierarchy users navigate. |
| [skms-thesaurus](skills/skms-thesaurus/SKILL.md) | 4. Connect related concepts, align vocabularies or expand search. |
| [skms-ontology](skills/skms-ontology/SKILL.md) | 5. Reuse or extend a formal model and test its inferences. |
| [skms-graph](skills/skms-graph/SKILL.md) | 6. Validate linked records and verify exact query answers on the same release. |

A vocabulary can resolve a synonym. Metadata can support exact filtering. For a complete knowledge graph, this bundle requires reviewed terms, a formal model and linked source records that pass validation and answer the agreed questions. A flat scheme and an existing RDFS model can suffice.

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

The [SKMS example](tests/test_skms.py) maps a [source record](skills/skms-metadata/assets/document.json) to the [sample dataset](skills/skms-graph/assets/sample.trig). It checks the [registry](skills/skms-vocabulary/assets/registry.ttl), schema and SHACL coverage, then verifies the [query](skills/skms-graph/assets/guides.rq) returns the active guide under its broader topic. Adapt the checks to your own authorized records and expected answers.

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
