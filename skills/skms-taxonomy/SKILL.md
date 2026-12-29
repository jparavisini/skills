---
name: skms-taxonomy
description: Builds SKMS taxonomies and checks coverage, membership and retrieval paths.
compatibility: SKOS checks require RDF parsing and SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-taxonomy

Apply `skms-pipeline` build rules to approved concepts.

1. Identify independent facets. Check domain coverage against user tasks and representative records. Return gaps to `skms-vocabulary`. Stop with a flat scheme if hierarchy adds no value.
2. Agree on granularity, root inclusion and descendant retrieval. Prefer kind-of links. Justify whole–part links, instance links and multiple parents. Distinguish multiple parents from multiple tags per record.
3. Place or explicitly exclude each active ID. Combine each [hierarchy](assets/hierarchy.ttl) with its approved scheme. Verify active endpoints and parentless tops. Test the [SKOS](https://www.w3.org/TR/skos-reference/#semantic-relations) paths consumers traverse.
4. Require zero [missing schemes](assets/missing-scheme.rq), [cross-scheme edges](assets/cross-scheme.rq), [orphans](assets/orphans.rq) and [cycles](assets/cycles.rq). Check [multiple parents](assets/parents.rq) under single-parent rules. Test depth limits on the longest path.
