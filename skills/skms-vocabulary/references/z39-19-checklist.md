# Term decisions and integrity checks

Use [ANSI/NISO Z39.19](https://www.niso.org/publications/ansiniso-z3919-2005-r2010) for monolingual term selection. Record multilingual decisions separately. Apply [SKOS labeling conditions](https://www.w3.org/TR/skos-reference/#labels) to the RDF view of each release.

## Editorial defaults

- Use plural count nouns and singular mass nouns, processes and properties unless the domain uses another documented convention.
- Prefer a spelled-out label unless the abbreviation is the established term. Preserve the other form as a search entry. Qualify homographs such as “seal (animal)” and “seal (fastener)”.
- Record preferred terms with `skos:prefLabel`, UF (use for) forms with `skos:altLabel`, and search-only misspellings with `skos:hiddenLabel`. Resolve USE by looking up the concept and its preferred label in the selected language.
- Write `skos:definition` and, where needed, `skos:scopeNote`. Explain catch-all labels explicitly. Keep the source phrase even after a spelling correction.

## Automated checks

| Rule | Test |
|---|---|
| SKOS S13 | On the same resource, reject an identical RDF literal used in two of the preferred, alternate and hidden roles. Preserve language tags. |
| SKOS S14 | At most one distinct preferred label per resource per language tag. Two English labels on one resource fail. One English and one French label pass. |
| Local language policy | Require a tagged preferred label in each mandatory language. Validate tags and require a nonblank definition for every active concept. |
| Local collision policy | Compare normalized labels within each scheme and language. Reject duplicate preferred forms and unresolved preferred/alternate collisions. A shared string across schemes alone violates neither S13 nor S14. |
| Identity | Check unique keys before RDF parsing collapses duplicate statements. Reject ID reuse or silent removal. Each replacement must resolve to a distinct active concept. Reject cycles. |

## Example

[Registry](../assets/registry.ttl) separates the subject, document type and publication status schemes. For the source phrase “container scheduling”, compare the surrounding record to the definition of `C0011`. A scheduler can be only one component of orchestration. Defer the candidate if the source does not establish equivalence.

Keep editorial evidence alongside the RDF. For example, a source key, observed phrase, locale, decision, chosen ID, definition source, reviewer and decision date let a second editor reproduce a merge.
