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
  Interactive. No network required. Hands off to skms-taxonomy when
  installed.
metadata:
  version: "1.0"
---

# skms-metadata

Design a domain metadata standard that encodes asset "aboutness" via schema-based control and binds metadata elements to allowable controlled-vocabulary values.

Anchor standard element reuse to **Dublin Core (`DCTERMS`)** and **W3C `PROV-O`**, and emit machine-checkable validation in **JSON Schema** (Draft 2020-12) or **W3C SHACL**. Read `references/metadata-template.md` before drafting the schema.

## Inputs

- Stage 1 controlled vocabulary artifact (from `skms-vocabulary` or existing registry).
- At least 3–5 representative sample assets or records the metadata schema must describe.
- If no controlled vocabulary exists yet, report which candidate fields lack controlled values and ask whether to run `skms-vocabulary` (if installed) first or mark those fields as open vocabulary gaps.

## Process

1. **Scope asset types and constraints.** Ask the user in one batch to confirm:
   - Asset/entity types covered by this schema (such as documents, products, datasets, media).
   - Whether extended categories beyond core **Structural**, **Descriptive**, and **Administrative** are needed (**Provenance**, **Social**).
   - Target validation format: JSON Schema (API/document/SQL stacks) or W3C SHACL (RDF/SKOS stacks).
   - Mandatory vs. optional enforcement policy for legacy records (strict reject vs. warn-and-backfill).
2. **Inventory and classify every metadata element.** Assign each element to exactly one primary category:
   - **Structural:** machine readability, format, identifiers, container/part links, schema version.
   - **Descriptive:** context and "aboutness" (title, subject, content type, audience, abstract).
   - **Administrative:** maintenance, lifecycle status, owner, rights, created/modified timestamps.
   - **Provenance / Social** *(when enabled)*: source lineage (`PROV-O`), derivation, ratings, or community annotations.
3. **Align to published metadata standards.** Map each element to an existing `DCTERMS` or `PROV-O` term before minting a custom element name; document every local extension explicitly.
4. **Bind allowable values and record gaps.** For every element:
   - State datatype, cardinality (`0..1`, `1..1`, `0..*`, `1..*`), and exact handling direction.
   - Bind closed-list elements to a Stage 1 controlled vocabulary (referencing concept IDs/URIs, not free text).
   - List every element that needs a new or expanded controlled vocabulary as an explicit **vocabulary gap** (feeds Stage 1 backfill and scopes Stage 3–4).
5. **Generate the validation artifact.** Emit a JSON Schema or SHACL shapes file enforcing required elements, datatypes, cardinality, and controlled-vocabulary bindings.
6. **Run the validation gate.** Validate the schema itself with the Draft 2020-12 meta-schema or pySHACL Meta-SHACL. Test positive and negative records against the emitted schema. Check all sample assets:
   - 100% of elements have a single category, clear definition, cardinality, and datatype or vocabulary binding.
   - Every controlled field rejects out-of-vocabulary test values.
   - Every sample asset either passes or produces a concrete remediation item.
   - Commit the gate and tests to the target repo’s CI or `verify`. Require artifacts and valid fixtures to pass. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate with schema validator and positive/negative sample-record tests.
- Metadata element specification table (name, category, definition, standard alignment, cardinality, datatype/CV binding).
- Machine-checkable validation file (JSON Schema or SHACL `.ttl`).
- Vocabulary-gap list naming missing controlled vocabularies to build or expand.
- Sample-asset validation results.
- Handoff: hand off vocabulary gaps to `skms-vocabulary` if needed, or advance to `skms-taxonomy` (if installed).

Done when the committed gate and tests pass in CI or `verify`, the specification is complete, and all vocabulary gaps are documented.
