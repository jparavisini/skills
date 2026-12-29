---
name: skms-pipeline
description: >-
  Assesses an organization's Semantic Knowledge Management System (SKMS)
  maturity and orchestrates building one across six Library and Information
  Science stages (controlled vocabulary, metadata standard, taxonomy,
  thesaurus, ontology, RDF knowledge graph) inside a continuous data-prep
  and measurement loop. Triggers: "build an SKMS", "semantic knowledge
  management", "knowledge graph roadmap", "where do we start with
  ontologies", "SKMS maturity", "semantic architecture plan", "staged
  knowledge graph". Don't use to pick tools alone (use skms-stack) or to execute
  one specific stage directly (use skms-vocabulary, skms-metadata,
  skms-taxonomy, skms-thesaurus, skms-ontology, or skms-graph).
compatibility: >-
  Interactive. Builds require a target repo, Git and validators for the selected stages. Sibling skills are optional.
metadata:
  version: "1.1"
---

# skms-pipeline

Build a Semantic Knowledge Management System (SKMS) in six stages. Reuse validated work. Stop at the earliest stage that meets the acceptance criteria.

Read [the maturity rubric](references/maturity-rubric.md) before scoring or selecting a target.

## Inputs

Inspect the supplied domain records, vocabulary releases, profiles, graphs, tests, repo instructions and CI. Ask once for unresolved decisions. Reuse the same project record across handoffs.

## Process

1. **Define success before modeling.** Record the audience, decision, scope, exclusions, steward and approval authority. Capture concrete competency questions in the user's language. For each, record an example record that belongs in the answer, one that must be excluded, and why. Give each question a stable ID. Set a baseline, target, evaluation set, measurement date and owner for each use-case metric.
2. **Assess the dependencies.** Score each stage using the rubric. Inspect every artifact the target consumes, including earlier metadata constraints and registry versions. Record evidence and failed checks. Confirm the target and distinguish a roadmap from an implementation.
3. **Resolve gaps.** Explain the failure mode for each missing dependency. Offer backfill or an explicit waiver for optional work. A waiver records scope, owner, rationale, compensating check and expiry. An input read by a later gate needs a validated substitute. A waived stage is never scored as passed. Stop at a missing required input and identify what would unblock it.
4. **Preflight the build.** Record the target repo, existing verification command, identifier policy, supported languages, formats, graph names, validator versions and inference settings. For unresolved tooling decisions, use `skms-stack` if installed or compare the options against the required tests. Use cached dependencies for offline validation. Report unavailable checks as unverified.
5. **Execute in order.** Run the applicable skills from the first unresolved dependency through the target. Use `skms-vocabulary` → `skms-metadata` → `skms-taxonomy` → `skms-thesaurus` → `skms-ontology` → `skms-graph` when installed. If a skill is unavailable, use the rubric to agree on its inputs, artifacts and gate before proceeding manually.
   - Pass the project record, versioned artifacts, open decisions and test results to each stage. Collect only missing inputs. Trace fields, concepts, axioms and queries to question IDs.
   - Commit each stage's executable gate, valid fixtures and expected failures to the target repo's CI or `verify`. Run all applicable gates before advancing. Keep tests independent of the authoring system.
   - On failure, fix the earliest responsible artifact. Regenerate affected projections, rerun dependent gates and record the results. Preserve identifiers and decisions through revisions.
6. **Close the loop.** Assign owners and cadence to preparation, reconciliation, ingestion, validation, publication and measurement. Specify who acts on missed targets and how to restore the last accepted release.

## Output

- Maturity scorecard with evidence, project record, target, tooling, dependency gaps and approved waivers.
- Ordered, versioned stage artifacts with committed gates, positive and negative results and unresolved checks.
- Maintenance plan with baseline, targets, owners and review dates.

A roadmap ends with the assessment and plan. A build is complete when the target and every required gate pass and the maintenance plan is recorded.
