---
name: skms-metadata
description: Builds SKMS metadata application profiles, crosswalks and executable checks.
compatibility: Use database tests, JSON Schema or SHACL.
metadata:
  version: "1.1"
---

# skms-metadata

Apply `skms-pipeline` build rules.

1. Establish what records describe, what keys identify and which operations matter. Inspect source fields. Define the minimal [application profile](https://www.dublincore.org/specifications/dublin-core/singapore-framework/) with meanings, cardinalities, datatypes, languages and value rules. Reuse matching [DCMI](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) or [PROV-O](https://www.w3.org/TR/prov-o/) terms.
2. Map fields to properties. Document authority, transformations, defaults, missing values and loss. Refresh controlled bindings from `skms-vocabulary` or pin a lookup. Hold records with unresolved required values for correction.
3. Test missing, extra and invalid fields, counts, dates, languages and bindings. Database checks can suffice locally. For JSON exchange, validate the [schema](assets/profile.json) and check records with [format assertions](https://json-schema.org/draft/2020-12/json-schema-validation). For RDF verify [shapes](assets/profile.ttl), target coverage and conformance.

The [record](assets/document.json) supplies the Document IRI and identifier from `id`, English title, topic IDs from `subject` and steward from `owner`.
