---
name: skms-graph
description: >-
  Builds an RDF 1.1 knowledge graph (Stage 6 of an SKMS) from approved
  vocabulary releases and source records with named graphs, W3C SHACL
  validation shapes, W3C SPARQL 1.1 competency queries, stakeholder
  visualization views, and AI/RAG measurement plans. Triggers: "knowledge
  graph", "RDF graph", "SHACL validation", "SPARQL competency queries",
  "named graph layering", "GraphRAG schema", "SKMS stage 6". Don't use to
  design vocabularies (use skms-vocabulary), taxonomies (use
  skms-taxonomy), thesauri (use skms-thesaurus), or OWL ontologies (use
  skms-ontology).
compatibility: >-
  Builds require Git, an RDF dataset parser, a SHACL processor and a SPARQL 1.1 engine. Use pinned local inputs offline.
metadata:
  version: "1.1"
---

# skms-graph

Build a reproducible RDF dataset and prove that consumers get the expected answers. Read [the graph blueprint](references/kg-architecture.md) before ingestion.

## Inputs

Collect the applicable vocabulary, profile, schema, constraints, competency questions and representative source records. Include boundary cases, ambiguous matches and a record that should be rejected. Inspect project decisions and evidence. Request missing inputs in one batch. Use an approved substitute for any required dependency. For a waived optional stage record the owner, compensating test and expiry.

## Process

1. **Define the dataset.** Confirm persistent namespaces, graph names, permitted predicates, trusted release sources and consumers. Identify the active graphs and entailments for validation and for each query. Describe who may read, write and publish each layer.
2. **Ingest deterministically.** Resolve source keys to stable entity IRIs. Queue ambiguous matches for review. Record source version, transformation, run, timestamps and merge history. Keep plan definitions separate from executions. Replay one batch and verify unchanged entity IDs and assertions. Test a correction, retirement and rollback.
3. **Validate submitted data.** Reject schema or registry assertions in untrusted records. Derive shapes from class-specific metadata and business rules. Compare expected focus IDs from source records to the actual shape targets. Check required fields, datatypes, cardinality, disjoint classes and active scheme membership. Test raw and inferred views separately. Require an actionable focus node, path and message for each property violation.
4. **Test questions.** Write a saved SPARQL query per question using explicit graph scope. Include a multihop or vocabulary-expanded query. Compare SELECT bindings with expected values and multiplicities, ASK booleans or CONSTRUCT graph isomorphism. Assert ordering only when specified. Include expected empty results and prohibited bindings. Rerun after a label change.
5. **Publish views.** Show the answer, supporting facts and additional context separately. Preserve provenance and permissions in indexes, exports and downstream retrieval. Define review cadence, measurement baselines and rollback criteria.
6. **Commit the gate.** Run layer checks, SHACL fixtures and query tests in the target repo's CI or `verify`. Require all applicable gates to pass before publishing. Report failed or unexecuted checks with the affected release.

## Output

- TriG dataset or named Turtle files with a graph manifest, identity rules, provenance and replay results.
- Shapes, query suite, expected outputs, positive and negative fixtures, committed gate and results.
- Consumer views and measurement plan. Return failures and measured outcomes to `skms-pipeline` if installed.

Complete when the committed gates pass on the staged release and the operating plan is recorded.
