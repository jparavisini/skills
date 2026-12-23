# Metadata Standard Specification Template

## Element Categories and Standard Alignment

| Element | Category | Standard mapping | Cardinality | Datatype / CV binding | Handling rule |
|---|---|---|---|---|---|
| `id` | Structural | `dcterms:identifier` | `1..1` | URI / UUID | Immutable persistent asset identifier |
| `format` | Structural | `dcterms:format` | `1..1` | IANA media type CV | Machine-readable MIME type |
| `title` | Descriptive | `dcterms:title` | `1..1` | String (`langString`) | Primary display title of the asset |
| `type` | Descriptive | `dcterms:type` | `1..1` | CV: `content-type` (`article`, `guide`, `spec`) | Controlled asset genre; reject free text |
| `subject` | Descriptive | `dcterms:subject` | `1..*` | CV / Taxonomy: `domain-subjects` | Concept IDs/URIs expressing asset aboutness |
| `status` | Administrative | `adms:status` | `1..1` | CV: `lifecycle-status` (`draft`, `active`, `retired`) | Asset publication state |
| `modified` | Administrative | `dcterms:modified` | `1..1` | ISO 8601 (`xsd:dateTime`) | Last substantive update timestamp |
| `owner` | Administrative | `dcterms:publisher` | `1..1` | Team/org URI or ID | Accountable steward for maintenance |
| `wasDerivedFrom` | Provenance *(opt)* | `prov:wasDerivedFrom` | `0..*` | Asset URI | Upstream source record or ingestion batch |

## Validation Artifact Examples

### JSON Schema (Draft 2020-12 — Tier 0 / JSON stacks)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["id", "format", "title", "type", "subject", "status", "modified", "owner"],
  "properties": {
    "id": { "type": "string", "format": "uri" },
    "title": { "type": "string", "minLength": 1 },
    "type": { "enum": ["article", "guide", "spec"] },
    "subject": { "type": "array", "minItems": 1, "items": { "type": "string", "pattern": "^C[0-9]{4}$" } },
    "status": { "enum": ["draft", "active", "retired"] },
    "modified": { "type": "string", "format": "date-time" }
  },
  "additionalProperties": false
}
```

### W3C SHACL (Tier 1+ / RDF stacks)

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex: <https://example.org/schema/> .

ex:AssetMetadataShape a sh:NodeShape ;
    sh:targetClass ex:Asset ;
    sh:property [
        sh:path dcterms:title ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:datatype xsd:string ;
    ] ;
    sh:property [
        sh:path dcterms:type ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:class skos:Concept ;
        sh:node [
            sh:property [
                sh:path skos:inScheme ;
                sh:hasValue ex:ContentTypeScheme ;
            ]
        ] ;
    ] ;
    sh:property [
        sh:path dcterms:modified ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:datatype xsd:dateTime ;
    ] .
```

## Validation Gate Checks

1. **Category coverage:** Every element belongs to exactly one category (`Structural`, `Descriptive`, `Administrative`, `Provenance`, or `Social`).
2. **Controlled-value binding:** Every classification, status, or type element references a named Stage 1 CV (or appears in the vocabulary-gap list).
3. **Negative test:** At least one malformed sample record (missing required field or invalid CV value) fails validation with an explicit error.
4. **Positive test:** Representative valid sample records pass validation with zero warnings.
