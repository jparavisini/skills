# Schema and reasoning decisions

## Choose by required entailments

| Regime | Selection test |
|---|---|
| [RDFS](https://www.w3.org/TR/rdf-schema/) | Subclass, subproperty, domain and range inference suffice. |
| [OWL 2 EL](https://www.w3.org/TR/owl2-profiles/#OWL_2_EL) | Classify a large hierarchy using EL-compatible expressions. Check that the reasoner supports all used constructs. |
| [OWL 2 QL](https://www.w3.org/TR/owl2-profiles/#OWL_2_QL) | Answer conjunctive queries by rewriting over relational data. Measure actual query cost. |
| [OWL 2 RL](https://www.w3.org/TR/owl2-profiles/#OWL_2_RL) | Materialize rule consequences in a store that implements the needed rules. |
| [OWL 2 DL](https://www.w3.org/TR/owl2-syntax/) | Use a DL reasoner for class expressions outside the selected lightweight profiles. Check global restrictions. |

The profiles support different constructs. Verify the emitted ontology and imports against the chosen profile. For OWL include `owl:Ontology` and `owl:versionIRI`. An IRI reference reuses a term. An `owl:imports` declaration brings in another ontology's axioms.

## Model and test

- Keep a category as a `skos:Concept` when records select it as a value. Model a class when its instances need shared semantics. Record the originating concept separately. Reserve `skos:exactMatch` for equivalent retrieval concepts across schemes.
- Multiple domains on a property infer all named types. An unintended inferred type can be a business error even if the ontology is consistent. Use a local SHACL constraint when the rule applies to one record class.
- Under [OWL semantics](https://www.w3.org/TR/owl2-direct-semantics/), a functional property permits zero values. Two named object fillers can denote the same individual. Explicitly different fillers can make the ontology inconsistent. Two distinct data values cannot be reconciled by merging individuals. Use `sh:minCount 1` and `sh:maxCount 1` when a submitted record needs exactly one RDF value.
- For an OWL test, make class C a subclass of disjoint A and B. With no C instances this can be a consistent ontology with an unsatisfiable C. Assert a C instance and require an inconsistency. Test both outcomes with a compatible reasoner.
- Keep a reusable plan distinct from an execution. For historical questions record the effective plan version and actual agents, inputs, outputs and timestamps of each activity. Follow [PROV-O](https://www.w3.org/TR/prov-o/) for qualified associations.

## RDFS example

[Schema](../assets/schema.ttl) and [test facts](../assets/facts.ttl) support the question “Which assets have an assigned subject?”

| Evidence | Expected | Forbidden |
|---|---|---|
| Asserted data | Document 42 has topic C0011 | Document 42 is asserted as an Asset |
| RDFS closure | Document 42 is an Asset with `d:subject` C0011 | C0011 becomes an Asset |
| Validation | Only the approved subject is accepted | A fabricated topic passes solely because the range infers `skos:Concept` |

Record the exact input graph for each test. Use an independently trusted registry for allowed assignments. Include a negative case that changes only the topic IRI.
