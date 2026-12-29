---
name: skms-graph
description: Builds and audits RDF knowledge graphs, SHACL coverage and SPARQL queries in SKMS stage 6.
compatibility: Requires RDF dataset parsing, SHACL and SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-graph

Apply `skms-pipeline` build rules. Check input releases with their stage skills.

1. Deliver TriG or named Turtle files. List [graph](https://www.w3.org/TR/rdf11-concepts/#section-dataset) IRIs, sources, versions, allowed assertions and permissions. Separate vocabulary, schema, shapes, instances and provenance. Reject injected schema and registry assertions.
2. Map keys to stable IRIs. Queue ambiguities. Log merges, transformations, run IDs and timestamps. Verify replay preserves IDs and assertions. Test corrections, retirements and rollback.
3. Derive [SHACL](https://www.w3.org/TR/shacl/) shapes from profiles. Compare source IDs with actual focus nodes, including untyped records. Check raw and inferred views separately. Assert focus, path and message per property violation.
4. Save one [SPARQL](https://www.w3.org/TR/sparql11-query/) query per question with explicit graphs and entailment. Compare SELECT multisets, ASK booleans or CONSTRUCT graph isomorphism. Test multihop paths, unrelated graphs, empty results and renames.
5. Separate answers, evidence and context. Preserve permissions and provenance in exports and indexes.

[Sample](assets/sample.trig) and [query](assets/guides.rq) return only document 42, “Container operations guide”@en and C0011.
