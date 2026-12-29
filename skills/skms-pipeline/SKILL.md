---
name: skms-pipeline
description: Assesses, builds or improves a Semantic Knowledge Management System (SKMS).
compatibility: Install the skms-* bundle. Releases require Git and executable checks.
metadata:
  version: "1.1"
---

# skms-pipeline

Inspect sources, consumers, releases and tests. Confirm the outcome, an example and a counterexample with the user. Propose the smallest sufficient change in plain language. Ask again when a decision affects meaning, scope, cost or acceptance.

## Choose the work

1. `skms-vocabulary` — concepts, IDs and labels
2. `skms-metadata` — records, filtering or exchange
3. `skms-taxonomy` — hierarchical classification or navigation
4. `skms-thesaurus` — associations, vocabulary alignment or search expansion
5. `skms-ontology` — formal semantics or inference
6. `skms-graph` — validated, queryable RDF knowledge graph

Use `skms-stack` for tooling. For roadmaps, rate relevant stages absent, informal or verified. Report evidence, gaps, target, actions and success measures. Stop there.

## Shared build rules

1. Version one project record with scope, exclusions, audience, sources, permissions, owner, approver and decisions. Link questions to inputs, expected answers, counterexamples and valid empty cases.
2. Run only unmet prerequisites and the target. Reuse verified inputs when purpose and version match. Stop at the agreed deliverable. A full graph requires reviewed terms, a formal model and linked source records. Confirm whether hierarchy, associations or mappings help.
3. Pin releases, namespaces, tools and inference settings. Preserve source values, keys and IDs. Check controlled IDs against the trusted scheme’s active set independently of submitted claims.
4. Version tests and fixtures in CI or a verification script. Parse exports. Assert exact positive and negative results. Verification requires machine-readable output, approval and passing tests. Report failed or unrun checks. Block dependent work and release until verified.
5. Trace failures upstream. Regenerate and retest affected outputs against agreed cases and any baseline. Record review dates and rollback steps.
