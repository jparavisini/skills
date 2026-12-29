---
name: skms-vocabulary
description: Builds a controlled vocabulary, reconciles tags and manages concept IDs in SKMS stage 1.
compatibility: Requires a registry validator.
metadata:
  version: "1.1"
---

# skms-vocabulary

Apply `skms-pipeline` build rules and [ANSI/NISO Z39.19](https://www.niso.org/publications/ansiniso-z3919-2005-r2010) for monolingual selection.

1. Compare normalized keys against the prior [registry](assets/registry.ttl). Log source, context, language, date, reviewer, reason and disposition. Approve, exclude, merge equivalents or defer ambiguities outside the release.
2. Record scheme, ID, status, labels, sourced definition, example and scope per concept. Qualify homographs. Check [SKOS](https://www.w3.org/TR/skos-reference/#labels) S13 and S14. Require one preferred label per mandatory language (BCP 47). Reject duplicate preferred labels and unresolved preferred/alternate collisions after normalization within scheme and language.
3. Preserve IDs on rename and retirement, including retirement without replacement. Link merges to active survivors. Reclassify split assignments. Check unique keys before RDF conversion. Reject ID reuse, deletion and replacement cycles.
