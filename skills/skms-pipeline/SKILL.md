---
name: skms-pipeline
description: Plans and builds semantic knowledge management systems (SKMS). Assesses maturity and selects the earliest sufficient stage.
compatibility: Install the skms-* bundle. Builds require Git and stage validators.
metadata:
  version: "1.1"
---

# skms-pipeline

Inspect releases, records and CI. Ask once for missing decisions. Score each stage `absent`, `informal` (present without passing evidence) or `verified` (machine-readable, approved and tested). Cite release, path, owner, consumer, command and result.

## Choose the earliest stage that answers all questions

1. `skms-vocabulary` — controlled terms and stable IDs
2. `skms-metadata` — flat filtering, tagging or exchange
3. `skms-taxonomy` — hierarchical navigation
4. `skms-thesaurus` — search expansion or vocabulary alignment
5. `skms-ontology` — formal schema or inference
6. `skms-graph` — integrated RDF queries

Use `skms-stack` for tooling. For roadmaps, stop with the assessment, target, gaps, tools, actions and measures.

## Shared build rules

1. Version one project record with scope, exclusions, decision, audience, steward and approver. Trace artifacts to question IDs, parameters, dates, expected answers, counterexamples and valid empty cases.
2. Read and run only the target and unmet dependencies in stage order. Block until required inputs or validated substitutes exist. Record optional waivers separately with approval, scope, reason, owner, compensating test and expiry.
3. Pin releases, namespaces, tools, imports and inference settings. Preserve raw values, source keys and IDs. Check active membership against the trusted scheme release. Reject unknown, retired, self-declared and wrong-scheme IDs regardless of syntax or inferred type.
4. Commit each stage's executable checks and fixtures to the target repo's CI or `verify`. Parse exports. Test each rule with positive and negative cases. Assert exact answers or offending IDs, fields and violations.
5. Require approvals and passing checks before advancing or publishing. Mark unrun checks unverified. Fix upstream causes, regenerate and retest affected outputs.
6. Record owners, review dates and rollback steps. Compare baseline and target on the same evaluation set and denominator. Route misses upstream.
