---
name: skms-metadata
description: >-
  Designs a domain metadata standard (Stage 2 of an SKMS) categorizing
  structural, descriptive, and administrative elements (plus optional
  social and provenance elements), binding controlled fields to Stage 1
  controlled vocabularies, and producing a JSON Schema or W3C SHACL
  validation artifact. Triggers: "metadata standard", "metadata schema",
  "encode aboutness", "bind controlled vocabulary", "entity-value schema",
  "SKMS stage 2". Don't use to create term lists (use skms-vocabulary),
  hierarchies (use skms-taxonomy), or formal ontologies (use skms-ontology).
compatibility: >-
  Interactive. Builds use Git and a JSON Schema 2020-12 validator or a SHACL processor with local vocabulary data.
metadata:
  version: "1.1"
---

# skms-metadata

Define a metadata application profile for each record class. Read [the profile template](references/metadata-template.md) before choosing field mappings.

## Inputs

Inspect the project record, the approved vocabulary release, source schemas and representative records. Start with three to five examples across the target classes, including exceptions. Ask once for missing classes, systems, validation format and legacy record policy. If controlled values are missing, identify the affected fields and request a registry or backfill through `skms-vocabulary` if installed.

## Process

1. **Define targets.** Record the profile ID, version, owner, purpose, target classes and expected source keys. For each question identify which fields support the answer. Include one negative example per class.
2. **Inventory elements.** Give each field a definition, primary category (structural, descriptive, administrative, provenance or social), obligation, cardinality, datatype or node kind, language policy, entry guidance and example. Separate publication, ownership and stewardship.
3. **Crosswalk each source.** Record the source system and path, target predicate, transformation, missing-value behavior, authority on conflict and loss on export. Check DCMI terms and PROV-O semantics before declaring a local extension. Preserve source keys for reconciliation.
4. **Bind controlled values.** Use the approved IDs for the field's class, scheme and release. Generate allowlists from the trusted registry. Record gaps with an owner and blocking decision. Keep unresolved required values out of the accepted set. Regenerate bindings after changes to membership or lifecycle state.
5. **Generate validators.** Use JSON Schema Draft 2020-12 for JSON records or SHACL for RDF. When both are needed, derive them from the same profile and test corresponding records. Validate the schema against its meta-schema or use Meta-SHACL. Enable JSON format checking explicitly. For SHACL compare the expected and actual target IDs before accepting conformance.
6. **Exercise the profile.** Test missing and extra fields, wrong cardinality, bad dates, wrong languages, unknown IDs, retired IDs and wrong-scheme IDs. Require the expected field and violation on each failing fixture. Reconcile every sample with a passing result or a documented remediation under the agreed legacy policy. Commit the checks and fixtures to the target repo's CI or `verify`.

## Output

- Versioned class profiles, source crosswalks, validation files, sample results and vocabulary gap register.
- Committed gate and fixtures. Pass scheme bindings and exclusions to `skms-taxonomy` if installed and continuing.

Complete when all required bindings resolve, the committed tests pass and unresolved legacy records have an explicit disposition.
