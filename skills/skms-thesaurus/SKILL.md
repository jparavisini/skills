---
name: skms-thesaurus
description: >-
  Enriches a SKOS scheme with synonyms, associative links and reviewed
  mappings across vocabularies (Stage 4 of an SKMS) using SKOS or SKOS-XL.
  Triggers: "build a thesaurus", "SKOS-XL",
  "associative relations", "related terms", "vocabulary crosswalk",
  "ISO 25964", "exactMatch closeMatch", "SKMS stage 4". Don't use to build
  initial hierarchies (use skms-taxonomy), flat term lists (use
  skms-vocabulary), or formal OWL ontologies (use skms-ontology).
compatibility: >-
  Interactive. Builds use Git, an RDF parser and SPARQL 1.1. Provide versioned target vocabulary snapshots for offline mapping.
metadata:
  version: "1.1"
---

# skms-thesaurus

Enrich a validated SKOS scheme with labels, associative links and mappings for specific retrieval tasks. Read [label and mapping checks](references/thesaurus-validation.md).

## Inputs

Inspect the scheme release, deferred links, search examples and any external vocabulary snapshots. If no validated scheme exists, request a release or invoke `skms-taxonomy` if installed. A flat scheme with explicit membership and top concepts is sufficient. Reuse existing hierarchy checks.

## Process

1. **Set retrieval policy.** Confirm the languages, label representation, association criteria, external schemes and supported query expansion. For each use case capture a desired match and an item to exclude.
2. **Resolve labels.** Add true synonyms and variants as alternate labels. Keep search-only forms hidden from display. Use SKOS-XL when labels need their own provenance, lifecycle or typed links. Materialize plain labels for clients without property-chain inference. Check agreement between both representations.
3. **Add associations.** Record why a link helps a user cross branches. Separate suggestions from equivalent terms. Add examples and scope notes at ambiguous boundaries. Use notation for codes and collections for display groups. Use an ordered collection when order carries meaning. Record editorial decisions and changes.
4. **Align schemes.** Select a mapping predicate using the reference. Record source and target IDs, scheme releases, direction, rationale, reviewer, date, confidence and approval status. Mark unverifiable targets unresolved. Publish only approved mappings. Retest mappings when either release changes.
5. **Validate.** Extend the committed structural checks with S13, S14, S27, S46, self-link, mapping scope and XL tests. Check a reversed assertion, a chain and a mixed plain/XL collision. Require the expected offending resources for each violation. Parse all RDF and compare retrieval precision and recall before and after expansion on the same queries. Commit gates and positive and negative fixtures to the target repo's CI or `verify`.

## Output

- Versioned SKOS or SKOS-XL release, label projection, approved crosswalks and unresolved mappings.
- Committed tests, semantic results and retrieval measurements. Hand off to `skms-ontology` when formal inference is required and the skill is installed.

Complete when the applicable checks pass and the retrieval owner accepts the measured tradeoffs.
