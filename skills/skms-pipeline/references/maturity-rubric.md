# SKMS Maturity Rubric

## Stage Exit Criteria and Failure Modes

| Stage | Sibling skill | Governing standards | Exit artifact | Failure mode when skipped |
|---|---|---|---|---|
| 1. Controlled Vocabulary | `skms-vocabulary` | ANSI/NISO Z39.19; W3C SKOS labels | Canonical term registry with stable IDs, `prefLabel`, `altLabel`/`UF`, and `definition` | Duplicate concepts, unresolved acronyms, and synonym drift corrupt every downstream schema and graph. |
| 2. Metadata Standard | `skms-metadata` | Dublin Core (`DCTERMS`); W3C PROV-O; JSON Schema or SHACL | Typed element spec (structural, descriptive, administrative) with controlled-value bindings and machine validation | Assets lack consistent "aboutness", entity-value reconciliation breaks, and vocabulary gaps stay hidden. |
| 3. Taxonomy | `skms-taxonomy` | ANSI/NISO Z39.19; ISO 25964-1; W3C SKOS | Acyclic SKOS hierarchy (`ConceptScheme`, `broader`/`narrower`, `topConceptOf`) plus intake governance | Flat tag lists fail classification, ML feature extraction, navigation, and structured browsing; spreadsheet hierarchies drift and allow cycles. |
| 4. Thesaurus | `skms-thesaurus` | ISO 25964-1; ISO 25964-2; W3C SKOS / SKOS-XL | SKOS/SKOS-XL thesaurus with equivalence, associative (`related`), and cross-vocabulary match predicates | Ambiguous cross-branch concepts stay unlinked; search and RAG miss recall across synonyms and adjacent concepts. |
| 5. Ontology | `skms-ontology` | W3C RDFS; W3C OWL 2 | Consistent formal ontology (classes, properties, axioms) traced to competency questions | Reasoning fails or derives false inferences when formal axioms sit over uncleaned vocabularies or ambiguous labels. |
| 6. Knowledge Graph | `skms-graph` | W3C RDF 1.1; W3C SHACL; W3C SPARQL 1.1 | Layered RDF graph (named graphs), passing SHACL shapes, SPARQL competency queries, and visualization views | Unlayered graphs cannot isolate broken logic from bad instance data and cannot prove governance or ROI to stakeholders. |

## When to Stop Early

Stop at an intermediate stage instead of forcing Stage 6 when the target use case is already satisfied:

- **Stop at Stage 2** when the goal is consistent database/CMS tagging, document metadata filtering, or hybrid RAG pre-filtering with flat allowable values.
- **Stop at Stage 3** when the goal is faceted navigation, hierarchical classification, or structured content tagging without cross-branch associative links.
- **Stop at Stage 4** when the goal is enterprise search recall, multilingual synonym expansion, RAG query expansion, or cross-system vocabulary crosswalks without formal class reasoning.
- **Continue to Stage 5–6** when the goal requires formal logical reasoning, multi-entity relational constraints, cross-domain inference, or SPARQL-grounded GraphRAG.

## Secondary ROI Metrics

Because SKMS returns are often indirect, anchor program value to measurable downstream indicators before building:

- **Information retrieval:** top-k precision/recall, zero-result query rate, facet adoption rate.
- **RAG and LLM grounding:** answer groundedness/faithfulness score, hallucinated-entity rate, chunk retrieval recall after synonym/hierarchy expansion.
- **Entity and data operations:** duplicate-entity rate, metadata schema validation pass rate, time to onboard a new content source or domain concept.

## Continuous Data-Prep Loop

Map an owner and cadence to all six steps after reaching the target stage:

1. **Prepare + Clean:** deduplicate new candidate terms and raw records.
2. **Reconcile, model, coverage:** align new entities against existing URIs, schemas, and hierarchy slots; measure uncovered terms.
3. **Ingest:** load validated records into the store or repository.
4. **Analyze, correct, enrich:** run validation gates (SKOS/SHACL/reasoner) and fix violations.
5. **Reuse content:** publish updated vocabularies, endpoints, or RAG indexes to consumers.
6. **Report + measure:** track KPI deltas against baseline and feed gaps back into step 1.
