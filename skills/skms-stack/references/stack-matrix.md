# Capability matrix

Combine rows according to the decision, workload and team. Evaluate each candidate on the same fixtures and release criteria.

| Need | Starting point | Alternative | Acceptance test |
|---|---|---|---|
| Term intake and metadata | Versioned CSV or YAML with JSON Schema | Existing SQL lookup tables and constraints | Stable keys, controlled field rejection, history and reproducible export |
| Collaborative editing | VocBench with review roles | Git review with a tabular editor | Two editors can propose and approve a change without ID loss |
| Hierarchy and thesaurus | SKOS Turtle with saved SPARQL checks | JSON-LD with equivalent RDF | Round-trip labels, language tags, mapping directions, shared parents and retired IDs |
| Formal schema | RDFS with RDFLib and owlrl | OWL with a profile-compatible reasoner via ROBOT | Expected entailments, prohibited entailments and profile-specific negative fixtures |
| Validation | JSON Schema with format checks or pySHACL | AJV with formats or Jena SHACL | Each malformed input fails on the intended field and focus node |
| Dataset and query | Embedded Oxigraph or RDFLib | A shared SPARQL service such as Fuseki | Named graph isolation, expected answers, access control, restore and measured latency |
| Retrieval | Index approved terms and structured filters | Query validated subgraphs at request time | Permission-filtered results, evidence links and held-out recall and precision |

## Architectural boundaries

- Treat a spreadsheet as an editing surface when it preserves immutable IDs, languages and typed edges. Require deterministic export, version review and automated checks. Switch editors when a round trip loses data or concurrent edits cannot be reconciled.
- Retain a relational store for source records where it can satisfy the constraints. Test recursive queries and updates at the required depth before moving a hierarchy.
- For a labeled property graph projection, document how IRIs, language tags, datatypes, multiple types, edge provenance and named graphs survive translation. Keep a versioned RDF release when the projection is lossy.
- Record which system is authoritative for each field. Provide an export and restore test for managed services. Measure total operational cost, including review time, hosting, licensing and support.
- Expand alternate labels to the same concept. Traverse descendants only on permitted relations. Test related suggestions independently. Index only data the consumer may read.
