---
name: skms-taxonomy
description: Builds SKOS taxonomies and tests hierarchy coverage in SKMS stage 3.
compatibility: Requires RDF parsing and SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-taxonomy

Apply `skms-pipeline` build rules.

1. Set facet scope, depth, granularity, parent limits and expansion policy. Keep flat schemes where hierarchy adds no retrieval value.
2. Place or explicitly exclude each active ID. Declare membership, parentless tops and direct `skos:broader` links. Justify generic, partitive and instance edges per [ISO 25964-1](https://www.iso.org/standard/53657.html). Resolve borderline classifications with editors.
3. Combine the [hierarchy](assets/hierarchy.ttl) with the active registry using explicit concept and scheme types. Isolate scheme-specific parent graphs. Project custom relations to [SKOS](https://www.w3.org/TR/skos-reference/#semantic-relations). Require zero [missing schemes](assets/missing-scheme.rq), [cross-scheme edges](assets/cross-scheme.rq), [orphans](assets/orphans.rq), [cycles](assets/cycles.rq), [S14 conflicts](assets/s14.rq) and, for trees, [multiple parents](assets/parents.rq).
4. Check longest depth from level-one roots, registry parity and Turtle/JSON-LD isomorphism. Refresh affected bindings.
