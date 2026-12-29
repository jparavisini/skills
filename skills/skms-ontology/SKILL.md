---
name: skms-ontology
description: Reuses or designs formal SKMS models and tests RDFS or OWL 2 inferences.
compatibility: Inference tests require a compatible reasoner.
metadata:
  version: "1.1"
---

# skms-ontology

Apply `skms-pipeline` build rules.

1. Confirm [competency questions](https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html#Step1) before modeling. Metadata or SKOS can suffice for standalone tasks. Distinguish subject concepts, individuals, classes and properties.
2. Reuse the smallest sufficient [RDFS](https://www.w3.org/TR/rdf-schema/) model. Check meaning, direction and rights. Domain and range imply subject and object types respectively. Justify extensions or [OWL 2](https://www.w3.org/TR/owl2-profiles/) by specific questions or exchange requirements.
3. Verify engine support and any import closure. Test that each claimed inference appears only after reasoning over combined example inputs. Reject unintended entailments. Missing facts generally remain unknown. Validate submitted counts with SHACL.
4. For OWL, test consistency separately from named-class satisfiability. A subclass of disjoint parents must be empty. Adding an instance causes inconsistency. Functional object properties permit zero values and may imply equality.

[Schema](assets/schema.ttl) and [facts](assets/facts.ttl) entail document 42 is an Asset with subject C0011. Only C0011 becomes a SKOS concept.
