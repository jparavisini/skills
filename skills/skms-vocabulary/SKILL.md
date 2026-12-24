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
6. **Run the validation gate.** Check every criterion in `references/z39-19-checklist.md`:
   - Every concept has a unique stable ID/URI and exactly one `prefLabel` per language.
   - Zero concepts lack a non-circular `definition`.
   - Zero `prefLabel` strings collide with another concept's `prefLabel` or `altLabel` in the same language.
   - Zero unresolved homographs or ambiguous acronyms remain.
   - Fix every violation before finishing.

## Output

- Canonical controlled vocabulary file (CSV/YAML or SKOS `.ttl`).
- Reconciliation log: merged duplicates, `UF` -> `USE` synonym pairs, disambiguated homographs, and excluded out-of-scope terms.
- Validation gate pass/fail summary.
- Handoff: when the user is continuing the SKMS build, hand off the registry to `skms-metadata` (if installed).

Done when the registry is written and passes all validation gate checks.
