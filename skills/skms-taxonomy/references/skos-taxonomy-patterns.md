# SKOS Taxonomy Patterns and Structural Validation

## Starter SKOS Taxonomy (Turtle)

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix tax: <https://example.org/taxonomy/> .

tax:DomainScheme a skos:ConceptScheme ;
    dcterms:title "Domain Content Taxonomy"@en ;
    skos:hasTopConcept tax:C0010 .

tax:C0010 a skos:Concept ;
    skos:inScheme tax:DomainScheme ;
    skos:topConceptOf tax:DomainScheme ;
    skos:prefLabel "Cloud Infrastructure"@en ;
    skos:definition "Compute, network, and storage resources provisioned on demand."@en .

tax:C0011 a skos:Concept ;
    skos:inScheme tax:DomainScheme ;
    skos:broader tax:C0010 ;
    skos:prefLabel "Container Orchestration"@en ;
    skos:altLabel "Container Scheduling"@en ;
    skos:definition "Automated deployment, scaling, and lifecycle management of containers."@en .
```

## ISO 25964-1 Hierarchical Relation Tests

Use `skos:broader` only when one of these three tests holds:

1. **Generic (`is-a`):** Every instance of the narrower concept is an instance of the broader concept (`Container Orchestration` is a kind of `Cloud Infrastructure`).
2. **Whole–part (partitive):** The narrower concept is an intrinsic part of the broader concept across domains (geographical regions, body systems, organizational divisions).
3. **Instance:** The narrower concept is a named proper instance of a broader class (when not modeled separately in an OWL ontology).

If the link fails all three tests (for example, `Observability` and `Incident Response`), do not force it into `skos:broader`; record it for Stage 4 (`skos:related` in `skms-thesaurus`).

## Structural Validation Queries (SPARQL)

### 1. Detect recursive loops (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?concept WHERE {
  ?concept skos:broader+ ?concept .
}
```

### 2. Detect orphan concepts unreachable from any top concept (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?concept WHERE {
  ?concept a skos:Concept ; skos:inScheme ?scheme .
  FILTER NOT EXISTS { ?concept skos:topConceptOf ?scheme . }
  FILTER NOT EXISTS { ?concept skos:broader+/skos:topConceptOf ?scheme . }
}
```

### 3. Detect duplicate `prefLabel`s per language (SKOS S14 — must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?label (COUNT(?c) AS ?n) WHERE {
  ?c a skos:Concept ; skos:prefLabel ?label .
} GROUP BY ?label HAVING (COUNT(?c) > 1)
```

### 4. Detect multiple parents when strict monohierarchy is chosen (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?concept (COUNT(?parent) AS ?parents) WHERE {
  ?concept skos:broader ?parent .
} GROUP BY ?concept HAVING (COUNT(?parent) > 1)
```

## Deprecation Pattern (Never Silently Delete URIs)

```turtle
tax:C0099 a skos:Concept ;
    owl:deprecated true ;
    dcterms:isReplacedBy tax:C0011 ;
    skos:changeNote "Merged into Container Orchestration on 2026-01-15."@en .
```
