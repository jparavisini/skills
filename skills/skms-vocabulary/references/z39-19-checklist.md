# ANSI/NISO Z39.19 Term Checklist and SKOS Mapping

## Term-Form Rules (ANSI/NISO Z39.19-2005 R2010)

- **One concept per entry:** Split multi-concept strings (such as `"billing and invoicing"` -> `"billing"`, `"invoicing"`) unless the compound is an indivisible domain term.
- **Count vs. mass nouns:** Use plural for countable entities (`invoices`, `sensors`) and singular for uncountable substances, processes, properties, and unique entities (`electricity`, `encryption`, `reliability`). Override only if the user sets a uniform singular policy for API/schema ergonomics.
- **Acronyms and initialisms:** Prefer the full form unless the acronym is universally more recognized in the domain (such as `PDF`, `DNA`); always record the alternate form as `UF` (`skos:altLabel`).
- **Homographs:** Append a lowercase parenthetical qualifier naming the broader context (for example, `seal (animal)` vs. `seal (fastener)`). Never leave bare homographs in the same scheme.
- **Non-circular definitions:** State what the concept is and how it differs from sibling concepts without reusing the term or its morphological root as the explanation.

## ANSI/NISO Z39.19 to W3C SKOS Mapping

| ANSI/NISO Z39.19 indicator | Meaning | CSV/YAML column | W3C SKOS predicate |
|---|---|---|---|
| Preferred term | Authorized descriptor | `pref_label` | `skos:prefLabel` |
| `UF` (Use For) | Non-preferred synonym or acronym | `alt_labels` | `skos:altLabel` |
| `USE` | Pointer from non-preferred to preferred term | *(resolved to `pref_label`)* | *(inverse lookup via `skos:altLabel`)* |
| `DEF` | Operational definition | `definition` | `skos:definition` |
| `SN` (Scope Note) | Usage boundary or inclusion/exclusion note | `scope_note` | `skos:scopeNote` |
| Persistent identifier | Immutable concept key | `concept_id` | Subject URI (`<base>/C0001`) |

## Starter SKOS Concept Record (Turtle)

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix vocab: <https://example.org/vocab/> .

vocab:C0001 a skos:Concept ;
    skos:prefLabel "Mission to Planet Earth"@en ;
    skos:altLabel "MTPE"@en ;
    skos:definition "A space and ground measurement program studying global environmental change."@en ;
    skos:scopeNote "Use for program-level assets; tag specific instruments separately."@en .
```

## Validation Gate Checks

1. **ID uniqueness:** `count(distinct concept_id) == count(concepts)`.
2. **Unique preferred label per language:** No two concepts share the same lowercase-normalized `prefLabel` in a language (SKOS integrity condition S14).
3. **Label disjointness:** No concept uses the same string as both `prefLabel` and `altLabel`, and no `altLabel` duplicates another concept's `prefLabel` without explicit disambiguation.
4. **Definition completeness:** 100% of active concepts have a non-empty, non-circular `definition`.
5. **No unsplit compound buckets:** Zero preferred labels contain `"misc"`, `"other"`, or `"and/or"` catch-alls unless documented in a `scopeNote`.
