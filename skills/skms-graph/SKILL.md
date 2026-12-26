---
name: skms-graph
description: >-
  Synthesizes all prior SKMS layers into a layered W3C RDF 1.1 knowledge
  graph (Stage 6 of an SKMS) with named-graph control planes, W3C SHACL
  validation shapes, W3C SPARQL 1.1 competency queries, stakeholder
  visualization views, and AI/RAG measurement plans. Triggers: "knowledge
  graph", "RDF graph", "SHACL validation", "SPARQL competency queries",
  "named graph layering", "GraphRAG schema", "SKMS stage 6". Don't use to
  design vocabularies (use skms-vocabulary), taxonomies (use
  skms-taxonomy), thesauri (use skms-thesaurus), or OWL ontologies (use
  skms-ontology).
compatibility: >-
  Interactive. No network required.
metadata:
  version: "1.0"
---

# skms-graph

Synthesize the controlled vocabulary, metadata standard, taxonomy, thesaurus, and ontology into a layered **W3C RDF 1.1** knowledge graph validated with **W3C SHACL** and queried with **W3C SPARQL 1.1**.

Read `references/kg-architecture.md` before defining named graphs, writing SHACL shapes, or drafting SPARQL queries.

## Inputs

- Validated Stage 1–5 artifacts (SKOS/SKOS-XL vocabulary/taxonomy/thesaurus, metadata standard, OWL/RDFS ontology, competency questions, and deferred closed-world constraints).
- Representative instance data sample (5–20 real records) to test ingestion, validation, and querying.
- If Stage 5 ontology or Stage 1–4 vocabulary artifacts are missing, report the missing layers and ask whether to run the prerequisite `skms-*` skill first or record an explicit waiver (for example, a Stage 4 thesaurus-backed lightweight KG without OWL axioms).

## Process

1. **Define URI policy and named-graph control planes.** Ask the user in one batch to confirm:
   - Base IRI namespace and opaque vs. slug URI minting strategy (immutable entity IDs; never reuse retired URIs).
   - Named-graph layer separation (default 5-graph blueprint from `references/kg-architecture.md`: `graph:vocab`, `graph:ontology`, `graph:shapes`, `graph:instances`, `graph:provenance`) so broken logic in ontology axioms is isolated from bad instance data.
   - Entity reconciliation rule for matching incoming source records to existing entity URIs.
   - Target consumers: stakeholder visualization views, SPARQL APIs, and/or LLM/RAG retrieval tools.
2. **Assemble the layered sample graph.** Map the sample instance records into RDF triples (TriG `.trig` or separated `.ttl` files per named graph) linking instance nodes to Stage 5 classes/properties and Stage 3–4 `skos:Concept` URIs, with ingestion provenance in `graph:provenance` (`PROV-O`).
3. **Write W3C SHACL validation shapes.** Convert Stage 2 metadata constraints and Stage 5 deferred closed-world rules into `sh:NodeShape` and `sh:PropertyShape` definitions in `graph:shapes` (required properties, datatypes, cardinality, allowed `skos:ConceptScheme` membership, disjoint-class checks).
4. **Write W3C SPARQL 1.1 competency queries.** Author one runnable `SELECT` or `CONSTRUCT` query per Stage 5 competency question, including at least one multi-hop or vocabulary-expanded query (`skos:broader*` / `skos:altLabel`).
5. **Define visualization and measurement views.** Specify:
   - Stakeholder visualization views (subgraph slices by domain question so non-technical stakeholders can inspect entities and semantic relations without raw RDF noise).
   - AI/RAG grounding interface (which SPARQL query templates or SHACL-validated subgraphs feed prompts or retrieval).
   - Baseline measurement checks for the continuous LIS loop (`Report + measure`: SHACL conformance rate, competency-query pass rate, retrieval/RAG KPI deltas).
6. **Run the end-to-end validation gate.** Run saved SHACL shapes on sample instances and positive/negative fixtures. Execute every competency `.rq` on the sample dataset:
   - **Layer isolation:** Every triple belongs to its designated named graph; no schema axioms mixed into instance graphs.
   - **SHACL conformance:** Valid sample instances achieve 100% conformance (`sh:conforms true`), and at least one intentionally malformed negative test record fails with an actionable `sh:resultMessage`.
   - **Competency query pass:** 100% of SPARQL competency queries parse with zero syntax errors and return expected bindings or constructed graphs against the sample graph.
   - Commit the gate and tests to the target repo’s CI or `verify`. Require artifacts and valid fixtures to pass. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate running the shapes, instance fixtures, and query tests.
- Layered RDF sample graph (`.trig` or per-layer `.ttl` files) and URI minting policy.
- W3C SHACL shapes file (`.ttl`) with positive and negative test validation results.
- W3C SPARQL 1.1 competency query suite (`.rq` files) with expected outputs.
- Stakeholder visualization view spec and ongoing measurement plan (feeding back into `skms-pipeline`'s continuous loop).

Done when the committed gate and tests pass in CI or `verify` and the measurement plan is recorded.
