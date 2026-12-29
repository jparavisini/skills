---
name: skms-graph
description: Builds and audits RDF knowledge graphs, SHACL coverage and SPARQL answers.
compatibility: Requires RDF parsing, SHACL and SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-graph

Apply `skms-pipeline` build rules. Verify the vocabulary, profile and model. A flat scheme and reused RDFS model can suffice.

1. Validate and query the same authorized [dataset](https://www.w3.org/TR/rdf11-concepts/#section-dataset). Define each view, allowed assertions and access. Map files to graph IRIs when using named graphs. Reject unexpected graphs and injected schema or vocabulary.
2. Account for source keys before mapping to stable IRIs. Check duplicates, exclusions, ambiguities and merges. Link facts to sources and runs. Preserve permissions and provenance downstream.
3. Derive [SHACL](https://www.w3.org/TR/shacl/) shapes from profiles. Compare expected resource IDs with targets per shape. Detect records skipped for missing types. Check submitted data separately from any inferred results. Assert focus node, applicable path, constraint component and severity.
4. Run [SPARQL](https://www.w3.org/TR/sparql11-query/) per question with explicit graphs and inference settings. Check SELECT multiplicity and any required order, ASK booleans or CONSTRUCT graph isomorphism. Test exclusions, valid empty answers and applicable multihop paths.
5. Verify replay preserves IDs and assertions. Test corrections, retirements and rollback. Require passing checks on real, authorized records for completion.

The [sample](assets/sample.trig) projects active subject types, memberships and broader links. Validate with registry, schema and shapes. The [query](assets/guides.rq) includes root and descendant assignments. Expect only document 42, “Container operations guide”@en and C0011.
