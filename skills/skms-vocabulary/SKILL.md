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
  Interactive. Builds use Git and a CSV, YAML or RDF validator. Use a local source snapshot for offline work.
metadata:
  version: "1.1"
---

# skms-vocabulary

Build a controlled vocabulary with stable concept IDs, evidence for each decision and a policy for future changes. Read [the term checklist](references/z39-19-checklist.md) before normalizing terms.

## Inputs

Inspect the project record, source corpus and any previous release. Accept raw tags, field values, documents or stakeholder lists. If no corpus exists, request a sample and domain boundary. Confirm unresolved choices in one batch.

## Process

1. **Set scope.** Record the decision and audience, in-scope and excluded concepts, steward and approver. Choose CSV/YAML or SKOS Turtle, an immutable ID pattern, supported BCP 47 language tags, case, number and abbreviation policy. Reserve stable scheme IDs for fields that need different value sets.
2. **Harvest candidates.** Preserve the original string, source system, record key, language, context and extraction date. Normalize a separate comparison key. Flag out-of-scope entries. Split compounds only when the parts represent independent concepts.
3. **Resolve meaning.** Compare definitions and usage before merging variants. Select a preferred label for each required language. Link synonyms and acronyms as alternate labels. Qualify homographs. Retain ambiguous variants for human review. Record each candidate as approved, merged, excluded or deferred with a reason.
4. **Define and approve.** Give each active concept a non-circular definition identifying its broader kind and distinguishing characteristics. Record the definition source and an example. Add scope notes for ambiguous boundaries. Batch contested decisions for the approver. Keep unresolved candidates out of the active release.
5. **Publish a versioned registry.** Preserve an ID across label changes. For a merge retain retired IDs and link the successor. For a split, queue existing assignments for reclassification. Record reviewer, date, rationale and replacement history, including retirement without a successor.
6. **Validate.** Check the registry against the checklist and previous release. Commit the gate to the target repo's CI or `verify`. Pair each automated rule with a valid fixture and a failing fixture that triggers the expected violation. Record the editorial checks separately.

## Output

- Registry with IDs, labels, languages, definitions, notes, scheme IDs, release and lifecycle state.
- Source-to-concept reconciliation log, approval evidence, contested decisions and exclusions.
- Committed validation gate, fixtures and results. Pass the active value sets and release ID to `skms-metadata` when continuing and installed.

Complete when the committed checks pass, the approver accepts the active release and every candidate has a recorded disposition.
