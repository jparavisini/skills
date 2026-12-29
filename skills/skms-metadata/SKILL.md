---
name: skms-metadata
description: Builds metadata application profiles, crosswalks and JSON Schema or SHACL checks in SKMS stage 2.
compatibility: Requires JSON Schema 2020-12 or SHACL validation.
metadata:
  version: "1.1"
---

# skms-metadata

Apply `skms-pipeline` build rules.

1. Map source paths to predicates per class. Record definition, category, cardinality, datatype, languages, example, transformation, authority, missing values and export loss. Check [DCMI](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) and [PROV-O](https://www.w3.org/TR/prov-o/) before extending.
2. Regenerate `enum` or `sh:in` per registry release or use a pinned lookup. Block unresolved required values. Assign legacy exceptions for remediation.
3. Validate [JSON schemas](https://json-schema.org/draft/2020-12/json-schema-validation) and enable JSON format assertions. For RDF run Meta-SHACL and check focus coverage. Test missing and extra fields, counts, dates, languages and bindings.

Compare the [JSON record](assets/document.json), [schema](assets/profile.json) and [shapes](assets/profile.ttl). Map structural IDs to subject IRIs, descriptive topics to `ex:hasTopic` and administrative owners to `ex:steward`. Supply trusted scheme and subclass triples.
