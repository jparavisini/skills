# RDF dataset and release checks

Use [RDF datasets](https://www.w3.org/TR/rdf11-concepts/#section-dataset) and [SPARQL graph patterns](https://www.w3.org/TR/sparql11-query/#rdfDataset). A named graph identifies a set of triples. Enforce write and read permissions in the surrounding system, including derived indexes.

## Graph manifest

Use separate stable IRIs for terms, schema, entities and graphs. Record the file or transformation, version and approved writer for each graph. The worked example expands `g:` to `https://example.org/graph/`.

| Graph | Load from | Allowed use |
|---|---|---|
| `g:vocab` | Approved registry, hierarchy and label projections | Validate assignments against the active release and resolve labels |
| `g:ontology` | Versioned schema and resolved imports | Supply the intended type and property rules |
| `g:shapes` | Metadata and business constraints | Pass as a separate shapes graph |
| `g:instances` | Accepted source records | Assert domain facts only |
| `g:provenance` | Ingestion runs and source versions | Trace the source and transformation for each release |

Map a source key to the same entity IRI on replay. Record a separate run ID for each execution. Keep retired IDs resolvable. Rebuild affected projections after a change. A failed release must leave the preceding graph and index available.

## Example question

Which active guides cover operations processes, including narrower topics?

[Sample dataset](../assets/sample.trig) contains the instance, provenance and a small vocabulary projection. [Query](../assets/guides.rq) reads the two named graphs explicitly. The expected row contains document 42, its English title and subject C0011. A label change must leave the IDs intact.

Run from this skill's directory with Apache Jena.

```sh
riot --validate assets/sample.trig
arq --data=assets/sample.trig --query=assets/guides.rq
```

## Validation boundary

1. Load the trusted vocabulary and schema separately from the incoming records. Reject unexpected graph names, predicates and assertion subjects before merging. In particular, an incoming record cannot declare scheme membership, grant itself a type outside the input profile or add inference rules.
2. Select the instance data and required trusted lookup facts. Pass the [SHACL](https://www.w3.org/TR/shacl/) shapes separately. Verify the focus IDs against the expected input keys, including a fixture missing its type. Fail if any expected record escapes validation.
3. Test the original data and the intended inferred view. A property range can infer `skos:Concept` on an invented IRI. Require membership in the trusted active set independently of inferred types. Test an unknown topic, wrong scheme, retired ID and missing field.
4. Read only the specified graphs for each question. Test a misleading triple in an unrelated graph and an empty answer. Compare typed RDF values, language tags and duplicates. A successful query execution alone cannot establish correctness.
