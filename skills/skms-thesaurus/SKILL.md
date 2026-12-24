---
name: skms-thesaurus
description: >-
  Matures a SKOS taxonomy into an ontologically encoded thesaurus (Stage 4
  of an SKMS) under ISO 25964-1, ISO 25964-2, and W3C SKOS or SKOS-XL by
  encoding equivalence, associative (transverse), and cross-vocabulary
  matching relations. Triggers: "build a thesaurus", "SKOS-XL",
  "associative relations", "related terms", "vocabulary crosswalk",
  "ISO 25964", "exactMatch closeMatch", "SKMS stage 4". Don't use to build
  initial hierarchies (use skms-taxonomy), flat term lists (use
  skms-vocabulary), or formal OWL ontologies (use skms-ontology).
compatibility: >-
  Interactive. No network required. Hands off to skms-ontology when
  installed.
metadata:
  version: "1.0"
---

# skms-thesaurus

Extend a Stage 3 SKOS taxonomy into an ontologically encoded thesaurus under **ISO 25964-1**, **ISO 25964-2**, and **W3C SKOS / SKOS-XL** to resolve ambiguity across branches and interoperate with external vocabularies.

Do not rebuild hierarchy rules here; inherit parent–child structure (`BT`/`NT`) from `skms-taxonomy`. Read `references/thesaurus-validation.md` before choosing SKOS-XL, adding crosswalks, or running validation.

## Inputs

- Stage 3 SKOS taxonomy (`.ttl` or JSON-LD) and any deferred cross-branch links from `skms-taxonomy`.
- Optional list of external vocabularies or enterprise taxonomies to align via ISO 25964-2 crosswalks.
- If no validated Stage 3 taxonomy exists, report the missing hierarchy prerequisite and ask whether to run `skms-taxonomy` (if installed) first.

## Process

1. **Lock thesaurus design decisions.** Ask the user in one batch to confirm:
   - **Label encoding:** Plain W3C SKOS literals (`skos:prefLabel`, `skos:altLabel`, `skos:hiddenLabel`) or **W3C SKOS-XL** (`skosxl:Label` resources — required when labels need provenance, lifecycle dates, acronym-to-full-form `skosxl:labelRelation` links, or multilingual editorial status).
   - **Associative link discipline:** Explicit criteria for adding `skos:related` (`RT`) edges so cross-branch links represent high-signal conceptual association rather than generic co-occurrence.
   - **Search recall labels:** Whether to encode common misspellings or legacy codes in `skos:hiddenLabel` (indexed for search/RAG recall, hidden from display).
   - **External crosswalk scope:** Which external `skos:ConceptScheme`s require ISO 25964-2 mapping predicates.
2. **Enrich equivalence relations.** Expand `UF`/`SYN` coverage (`skos:altLabel` or `skosxl:altLabel`) for domain jargon, regional variants, legacy system names, and search-only `skos:hiddenLabel`s. When using SKOS-XL, attach label metadata and `skosxl:labelRelation` (such as abbreviation-of) directly to `skosxl:Label` URIs.
3. **Add associative (transverse) relations.** Link non-hierarchically related concepts across branches with `skos:related` (`RT`) where knowing one concept directly aids retrieval or disambiguation of the other (for example, cause–effect, process–instrument, discipline–object per ISO 25964-1).
4. **Build cross-vocabulary crosswalks (ISO 25964-2).** When aligning external vocabularies, assign the exact SKOS mapping predicate (`skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, `skos:narrowMatch`, or `skos:relatedMatch`) per `references/thesaurus-validation.md`, and record mapping provenance.
5. **Run the semantic validation gate.** Extend the Stage 3 SPARQL `.rq` suite with the following semantic checks from `references/thesaurus-validation.md`. Pair each with valid and violating fixtures:
   - **No hierarchical–associative clash (SKOS S27):** Zero concept pairs linked by both `skos:broader+` and `skos:related` in either direction.
   - **No self-related concepts:** Zero concepts have `skos:related` pointing to themselves.
   - **Mapping disjointness (SKOS S46):** Zero concept pairs carry both `skos:exactMatch` and `skos:broadMatch`, `skos:narrowMatch`, or `skos:relatedMatch`.
   - **Cross-scheme boundary:** Mapping predicates (`*Match`) connect only concepts in different `skos:ConceptScheme`s; internal links use `broader`/`narrower`/`related`.
   - **Label & RDF validity:** Unique `prefLabel` per language (SKOS S14), valid SKOS-XL literal forms (when enabled), and zero RDF syntax errors.
   - Commit the gate and tests to the target repo’s CI or `verify`. Require artifacts and valid fixtures to pass. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate with extended `.rq` suite and red/green fixtures.
- W3C SKOS or SKOS-XL thesaurus file (`.ttl` or JSON-LD) extending the Stage 3 taxonomy.
- Crosswalk mapping table (source URI, predicate, target URI, rationale) when external vocabularies are aligned.
- Gate results.
- Handoff: when formal classes, properties, and logical reasoning are required next, hand off to `skms-ontology` (if installed).

Done when the committed gate and tests pass in CI or `verify` and the thesaurus and requested crosswalks are written.
