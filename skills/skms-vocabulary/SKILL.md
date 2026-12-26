---
name: skms-vocabulary
description: >-
  Builds a deduplicated, disambiguated, defined controlled vocabulary
  (Stage 1 of an SKMS) under ANSI/NISO Z39.19 and W3C SKOS labels, paired
  with data cleaning and synonym reconciliation. Triggers: "controlled
  vocabulary", "canonical term list", "reconcile synonyms", "domain
  glossary", "deduplicate tags", "define domain terms", "SKMS stage 1".
  Don't use for metadata schemas (use skms-metadata), hierarchies (use
  skms-taxonomy), associative thesauri (use skms-thesaurus), or full
  pipeline orchestration (use skms-pipeline).
compatibility: >-
  Interactive. No network required. Hands off to skms-metadata when
  installed.
metadata:
  version: "1.0"
---

# skms-vocabulary

Build a controlled vocabulary: a finite list of preferred, standardized, defined terms that serves as Stage 1 of a Semantic Knowledge Management System (SKMS).

Anchor term-form, equivalence, and definition rules to **ANSI/NISO Z39.19-2005 (R2010)** and serialize machine-readable labels with **W3C SKOS** (`skos:prefLabel`, `skos:altLabel`, `skos:definition`, `skos:scopeNote`). Read `references/z39-19-checklist.md` before normalizing terms or running validation.

## Inputs

- Source term corpus: raw tags, database column values, product/content catalogs, domain documents, or stakeholder term lists.
- Target output format: CSV/YAML (Tier 0 bootstrap) or SKOS Turtle `.ttl` (Tier 1+).
- With no corpus given, ask the user for the domain boundary and at least one sample source of existing terms.

## Process

1. **Lock vocabulary conventions.** Ask the user in one batch to confirm:
   - Domain scope and excluded sub-domains.
   - Output format (CSV/YAML or SKOS `.ttl`) and URI/ID namespace pattern (for example, opaque IDs `vocab:C0001` vs. slug IDs).
   - Naming rules: casing, singular vs. plural policy (default: ANSI/NISO Z39.19 count-noun plural / mass-noun singular), and acronym policy (default: spell out preferred term; record acronym as `UF` / `skos:altLabel`).
   - Primary language tag (BCP 47, such as `en`).
2. **Harvest and clean candidate terms.** Extract raw terms alongside data cleaning: strip formatting noise, split compound strings that bundle two concepts, and flag out-of-scope terms for exclusion.
3. **Reconcile duplicates and synonyms.** Group exact duplicates, spelling variants, abbreviations, and synonyms into one concept:
   - Select one preferred term (`prefLabel`).
   - Record every non-preferred variant as `UF` (Use For) / `skos:altLabel` pointing to the preferred term (`USE`).
   - Disambiguate homographs with parenthetical qualifiers per ANSI/NISO Z39.19 (for example, `mercury (metal)` vs. `mercury (planet)`).
4. **Define every concept.** Write a concise, non-circular operational definition (`DEF` / `skos:definition`) for each preferred term and add a `scopeNote` whenever boundary ambiguity remains. Ask the user to resolve any contested term splits, merges, or definitions in one batch before finalizing.
5. **Emit the registry.** Write the controlled vocabulary in the confirmed format with stable IDs/URIs, preferred labels, `UF`/`altLabel` entries, definitions, scope notes, and status (`active` or `deprecated`).
6. **Run the validation gate.** Automate the Z39.19/SKOS registry checks in the emitted format. Test valid and invalid fixtures for each rule:
   - Require unique stable IDs and one preferred label per concept per language.
   - Per language, reject case-insensitive duplicate preferred labels and preferred/alternate label overlaps.
   - Require nonblank definitions on active terms.
   - Retain deprecated IDs. Require any replacement to resolve to a distinct active term.
   - Review non-circularity, homographs, acronyms, and remaining criteria in `references/z39-19-checklist.md`. Resolve every violation.
   - Commit the gate and tests to the target repo’s CI or `verify`. Validate the registry and valid fixtures. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate with registry validator and positive/negative fixtures.
- Canonical controlled vocabulary file (CSV/YAML or SKOS `.ttl`).
- Reconciliation log: merged duplicates, `UF` -> `USE` synonym pairs, disambiguated homographs, and excluded out-of-scope terms.
- Gate results.
- Handoff: when the user is continuing the SKMS build, hand off the registry to `skms-metadata` (if installed).

Done when the committed gate and tests pass in CI or `verify` and the registry passes editorial review.
