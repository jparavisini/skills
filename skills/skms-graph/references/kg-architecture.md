# Layered RDF Knowledge Graph Blueprint

## Named-Graph Control Planes (W3C RDF 1.1 / TriG)

Isolate each pipeline layer into its own named graph so broken inference rules, schema drift, and dirty instance loads are diagnosed independently:

| Named graph URI | Layer contents | Source stage | Change cadence |
|---|---|---|---|
| `<https://example.org/graph/vocab>` | Controlled vocabulary, SKOS taxonomy, SKOS/SKOS-XL thesaurus | Stages 1, 3, 4 | Controlled governance releases |
| `<https://example.org/graph/ontology>` | RDFS/OWL 2 classes, properties, logical axioms | Stage 5 | Versioned schema releases |
| `<https://example.org/graph/shapes>` | W3C SHACL closed-world validation shapes | Stages 2, 6 | Versioned with metadata/ontology |
| `<https://example.org/graph/instances>` | Reconciled domain entities and asset assertions | Stage 6 ingestion | Continuous / batch loads |
| `<https://example.org/graph/provenance>` | `PROV-O` batch timestamps, source URIs, ingestion runs | Stages 2, 6 | Append-only per load |

## URI Minting Rules

- Use stable HTTPS IRIs under a domain the organization controls (for example, `https://data.example.org/id/<entity-type>/<opaque-id>`).
- Prefer opaque identifiers for mutable labels (renaming a concept updates `skos:prefLabel`, never the URI).
- Separate concept/entity IRIs (`/id/...`) from schema/ontology IRIs (`/schema/...` or `/ontology/...`) and named-graph IRIs (`/graph/...`).
- Deprecate retired URIs with `owl:deprecated true` and `dcterms:isReplacedBy`; never delete or reassign a published URI.

## Starter TriG + SHACL + SPARQL Validation Set

### Layered Sample Graph (`sample.trig`)

```turtle
@prefix ex: <https://example.org/ontology/> .
@prefix tax: <https://example.org/taxonomy/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<https://example.org/graph/instances> {
    <https://example.org/id/doc/D001> a ex:Document ;
        dcterms:title "Kubernetes Autoscaling Runbook"@en ;
        ex:hasTopic tax:C0011 ;
        dcterms:modified "2026-04-01T12:00:00Z"^^xsd:dateTime .
}

<https://example.org/graph/provenance> {
    <https://example.org/graph/instances> prov:generatedAtTime "2026-04-01T12:05:00Z"^^xsd:dateTime ;
        prov:wasDerivedFrom <https://example.org/source/runbook-repo> .
}
```

### SHACL Shape (`shapes.ttl`)

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <https://example.org/ontology/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:DocumentShape a sh:NodeShape ;
    sh:targetClass ex:Document ;
    sh:property [
        sh:path dcterms:title ;
        sh:minCount 1 ;
        sh:message "Every Document requires at least one dcterms:title." ;
    ] ;
    sh:property [
        sh:path ex:hasTopic ;
        sh:minCount 1 ;
        sh:class skos:Concept ;
        sh:message "Every Document requires at least one governed skos:Concept topic." ;
    ] ;
    sh:property [
        sh:path dcterms:modified ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:datatype xsd:dateTime ;
        sh:message "Every Document requires exactly one ISO 8601 dcterms:modified timestamp." ;
    ] .
```

### Taxonomy-Expanded SPARQL Competency Query (`competency.rq`)

```sparql
PREFIX ex: <https://example.org/ontology/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX dcterms: <http://purl.org/dc/terms/>

SELECT DISTINCT ?doc ?title ?matchedLabel WHERE {
  ?doc a ex:Document ;
       dcterms:title ?title ;
       ex:hasTopic ?topic .
  ?topic skos:broader* ?root .
  ?root skos:prefLabel "Cloud Infrastructure"@en .
  ?topic skos:prefLabel ?matchedLabel .
}
```

## CLI Validation Commands (Tier 1+)

- **Syntax check (Apache Jena):** `riot --validate sample.trig shapes.ttl`
- **SHACL check (`pySHACL`):** `pyshacl -s shapes.ttl -e ontology.ttl -i rdfs sample.trig`
- **SPARQL check (Apache Jena):** `arq --data=sample.trig --data=taxonomy.ttl --query=competency.rq`
