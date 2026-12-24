# SKOS / SKOS-XL Thesaurus Rules and Validation

## Plain SKOS vs. W3C SKOS-XL

- Use **plain SKOS** (`skos:prefLabel`, `skos:altLabel`, `skos:hiddenLabel`) when labels are simple language-tagged strings with no per-label metadata.
- Use **W3C SKOS-XL** (`skosxl:Label` + `skosxl:literalForm`) when you need any of:
  - Per-label provenance, editorial approval status, or deprecation dates.
  - Typed links between two labels (`skosxl:labelRelation`, such as linking an acronym label to its full-form label).
  - Fine-grained multilingual translation workflows tracked per label.

### SKOS-XL Snippet (Turtle)

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix skosxl: <http://www.w3.org/2008/05/skos-xl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ex: <https://example.org/thesaurus/> .

ex:C0001 a skos:Concept ;
    skosxl:prefLabel ex:L0001 ;
    skosxl:altLabel ex:L0002 ;
    skos:related ex:C0042 .

ex:L0001 a skosxl:Label ;
    skosxl:literalForm "Mission to Planet Earth"@en ;
    dcterms:created "1995-04-01"^^<http://www.w3.org/2001/XMLSchema#date> .

ex:L0002 a skosxl:Label ;
    skosxl:literalForm "MTPE"@en ;
    ex:acronymOf ex:L0001 .
```

## ISO 25964-2 Cross-Vocabulary Mapping Predicates

| Predicate | Use when | Transitive? |
|---|---|---|
| `skos:exactMatch` | Concepts are interchangeable across a wide range of retrieval applications | Yes (and symmetric) |
| `skos:closeMatch` | Concepts are sufficiently similar for some retrieval uses but not universally interchangeable | No (symmetric) |
| `skos:broadMatch` | Target concept in the external scheme is broader than the local concept | No (inverse: `narrowMatch`) |
| `skos:narrowMatch` | Target concept in the external scheme is narrower than the local concept | No (inverse: `broadMatch`) |
| `skos:relatedMatch` | Associative cross-scheme link between non-hierarchical concepts | No (symmetric) |

Use `*Match` predicates only across **different** `skos:ConceptScheme`s. Within one scheme, use `skos:broader`, `skos:narrower`, and `skos:related`.

## Semantic Integrity Queries (SPARQL)

### 1. SKOS S27 — Hierarchical and associative clash (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?a ?b WHERE {
  ?a skos:broader+ ?b .
  { ?a skos:related ?b . } UNION { ?b skos:related ?a . }
}
```

### 2. Self-related concepts (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?a WHERE { ?a skos:related ?a . }
```

### 3. SKOS S46 — Mapping predicate clash (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?a ?b WHERE {
  ?a skos:exactMatch ?b .
  { ?a skos:broadMatch ?b . }
  UNION { ?a skos:narrowMatch ?b . }
  UNION { ?a skos:relatedMatch ?b . }
}
```

### 4. Mapping predicate misused inside the same `ConceptScheme` (must return 0 rows)

```sparql
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?a ?p ?b WHERE {
  VALUES ?p { skos:exactMatch skos:closeMatch skos:broadMatch skos:narrowMatch skos:relatedMatch }
  ?a ?p ?b ; skos:inScheme ?s .
  ?b skos:inScheme ?s .
}
```
