---
name: skms-ontology
description: Designs RDFS or OWL 2 schemas and tests inferences in SKMS stage 5.
compatibility: Requires a compatible reasoner.
metadata:
  version: "1.1"
---

# skms-ontology

Apply `skms-pipeline` build rules.

1. Trace axioms to requirements. Distinguish concepts, individuals, classes and properties. Preserve concept IDs. Reuse matching terms and define extensions. Record ontology IRI, version, rights and steward.
2. Check engine support for the selected [RDFS](https://www.w3.org/TR/rdf-schema/) or [OWL 2](https://www.w3.org/TR/owl2-profiles/) regime and validate the import closure. Test asserted facts, required and forbidden entailments with a compatible reasoner. Use SHACL for submitted counts. Functional object properties permit zero values and may imply equality.
3. Test OWL consistency separately from named-class satisfiability. A subclass of disjoint parents must be empty. Adding an instance must cause inconsistency.

[Schema](assets/schema.ttl) and [facts](assets/facts.ttl) entail that document 42 is an Asset with `d:subject` C0011. Reject Asset inference for C0011.
