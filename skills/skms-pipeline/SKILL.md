---
name: skms-pipeline
description: >-
  Assesses an organization's Semantic Knowledge Management System (SKMS)
  maturity and orchestrates building one across six Library and Information
  Science stages (controlled vocabulary, metadata standard, taxonomy,
  thesaurus, ontology, RDF knowledge graph) inside a continuous data-prep
  and measurement loop. Triggers: "build an SKMS", "semantic knowledge
  management", "knowledge graph roadmap", "where do we start with
  ontologies", "SKMS maturity", "semantic architecture plan", "staged
  knowledge graph". Don't use to pick tools alone (use skms-stack) or to execute
  one specific stage directly (use skms-vocabulary, skms-metadata,
  skms-taxonomy, skms-thesaurus, skms-ontology, or skms-graph).
compatibility: >-
  Interactive. No network required. Hands off to sibling skms-* skills when
  installed.
metadata:
  version: "1.0"
---

# skms-pipeline

Orchestrate a Semantic Knowledge Management System (SKMS) from raw domain data to a validated RDF knowledge graph through six ordered stages:

1. **Controlled Vocabulary** (`skms-vocabulary`) — deduplicated, disambiguated, defined preferred terms.
2. **Metadata Standard** (`skms-metadata`) — structural, descriptive, and administrative schema elements bound to controlled vocabulary values.
3. **Taxonomy** (`skms-taxonomy`) — parent–child hierarchy encoded in W3C SKOS.
4. **Thesaurus** (`skms-thesaurus`) — equivalence, associative, and cross-vocabulary relations in W3C SKOS or SKOS-XL.
5. **Ontology** (`skms-ontology`) — formal classes, properties, and logical axioms in W3C RDFS or OWL 2.
6. **Knowledge Graph** (`skms-graph`) — layered W3C RDF graph with SHACL validation, SPARQL queries, and visualization views.

Read `references/maturity-rubric.md` before scoring maturity or scoping KPIs.

## Inputs

- The domain, primary use case (such as retrieval, RAG grounding, entity management, or content classification), and any existing vocabularies, schemas, spreadsheets, or graphs.
- With no context given, ask for the domain, primary use case, and existing artifacts in one batch.

## Process

1. **Assess current maturity.** Inspect provided artifacts against `references/maturity-rubric.md`. Score each stage from 1 to 6 as `absent`, `informal` (unvalidated spreadsheet or ad-hoc tags), or `standards-backed` (machine-readable and validated).
2. **Set target stage and stop condition.** Ask the user in one batch to confirm:
   - Target stage (stop at Stage 2, 3, or 4 when full OWL reasoning or an RDF graph is out of scope).
   - Measurable secondary KPIs tied to the use case (such as retrieval precision/recall, RAG citation accuracy, entity-resolution rate, or tagging consistency).
   - Ownership and review cadence for the continuous Library and Information Science loop: `Prepare + Clean -> Reconcile, model, coverage -> Ingest -> Analyze, correct, enrich -> Reuse content -> Report + measure`.
3. **Enforce prerequisite gates.** Before starting stage `N`, check that stage `N - 1` has a validated artifact. If a prerequisite stage is `absent` or `informal`, list the exact failure modes from `references/maturity-rubric.md` that skipping introduces and ask the user whether to backfill the prerequisite first or record an explicit waiver. Never skip a prerequisite in silence.
4. **Select tooling.** If the user has not chosen formats, authoring tools, storage, or validation CLIs, hand off to `skms-stack` (if installed) for the confirmed target stage; otherwise state the missing tooling decisions before building.
5. **Sequence the stages.** Run one stage at a time from the entry stage through the target stage:
   - Invoke the stage's sibling skill if installed (`skms-vocabulary` -> `skms-metadata` -> `skms-taxonomy` -> `skms-thesaurus` -> `skms-ontology` -> `skms-graph`).
   - If the sibling skill is not installed, report the stage's required inputs, governing standards, and exit gate from `references/maturity-rubric.md` and ask whether to continue manually.
   - Commit stage `N`’s executable gate and red/green tests alongside earlier gates in the target repo’s CI or `verify`. Require all gates to pass before starting stage `N + 1` or finishing the target stage.
   - Keep CI independent of the authoring engine. Prefer standards-based validators (RDFLib or Jena `riot`, saved SPARQL `.rq` checks, JSON Schema validators, pySHACL).
6. **Close the loop.** After reaching the target stage, attach the operational maintenance plan mapping owners and cadence to each step of the 6-step data-prep and measurement loop.

## Output

- Maturity scorecard (Stages 1–6 status with artifact evidence).
- Confirmed target stage, KPIs, and prerequisite gaps or waivers.
- Tooling summary (from `skms-stack`) and ordered stage artifacts as each stage completes.
- Each completed stage’s committed CI or `verify` gate, red/green tests, and results.
- Operational maintenance loop plan (owners, cadence, measurement checkpoints).

Done when the target stage passes its validation gate and the maintenance loop plan is recorded, or when the user stops after the assessment and roadmap.
