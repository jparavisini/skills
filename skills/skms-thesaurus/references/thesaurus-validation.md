# Thesaurus labels and mappings

Use [SKOS](https://www.w3.org/TR/skos-reference/) for the RDF relations. Record the applicable ISO 25964-1 and ISO 25964-2 editions for editorial and interoperability decisions.

## Label identity

Plain labels suffice for language-tagged strings. [SKOS-XL](https://www.w3.org/TR/skos-reference/#xl) represents a label with its own IRI. Require one literal form on each label. Derive the corresponding preferred, alternate and hidden literals before testing S13 and S14 together. A plain and an XL assertion of the same preferred literal count once.

[Label example](../assets/labels.ttl) annotates the subject `C0011`. For a directional acronym link, declare a specific subproperty of `skosxl:labelRelation`. The generic property is symmetric. Never infer the reverse direction of the specific relation from it.

## Map by intended use

| Source to target | Use | Entailments to test |
|---|---|---|
| `skos:exactMatch` | Interchangeable across a wide range of retrieval tasks | Symmetric, transitive, implies close match |
| `skos:closeMatch` | Similar for documented uses | Symmetric, no transitive expansion |
| `skos:broadMatch` | Target is broader | Inverse of narrow match, implies broader |
| `skos:narrowMatch` | Target is narrower | Inverse of broad match, implies narrower |
| `skos:relatedMatch` | Associated across schemes | Symmetric, implies related |

A match supports retrieval. A decision to merge records requires separate identity evidence. The local crosswalk policy requires different schemes. Validate each endpoint against the declared release, including the intended scheme pair for concepts with multiple memberships. Missing membership evidence leaves a mapping unverified.

## Checks on asserted data

Run these SPARQL 1.1 queries on the combined vocabulary and mapping releases. They expand the named SKOS paths directly. Project custom subproperties first. Record any other inference used. Each result is a violation under the stated rule.

- [S27](../assets/s27.rq) checks `skos:related` against `skos:broaderTransitive`, including inverse, mapping and transitive paths.
- [S46](../assets/s46.rq) follows symmetric and transitive exact matches. Check for a conflicting broad or related match. The inverse of narrow match supplies a broad match.
- [Self-links](../assets/self-related.rq) and [shared schemes](../assets/shared-scheme.rq) enforce local editorial rules. Scope the latter to single-scheme endpoints.
- [Label roles](../assets/s13.rq) checks identical literals across different labeling properties after projection.

Rerun the Stage 3 tests after enrichment. Include a negative search example where a related item may appear as a suggestion but must stay out of the strict result set.
