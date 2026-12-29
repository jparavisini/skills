---
name: skms-thesaurus
description: Builds SKOS and SKOS-XL thesauri, associations and cross-scheme mappings in SKMS stage 4.
compatibility: Requires skms-taxonomy and SPARQL 1.1.
metadata:
  version: "1.1"
---

# skms-thesaurus

Apply `skms-pipeline` build rules to a validated scheme, including flat schemes.

1. Use alternate labels for synonyms and hidden labels for search-only forms. Require one literal form per [XL label](assets/labels.ttl). Project plain labels before checking [S13](assets/s13.rq) and rerunning `skms-taxonomy`.
2. Publish only approved [SKOS mappings](https://www.w3.org/TR/skos-reference/#mapping). Record IDs, schemes, releases, direction, reviewer, date, confidence and rationale. Recheck when either release changes. Require separate merge evidence.
3. Test mixed labels, inverse edges and chains on combined releases. Expand exact matches transitively. Never chain close matches. Reject [S27](assets/s27.rq) and [S46](assets/s46.rq) conflicts, [self-associations](assets/self-related.rq) and [same-scheme mappings](assets/shared-scheme.rq). For multiple memberships verify declared scheme pairs separately.
4. Separate related suggestions from strict results. Compare precision and recall on identical held-out queries before and after expansion.
