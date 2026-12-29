---
name: skms-ontology
description: >-
  Designs a formal domain ontology (Stage 5 of an SKMS) in W3C RDFS or
  OWL 2 with classes, properties, test individuals and expected inferences
  traced to competency questions. Triggers:
  "design an ontology", "OWL ontology", "RDFS schema", "classes and
  properties", "semantic reasoning", "competency questions", "SKMS stage
  5". Don't use for vocabularies (use skms-vocabulary), taxonomies (use
  skms-taxonomy), thesauri (use skms-thesaurus), or assembling/querying
  the RDF graph (use skms-graph).
compatibility: >-
  Builds require Git, an RDF parser and a reasoner supporting the selected regime. Cache imported ontologies for offline checks.
metadata:
  version: "1.1"
---

# skms-ontology

Design the smallest formal schema that answers the project's competency questions. Read [the modeling guide](references/owl-modeling-guide.md) before selecting a language or introducing axioms.

## Inputs

Inspect the project record, relevant registry and schema releases, approved mappings and sample facts. Identify missing dependencies and their effects. Backfill required facts or obtain a validated substitute. Document any optional waiver, compensating test, owner and expiry. A thesaurus is optional for questions that need no lexical or associative expansion.

## Process

1. **Specify answers.** Reuse the decision questions. If absent, ask for concrete questions and examples in one batch. For each ID record parameters, reference date, expected answer, a forbidden answer and when an empty result is valid. Identify which facts must be asserted and which must follow by inference.
2. **Select the regime.** Choose RDFS or an OWL 2 profile by required entailments and available engines. Record vocabulary versions, namespace policy, ontology IRI, version, title, description, steward, rights and import policy. Reuse existing terms where their semantics match. Pin imports and test the resolved closure. Document every local extension.
3. **Model the schema (TBox).** Classify each candidate as a controlled value, instance, class or property. Retain concept IDs. Define labels and comments for local classes and properties. For RDFS use classes, properties, subclass and subproperty links, and justified domains and ranges. For OWL declare object and datatype properties separately. Add disjointness, inverses, symmetry, transitivity or restrictions only when required and allowed by the profile.
4. **Build test facts (ABox).** Cover each class, property and rule. Include one minimally different counterexample per question. Test a repeated event after an actor or policy changes if history matters. Write SHACL constraints for required fields and business rules. Validate sample records before handing them to graph ingestion.
5. **Verify.** Parse RDF, check profile conformance, test expected and forbidden inferences, and run a compatible reasoner. For OWL test ontology consistency and named-class satisfiability separately. Verify an inconsistent fixture fails. Report any missing reasoning capability as unverified. A partial SPARQL check cannot certify an untested entailment.
6. **Trace and commit.** Map every question to its terms, sample facts, inference settings, constraints and expected answers. Justify any unused terms by an external requirement. Commit the gates and valid and invalid fixtures to the target repo's CI or `verify`.

## Output

- Versioned schema, reuse decisions, resolved imports, test facts, shapes, question matrix and reasoning results.
- Committed tests and their outcomes. Supply these artifacts to `skms-graph` when installed and continuing.

Complete when the selected profile and required gates pass and each question has a tested path.
