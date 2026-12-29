---
name: skms-thesaurus
description: Builds SKOS associations, advanced labels, mappings and search expansion.
compatibility: Example checks use SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-thesaurus

Apply `skms-pipeline` build rules to reviewed schemes, including flat ones.

1. Investigate missed searches, cross-references and exchange needs. Confirm associations with users. Route ordinary labels to `skms-vocabulary` and hierarchy to `skms-taxonomy`.
2. Use SKOS. Add [SKOS-XL](assets/labels.ttl) for label metadata or relationships. Require one literal form per declared or referenced label. Project plain labels before rerunning vocabulary checks.
3. Approve [mappings](https://www.w3.org/TR/skos-reference/#mapping) by meaning, endpoints, direction and scheme versions. Record rationale. Recheck changes. Require separate merge evidence.
4. Reject asserted [self-associations](assets/self-related.rq) and [same-scheme mappings](assets/shared-scheme.rq) within selected scheme pairs. Test [S27](assets/s27.rq) and [S46](assets/s46.rq) on combined releases, including inverse links and transitive exact matches. Never chain close matches.
5. Separate suggestions from strict results. Expand only along agreed paths. Compare precision and recall on identical held-out queries, corpus and judgments when retrieval changes.
