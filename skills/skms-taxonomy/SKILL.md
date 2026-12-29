---
name: skms-taxonomy
description: >-
  Structures a controlled vocabulary into a parent–child
  taxonomy (Stage 3 of an SKMS) encoded in W3C SKOS with tests for
  scheme membership, reachability and label integrity.
  Triggers: "build a taxonomy", "parent-child hierarchy", "SKOS taxonomy",
  "category tree", "broader narrower hierarchy", "taxonomy governance",
  "SKMS stage 3". Don't use for flat term lists (use skms-vocabulary),
  associative/synonym thesauri (use skms-thesaurus), or formal ontologies
  (use skms-ontology).
compatibility: >-
  Interactive. Builds use Git, an RDF parser and a SPARQL 1.1 engine. Supply local vocabulary releases.
metadata:
  version: "1.1"
---

# skms-taxonomy

Build an acyclic SKOS taxonomy for a stated classification or retrieval task. Read [hierarchy patterns and checks](references/skos-taxonomy-patterns.md).

## Inputs

Use the approved registry, field bindings, use cases and representative items. If IDs, definitions or source decisions are missing, report the affected terms and request backfill through `skms-vocabulary` if installed. Record an inapplicable metadata profile when no fields consume the taxonomy.

## Process

1. **Define coverage.** For each facet record the decision, audience, in-scope topics, exclusions, examples, owner and acceptance test. Separate independent dimensions such as subject and publication state. Retain flat schemes when ordering adds no retrieval value.
2. **Set design policy.** Confirm unresolved choices in one batch. Record maximum depth (roots at level 1), leaf granularity, single or multiple parents, required languages, authoritative registry and synchronized exports, and intake rules for proposals, merges and retirement. Preserve immutable IDs through label edits.
3. **Place concepts.** Account for every approved ID by placement or documented exclusion. Declare schemes, membership and top concepts. For each edge, record the relation type and a counterexample that would disqualify it. Defer associative links. Permit several parents only under the agreed rule. Define what expansion through each relation means for consumers.
4. **Check meaning.** Ask independent editors to classify borderline items where possible. Compare disagreements and identify missing or overlapping categories. Record unresolved judgments. Acyclicity alone cannot prove coverage.
5. **Test structure.** Run the reference queries on the authorized vocabulary graph. Validate depth on every branch, required languages, definitions, preserved IDs and labels, and agreement with the metadata release. Parse each RDF file. When shipping Turtle and JSON-LD, compare graph isomorphism and include a deliberately changed comparison fixture.
6. **Publish reproducibly.** Use versioned Turtle or JSON-LD for interchange. Accept tabular editing when the exporter preserves IDs, languages, edge types, provenance and review history. Commit the structural `.rq` queries, editorial results and valid and failing fixtures to CI or `verify`. Assert the expected concept or edge in each failure.

## Output

- SKOS release, coverage model, design decisions, edge evidence, exclusions and deferred associations.
- Committed tests and results. Regenerate affected metadata bindings. Pass the release and deferred links to `skms-thesaurus` if continuing and installed.

Complete when all applicable gates pass and the owner accepts the coverage decisions.
