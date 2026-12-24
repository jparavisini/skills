---
name: skms-ontology
description: >-
  Designs a formal domain ontology (Stage 5 of an SKMS) in W3C RDFS or
  OWL 2 over a validated controlled vocabulary, metadata standard,
  taxonomy, and thesaurus, defining classes, properties, logical axioms,
  and open-ontology reuse traced to competency questions. Triggers:
  "design an ontology", "OWL ontology", "RDFS schema", "classes and
  properties", "semantic reasoning", "competency questions", "SKMS stage
  5". Don't use for vocabularies (use skms-vocabulary), taxonomies (use
  skms-taxonomy), thesauri (use skms-thesaurus), or assembling/querying
  the RDF graph (use skms-graph).
compatibility: >-
  Interactive. No network required. Hands off to skms-graph when installed.
metadata:
  version: "1.0"
---

# skms-ontology

Design a formal domain ontology in **W3C RDFS** or **W3C OWL 2** over the Stage 1–4 vocabulary, metadata, taxonomy, and thesaurus foundation so machines can execute formal semantic reasoning and disambiguate direct and indirect relations.

Read `references/owl-modeling-guide.md` before choosing an OWL 2 profile, bridging SKOS concepts, or placing rules in OWL vs. SHACL.

## Inputs

- Validated Stage 1–4 artifacts (controlled vocabulary, metadata standard, SKOS taxonomy, SKOS/SKOS-XL thesaurus).
- Target domain use cases and candidate reasoning/retrieval questions.
- **Prerequisite gate:** If Stage 1–4 artifacts are absent or contain uncleaned, undefined vocabularies, stop and state why formal axioms fail over noisy vocabularies; ask whether to build the missing prerequisite stage first or record an explicit waiver.

## Process

1. **Elicit competency questions.** Ask the user in one batch for 5–10 concrete natural-language questions the ontology and downstream knowledge graph must answer (for example, *"Which components depend on a vendor subject to regulation X?"*), plus the reasoning need (simple subclass/subproperty inference vs. full logical classification).
2. **Choose profile and SKOS bridge.** Using `references/owl-modeling-guide.md`, confirm with the user:
   - **Reasoning profile:** Weakest profile that answers the competency questions (`RDFS`, `OWL 2 RL`, `OWL 2 QL`, `OWL 2 EL`, or `OWL 2 DL`).
   - **SKOS-to-OWL bridge:** Keep controlled subject/category terms as `skos:Concept` instances linked via an object property (default — preserves Stage 3–4 agility), and promote only stable structural entity types to `owl:Class`.
   - **Open-world vs. closed-world split:** Put inference and classification axioms in OWL (`rdfs:subClassOf`, `owl:inverseOf`, `owl:TransitiveProperty`, `owl:disjointWith`); defer cardinality and required-field data validation to W3C SHACL (`skms-graph`).
3. **Reuse published open ontologies first.** Map domain entities and properties to established standards (such as `DCTERMS`, `PROV-O`, `FOAF`, `Schema.org`, `Time Ontology`, or domain-specific W3C/ISO ontologies) before minting new IRIs. Document every reused prefix and every locally minted term.
4. **Model classes, properties, and axioms.** Write the ontology in W3C Turtle (`.ttl`) with:
   - Ontology header (`owl:Ontology`, `owl:versionIRI`, `dcterms:title`, `dcterms:description`, `owl:imports`).
   - `owl:Class` hierarchy, `owl:disjointWith` boundaries, `owl:ObjectProperty` (with `owl:inverseOf`, `owl:TransitiveProperty`, or `owl:SymmetricProperty` only where justified by competency questions), and `owl:DatatypeProperty`.
   - Prefer `rdfs:label` and `rdfs:comment` on every minted class and property; avoid over-constraining `rdfs:domain` / `rdfs:range` when a property applies across multiple classes (use local restrictions or SHACL instead).
5. **Run the consistency and traceability gate.** Automate RDF/OWL syntax and consistency checks per `references/owl-modeling-guide.md`. Test the ontology and valid fixtures. Run a compatible reasoner (e.g., `ROBOT reason`) when available and assert rejection of an inconsistent fixture. Otherwise test saved SPARQL contradiction checks with negative fixtures and report reasoning gaps.
   - **Logical consistency:** Zero unsatisfiable classes (`owl:Nothing` equivalence) and zero domain/range contradictions.
   - **Competency-question coverage:** Every competency question maps to explicit classes and properties in the ontology; zero unused classes or properties without a linked question or standard requirement.
   - **Rule placement:** Zero closed-world validation rules disguised as OWL cardinality axioms unless genuine inference is intended.
   - **Valid RDF/OWL:** Parses with zero syntax errors.
   - Commit the gate and tests to the target repo’s CI or `verify`. Require artifacts and valid fixtures to pass. Assert the expected violation for each invalid fixture.

## Output

- Committed CI or `verify` gate with syntax and consistency checks, fixtures, and reasoning coverage.
- Formal ontology file (`.ttl`) with header metadata, reused prefixes, classes, properties, axioms, and labels/comments.
- Competency-question traceability matrix (question -> classes/properties/inferred relations).
- Deferred closed-world constraints list for SHACL in Stage 6.
- Gate results.
- Handoff: hand off the ontology and deferred SHACL constraints to `skms-graph` (if installed).

Done when the committed gate and tests pass in CI or `verify` and every competency question is traced.
