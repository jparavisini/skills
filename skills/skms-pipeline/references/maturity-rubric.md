# SKMS maturity rubric

For each stage, record the artifact path and release, consumer, owner, verification command and result. Score it as `absent`, `informal` (present without passing evidence) or `verified` (machine-readable with passing checks and recorded editorial decisions). Track applicability and approved waivers separately.

| Stage and stopping point | Required evidence | Risk if omitted |
|---|---|---|
| 1 · Governed glossary | Source records → approved IDs, definitions, variants, language and lifecycle tests | Ambiguous labels collapse distinct meanings. |
| 2 · Consistent tagging, filtering or exchange | Registry release + representative assets → application profile, system crosswalks, JSON Schema or SHACL fixtures | Records disagree about types, value sets or required fields. |
| 3 · Hierarchical navigation | Approved terms + controlled fields → SKOS schemes, placement decisions, reachability and cycle tests | Facets hide valid items or retrieve unrelated ones. |
| 4 · Search expansion or vocabulary alignment | Validated schemes → SKOS or SKOS-XL labels, reviewed associations, requested mappings and clash tests | Expansion confuses synonyms with neighboring topics. |
| 5 · Reusable schema or formal inference | Relevant releases + questions → RDFS or OWL schema, example individuals, expected inferences and consistency evidence for the selected regime | A schema can parse yet imply unintended types. |
| 6 · Integrated graph or query service | Applicable releases + source records → RDF dataset, ingestion provenance, targeted SHACL results, SPARQL answers and consumer views | A passing query can silently read the wrong graph or omit records. |

Classify dependencies by the evidence the consumer needs. A flat scheme can supply controlled values without hierarchy. A graph querying asserted facts can use an existing schema without an OWL reasoner. Document which tests remain applicable in each case.

## Project record

Keep one versioned record in the target repo's native format. Include the following fields.

- **Decision** — audience, scope, excluded cases, steward, approval authority, target stage.
- **Question** — stable ID, parameters, as-of time, required evidence, expected and forbidden answers, legitimate empty case.
- **Release** — source keys, namespace policy, input versions, generated artifacts, dependencies, validation commands, outcomes, waivers.
- **Measurement** — metric, baseline, target, evaluation set, owner, cadence, corrective action.

For retrieval, measure precision and recall at a fixed cutoff on held-out queries. For RAG, compare citation support and retrieval recall. For entity resolution, track false merges and missed matches independently. Preserve the evaluation set and denominator across comparisons.

## Maintenance

1. Preserve source keys and raw values when cleaning a batch.
2. Reconcile IDs, queue ambiguous matches and assess coverage gaps.
3. Load a staged release with provenance. Replaying the batch must preserve entity IDs.
4. Validate records, inferences and expected answers. Route failures to the owning stage.
5. Publish accepted artifacts and rebuild affected consumer indexes. Keep the previous release for rollback.
6. Compare measured outcomes to the agreed baseline and feed unresolved cases back into intake.
