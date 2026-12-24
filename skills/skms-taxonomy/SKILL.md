---
name: skms-taxonomy
description: >-
  Structures a controlled vocabulary into a standards-compliant parent–child
  taxonomy (Stage 3 of an SKMS) encoded in W3C SKOS and validated against
  ANSI/NISO Z39.19, ISO 25964-1, and RDF structural integrity rules.
  Triggers: "build a taxonomy", "parent-child hierarchy", "SKOS taxonomy",
  "category tree", "broader narrower hierarchy", "taxonomy governance",
  "SKMS stage 3". Don't use for flat term lists (use skms-vocabulary),
  associative/synonym thesauri (use skms-thesaurus), or formal ontologies
  (use skms-ontology).
compatibility: >-
  Interactive. No network required. Hands off to skms-thesaurus when
  installed.
metadata:
  version: "1.0"
---

# skms-taxonomy

Transform a Stage 1 controlled vocabulary into a machine-readable parent–child taxonomy encoded in **W3C SKOS**, aligned with **ANSI/NISO Z39.19-2005 (R2010)** and **ISO 25964-1**.

Read `references/skos-taxonomy-patterns.md` before emitting SKOS or running structural validation.

## Inputs

- Stage 1 controlled vocabulary (preferred terms, `altLabel`/`UF`, definitions) and Stage 2 metadata schema (target controlled fields).
- Primary consumption use cases (navigation, ML classification, faceted search, or tagging).
- If the input contains uncleaned duplicates or undefined terms, stop and report the hygiene gaps; ask whether to run `skms-vocabulary` (if installed) before modeling parent–child edges.

## Process

1. **Lock the taxonomy design decisions.** Ask the user in one batch to settle all six design questions before drawing branches:
   - **Depth:** Maximum hierarchy levels (for example, 3–4 levels for UI navigation; deeper for technical classification).
   - **Granularity:** Leaf-node specificity criterion (how narrow a concept gets before it belongs in an instance attribute or metadata field instead of a taxonomy node).
   - **Hierarchy type:** Strict monohierarchy (one parent per concept) or controlled polyhierarchy (multiple `skos:broader` parents allowed with explicit rule).
   - **Localization:** Single language or multilingual `prefLabel`s (list BCP 47 language tags).
   - **Controlled vocabulary lifecycle:** Deprecate the standalone Stage 1 CV once absorbed into the SKOS `ConceptScheme`, or retain it as a synchronized flat list.
   - **Concept-intake governance:** How new concepts are proposed, reviewed, merged, or deprecated (using `owl:deprecated true` and `dcterms:isReplacedBy` rather than silent URI deletion).
2. **Guard against spreadsheet lock-in.** If the user proposes maintaining the taxonomy solely in a spreadsheet, flag the risks (no persistent URIs, no machine-readable SKOS semantics, no cycle or clash checks) and output canonical W3C SKOS Turtle (`.ttl`) or JSON-LD as the source of truth (with optional CSV export for stakeholder review).
3. **Construct the hierarchy.** Organize concepts under one or more `skos:ConceptScheme`s:
   - Mark root categories with `skos:hasTopConcept` / `skos:topConceptOf`.
   - Link parent–child pairs with `skos:broader` (and optional materialized `skos:narrower` inverses).
   - Enforce consistent hierarchical relation semantics per ISO 25964-1 (generic *is-a*, partitive *part-of*, or instance — never mix arbitrary "related to" associations into `skos:broader`; defer those to `skms-thesaurus`).
4. **Run the structural validation gate.** Save structural SPARQL checks as `.rq` files per `references/skos-taxonomy-patterns.md`. Pair each with valid and invalid fixtures:
   - **Acyclic:** Zero recursive loops (`broader+` never reaches the starting concept).
   - **No orphans:** Every concept belongs to a `skos:ConceptScheme` and either is a `topConceptOf` or reaches a top concept via `skos:broader+`.
   - **Depth & hierarchy compliance:** Every branch obeys the confirmed max depth and mono-/polyhierarchy rule.
   - **Label integrity:** Every concept retains its Stage 1 `skos:prefLabel` (unique per language, SKOS S14) and active concepts have nonblank `skos:definition` values.
   - **RDF parsing and comparison:** Parse each file with RDFLib or equivalent. When emitting both Turtle and JSON-LD, test RDF graph isomorphism with matching and mismatched fixtures.
   - Commit the gate and tests to the target repo’s CI or `verify`. Require artifacts and valid fixtures to pass. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate with structural `.rq` suite, RDF checks, and red/green fixtures.
- W3C SKOS taxonomy file (`.ttl` or JSON-LD) containing `ConceptScheme`, top concepts, `broader`/`narrower` hierarchy, labels, and definitions.
- Recorded answers to all six taxonomy design & governance decisions.
- Deferred associative links list (cross-branch relations flagged for Stage 4 instead of forced into parent–child edges).
- Gate results.
- Handoff: when maturing into associative relations and cross-vocabulary mappings, hand off to `skms-thesaurus` (if installed).

Done when the committed gate and tests pass in CI or `verify` and all six decisions are documented.
