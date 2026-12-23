# SKMS Vendor-Agnostic Stack Matrix

## Tooling by Maturity Tier

| Layer | Tier 0: Bootstrap (Stages 1–2 only) | Tier 1: Git-native W3C/RDF (Engineer-led, $0 infra) | Tier 2: Open-source Workbench (SME + Engineer) | Tier 3: Enterprise Semantic Middleware (Multi-domain governance) |
|---|---|---|---|---|
| **Canonical format** | CSV, YAML, JSON Schema | W3C Turtle (`.ttl`), JSON-LD | W3C Turtle, JSON-LD, RDF/XML | W3C RDF/SKOS/OWL/SHACL managed graphs |
| **Stage 1–2 (Vocab & Metadata)** | Git-versioned CSV/YAML + JSON Schema / SQL lookup tables | SKOS `.ttl` + JSON Schema or SHACL | VocBench 3 (term workflows) + SHACL | Graphwise (PoolParty), TopQuadrant TopBraid EDG, Progress Semaphore |
| **Stage 3–4 (Taxonomy & Thesaurus)** | *Not permitted at scale — graduate to Tier 1+* | SKOS / SKOS-XL in `.ttl` + PR review | VocBench 3 (authoring) + Skosmos (browsing/API) | Graphwise (PoolParty), TopQuadrant TopBraid EDG, Progress Semaphore |
| **Stage 5 (Ontology)** | *Not applicable* | RDFS / OWL 2 in `.ttl` + `ROBOT` | Protégé + HermiT / ELK / Pellet reasoners | TopQuadrant TopBraid EDG, Graphwise, Stardog |
| **Stage 6 (Knowledge Graph)** | *Not applicable* | Embedded `Oxigraph` or `rdflib` | Apache Jena Fuseki, Oxigraph Server, Virtuoso Open Source, QLever | Graphwise (GraphDB), Stardog, TopQuadrant TopBraid EDG, AllegroGraph |
| **Automated validation (CI)** | `ajv` / `jsonschema` + CSV linter | `riot` (Jena), `pySHACL`, `qSKOS`, `ROBOT` | Same CI tools + workbench integrity checks | Built-in validation matrices + SHACL rule engines |

## Stage-to-Standard Mapping

- **Stage 1 (Controlled Vocabulary):** ANSI/NISO Z39.19 (`DEF`, `UF`, `USE`, `RT`); serialize as CSV/YAML in Tier 0 or `skos:prefLabel` / `skos:altLabel` / `skos:definition` in Tier 1+.
- **Stage 2 (Metadata Standard):** Dublin Core (`DCTERMS`), W3C `PROV-O`; validate with JSON Schema (JSON/API stacks) or W3C SHACL (RDF stacks).
- **Stage 3 (Taxonomy):** ANSI/NISO Z39.19, ISO 25964-1, W3C SKOS (`skos:ConceptScheme`, `skos:broader`, `skos:narrower`, `skos:hasTopConcept`).
- **Stage 4 (Thesaurus):** ISO 25964-1, ISO 25964-2, W3C SKOS / SKOS-XL (`skos:related`, `skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, `skos:narrowMatch`, `skos:relatedMatch`).
- **Stage 5 (Ontology):** W3C RDFS, W3C OWL 2 (choose the weakest sufficient profile: RDFS -> OWL 2 EL/QL/RL -> OWL 2 DL).
- **Stage 6 (Knowledge Graph):** W3C RDF 1.1 (named graphs for layer isolation), W3C SHACL (closed-world constraint checks), W3C SPARQL 1.1 (query and federation).

## Paradigm Boundaries

### Spreadsheets vs. Semantic Tooling
- **Allowed:** Initial term harvesting, SME definition workshops, and Stage 1–2 review tables under 300 terms.
- **Stop trigger:** Moving to Stage 3 hierarchy maintenance, polyhierarchy, multilingual labels, or multi-team edits. Spreadsheets lack persistent URIs, machine-readable SKOS semantics, and automated checks for recursive loops or relationship clashes.

### W3C RDF Triplestores vs. Relational DBs vs. Labeled Property Graphs
- **Relational DB (such as PostgreSQL):** Fits Stage 1–2 controlled lookup tables and metadata schemas. Hits maintenance friction on polyhierarchy, recursive transitive closure, ISO 25964-2 crosswalks, and OWL inference.
- **W3C RDF Triplestore (target for Stages 5–6):** Native fit for global URI identity, W3C standards interoperability (SKOS/OWL/SHACL/SPARQL), named-graph layer isolation, and formal reasoning.
- **Labeled Property Graph (such as Neo4j, Memgraph, Kuzu):** Fits high-throughput path analytics and edge-property traversals when formal OWL reasoning and W3C vocabulary federation are not required. If an LPG is already mandated, author the controlled vocabulary, taxonomy, and ontology in standard SKOS/OWL Turtle as the source of truth and project into the LPG via an RDF import bridge (such as Neo4j `n10s` / neosemantics).

## AI and RAG Integration Pattern per Stage

- **Stage 1:** Inject canonical `prefLabel`s and `definition`s into extraction prompts and entity-normalization pipelines.
- **Stage 2:** Index structural and descriptive metadata fields for deterministic pre-filtering in hybrid vector + metadata retrieval.
- **Stage 3–4:** Expand user queries and document tags using `altLabel` synonyms, `narrower` descendants, and `related` terms from SKOS/SKOS-XL.
- **Stage 5–6:** Constrain LLM extraction against SHACL shapes and ground multi-hop answers with deterministic SPARQL queries over named graphs.

## Tier Graduation Triggers

- **Tier 0 -> Tier 1:** Term count exceeds 300, Stage 3 hierarchy begins, or downstream systems need stable URIs and automated CI validation.
- **Tier 1 -> Tier 2:** Non-technical domain editors need a web UI with review workflows, localization across 2+ languages begins, or live SPARQL queries serve applications.
- **Tier 2 -> Tier 3:** Multiple business units share governed vocabularies, regulatory audit/lineage is required, or SLA-backed enterprise support and role-based workflows are mandated.
