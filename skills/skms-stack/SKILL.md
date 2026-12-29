---
name: skms-stack
description: >-
  Selects a vendor-agnostic, W3C/RDF-aligned technology stack (formats,
  authoring tools, storage, and validation CLIs) for building a Semantic
  Knowledge Management System (SKMS), matched to the target stage (1 to 6),
  existing stack, team profile, and scale. Triggers: "SKMS stack",
  "ontology tools", "taxonomy tool", "SKOS editor", "triplestore choice",
  "RDF vs Neo4j", "SHACL validator", "semantic middleware", "move taxonomy
  out of spreadsheets". Don't use to run the staged modeling workflow (use
  skms-pipeline) or to build one stage's artifacts (use skms-vocabulary
  through skms-graph).
compatibility: >-
  Interactive. Recommendations can use local evidence. Capability tests require the selected tools and sample data.
metadata:
  version: "1.1"
---

# skms-stack

Choose a vendor-independent stack for the requested stage. Read [the capability matrix](references/stack-matrix.md) before recommending components.

## Inputs

Inspect the project record, target stage, questions, existing stores and CI. Ask once for unresolved requirements. Cover editing roles, languages, volumes, latency, hosting restrictions, permissions, budget and support.

## Process

1. **Identify required capabilities.** Separate authoring, review, interchange, validation, persistence, reasoning, serving and consumer integration. Mark unused capabilities out of scope. Reuse existing components that meet the tests.
2. **Select the simplest supported configuration.** Use the matrix as a starting point. Flat records may need only tables and a schema validator. Require lossless SKOS publication for a taxonomy. Choose the inference engine by the selected profile. Distinguish RDF storage, SPARQL support, SHACL execution and reasoning. Check versions and plugins individually.
3. **Test the boundaries.** Run a representative round trip with stable IDs, several languages, a retired value and a failing record. Add multiple parents, a bad mapping, inferred triples and a named-graph query for stages that use them. Record the exact evidence, configuration and any unverified capability. Keep CI independent of the editing interface.
4. **Specify consumer behavior.** Identify which fields, queries or exports feed search or RAG. Measure synonym resolution, hierarchy expansion and related suggestions separately. Preserve permissions and source links when projecting data.
5. **Define change triggers.** Set thresholds against the user's workload, such as concurrent editing failures, release time, query latency, recovery time or review backlog. Identify the smallest component change that addresses each breach.

## Output

- Component matrix with selected configuration, justification, an open-source default and an alternative per applicable slot.
- Storage and interchange boundaries, validation commands, tested versions, unresolved risks, cost assumptions and measurable change triggers.
- Hand off to `skms-pipeline` or the requested stage if installed.

Complete when every required capability is covered. Mark the recommendation provisional if a blocking capability lacks evidence.
