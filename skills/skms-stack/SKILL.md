---
name: skms-stack
description: >-
  Selects a vendor-agnostic, W3C/RDF-aligned technology stack (formats,
  authoring tools, storage, and validation CLIs) for building a Semantic
  Knowledge Management System (SKMS), matched to the target stage (1 to 6),
  existing stack, team profile, and scale. Triggers: "SKMS stack",
  "ontology tools", "taxonomy tool", "SKOS editor", "triplestore choice",
  "RDF vs Neo4j", "SHACL validator", "semantic middleware", "move taxonomy
  out of spreadsheets". Don't use to run the staged modeling workflow (use
  skms-pipeline) or to build one stage's artifacts (use skms-vocabulary
  through skms-graph).
compatibility: >-
  Interactive. No network required.
metadata:
  version: "1.0"
---

# skms-stack

Recommend a vendor-agnostic W3C/RDF technology stack matched to the user's target SKMS stage, team profile, and existing systems.

Read `references/stack-matrix.md` before recommending tools.

## Inputs

- Target stage (1–6) and primary use case.
- Existing infrastructure (such as Git repos, SQL databases, CMS/DAM, search engine, or existing graph database).
- Authoring persona (engineers only, domain subject-matter experts, or both) and scale (approximate term/entity count, multilingual needs, budget tier).

If any input is missing, ask for all missing inputs in one batch.

## Process

1. **Classify the maturity tier** using `references/stack-matrix.md`:
   - **Tier 0 (Bootstrap — Stages 1–2 only):** Git-versioned CSV/YAML/Markdown and JSON Schema or SQL lookup tables.
   - **Tier 1 (Git-native W3C/RDF — Stages 1–6, engineer-led):** W3C Turtle (`.ttl`) or JSON-LD in Git with CLI validators (`rdflib`, `pySHACL`, Apache Jena CLI, `qSKOS`, `ROBOT`) and embedded `Oxigraph`.
   - **Tier 2 (Open-source collaborative workbench — Stages 3–6, SME + engineer):** VocBench 3, Protégé, Skosmos, and an open-source SPARQL triplestore (Apache Jena Fuseki, Oxigraph Server, Virtuoso Open Source, or QLever).
   - **Tier 3 (Enterprise semantic middleware — Stages 3–6, multi-domain governance):** Commercial semantic middleware suites (such as Graphwise, TopQuadrant TopBraid EDG, Stardog, Progress Semaphore, or AllegroGraph).
2. **Apply hard architectural guards:**
   - **Spreadsheet ceiling:** Permit spreadsheets only for Stage 1–2 term harvesting and stakeholder review. Reject spreadsheets for Stage 3+ maintenance; name the missing capabilities (persistent URIs, cycle/clash validation, machine-readable SKOS/RDF encoding) and specify the migration format (Turtle or JSON-LD).
   - **W3C/RDF alignment:** Default Stages 3–6 to W3C standards (SKOS, SKOS-XL, RDF 1.1, RDFS/OWL 2, SHACL, SPARQL 1.1). When the user already operates a Labeled Property Graph (such as Neo4j, Memgraph, or Kuzu) or relational store, state the exact boundary: keep SQL/JSON Schema when stopping at Stage 1–2; keep an LPG for traversal-heavy analytics without formal OWL reasoning or bridge RDF/SKOS via an import/export layer (such as Neo4j `n10s`).
   - **No premature complexity:** Recommend only the components needed for the target stage. Do not require an OWL 2 DL reasoner or triplestore for a Stage 1–2 vocabulary/metadata build.
3. **Map AI/RAG integration.** State how the chosen stack exposes artifacts to downstream search or LLM/RAG consumers at the target stage (canonical definitions, metadata filters, SKOS synonym/hierarchy expansion, or SHACL-validated SPARQL grounding).
4. **Define graduation triggers.** Specify the measurable threshold that moves the team to the next tier (such as exceeding 500 terms, adding non-technical editors, requiring multilingual labels, or introducing cross-vocabulary mappings).

## Output

- Selected tier and component table: **Format**, **Authoring**, **Validation**, **Storage/Query**, and **AI/Search Integration**, with one open-source default and one alternative per slot where applicable.
- Architectural boundary note (spreadsheet ceiling, RDF vs. SQL/LPG fit).
- Concrete graduation triggers to the next tier.
- Optional handoff: point to `skms-pipeline` (or the target `skms-*` stage skill) if installed.

Done when the recommendation covers every slot for the target stage with graduation triggers and zero unresolved stack conflicts.
