# OWL 2 Modeling Guide and Rule Placement

## Choosing the Weakest Sufficient Profile

| Profile | Use when | Reasoning tradeoff |
|---|---|---|
| **W3C RDFS** | Subclass/subproperty inheritance and light typing answer all competency questions | Fastest; near-zero reasoning overhead; no disjointness or inverses |
| **W3C OWL 2 RL** | Rule-based reasoning in RDF triplestores (inverse, transitive, symmetric, functional, disjointness) | Scales cleanly in forward-chaining triplestores (GraphDB, Jena, Stardog) |
| **W3C OWL 2 QL** | Query rewriting over large relational/virtualized datasets | Polynomial query rewriting; limited expressivity |
| **W3C OWL 2 EL** | Large class hierarchies (thousands of classes, biomedical/clinical domains) | Polynomial classification (ELK reasoner); no universal restrictions or disjunction |
| **W3C OWL 2 DL** | Rich logical axioms, complex class expressions, and automated classification | Full decidable expressivity (HermiT/Pellet); higher runtime cost |

## Open-World (OWL) vs. Closed-World (SHACL)

OWL operates under the **Open-World Assumption (OWA)** and **No Unique Name Assumption**: a missing triple means "unknown", not "invalid", and `owl:maxCardinality 1` infers two values are `owl:sameAs` rather than raising a validation error.

| Goal | Put it in | Example |
|---|---|---|
| Infer new types or relationships | **OWL 2** | `ex:hasParent rdfs:subPropertyOf ex:hasAncestor` + `ex:hasAncestor a owl:TransitiveProperty` |
| Reject missing required fields or wrong datatypes | **SHACL** (`skms-graph`) | `sh:minCount 1 ; sh:datatype xsd:dateTime` |
| Enforce allowed `skos:ConceptScheme` values | **SHACL** (`skms-graph`) | `sh:class skos:Concept ; sh:node [ sh:property [ sh:path skos:inScheme ; sh:hasValue ex:Scheme ] ]` |
| Catch mutually exclusive types | **OWL + SHACL** | Declare `owl:disjointWith` in OWL and mirror a SHACL constraint for explicit error reporting |

## SKOS-to-OWL Bridging Pattern

Keep controlled domain topics as `skos:Concept` instances instead of turning every taxonomy node into an `owl:Class`:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex: <https://example.org/ontology/> .

ex:Document a owl:Class ;
    rdfs:label "Document"@en ;
    rdfs:comment "An authored information asset managed in the knowledge base."@en .

ex:hasTopic a owl:ObjectProperty ;
    rdfs:label "has topic"@en ;
    rdfs:comment "Links an information asset to a governed SKOS concept."@en ;
    rdfs:range skos:Concept .
```

Promote a term to an `owl:Class` only when instances of that term have distinct properties, lifecycle rules, or relationships that differ from sibling concepts.

## Competency-Question Gate Checklist

1. Every competency question has at least one traceable path across modeled classes and properties.
2. Every minted `owl:Class`, `owl:ObjectProperty`, and `owl:DatatypeProperty` has `rdfs:label` and `rdfs:comment`.
3. Zero global `rdfs:domain` assertions accidentally re-type unrelated entities sharing a generic property name (prefer local `owl:Restriction` or SHACL `sh:PropertyShape`).
4. Reasoner check (such as `ROBOT reason --reasoner elk` or HermiT) reports zero unsatisfiable classes and zero ontology inconsistency errors.
