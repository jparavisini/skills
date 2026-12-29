# Document application profile

Follow [DCMI application profile guidance](https://www.dublincore.org/specifications/dublin-core/profile-guidelines/). Check the meaning of each [DCMI term](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/). Use [PROV-O](https://www.w3.org/TR/prov-o/) for lineage. A source entity can be the object of `prov:wasDerivedFrom`. An ingestion activity belongs on `prov:wasGeneratedBy`.

## Worked crosswalk

The [input record](../assets/document.json) represents a guide. The target is `ex:Asset`, including its subclass `ex:Document`. Expand `ex:` under `https://example.org/schema/` and `v:` under `https://example.org/terms/`. This example requires every field. Reject missing or null values. Quarantine conflicting identifiers.

| Source key | Category | Target | Count | Meaning and transformation |
|---|---|---|---|---|
| id | Structural | dcterms:identifier | 1 | Persistent HTTPS document key. Use as subject IRI and retain its string as the identifier. |
| format | Structural | dcterms:format | 1 | Media type. Map `text/plain` to the IANA media type IRI. |
| title | Descriptive | dcterms:title | 1 | Nonblank display name. The source language is English. Add `@en`. |
| type | Descriptive | dcterms:type | 1 | Record genre. Resolve `guide` in the Kinds scheme. |
| subject | Descriptive | ex:hasTopic | 1..* | Distinct approved IDs in Subjects. Emit one IRI per ID. Order carries no meaning. |
| status | Administrative | ex:status | 1 | Publication state. This export accepts only `active` in States. |
| modified | Administrative | dcterms:modified | 1 | Last change. Preserve the timestamp and offset as `xsd:dateTime`. |
| owner | Administrative | ex:steward | 1 | Maintenance team IRI. Use `dcterms:publisher` separately for the party making the asset available. |

## Validation

- [JSON Schema](../assets/profile.json) uses [Draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-validation). Turn on format assertions for URIs and timestamps. Check a complete record after meta-validation. A closed object must declare every required key.
- [SHACL](../assets/profile.ttl) checks the mapped fields. Supply the trusted scheme and subclass triples in the data graph. If validating before the ontology exists, type the test record explicitly as `ex:Asset`. Require at least one expected target per positive fixture.
- Generate `enum` and `sh:in` from the same active release. For large schemes use a lookup against a pinned registry. The presence of `skos:Concept` typing or self-asserted scheme membership in incoming data cannot establish approval. Reject a submitted `C9999` even if the record declares it a member.
- When the source supplies multilingual titles, specify permitted tags and use `sh:uniqueLang` for one per language. Check required languages separately.
