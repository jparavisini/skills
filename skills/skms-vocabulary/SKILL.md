---
name: skms-vocabulary
description: Discovers terms, reconciles meanings and manages controlled vocabulary IDs and labels.
compatibility: Requires checks for the registry format.
metadata:
  version: "1.1"
---

# skms-vocabulary

Apply `skms-pipeline` build rules and [ANSI/NISO Z39.19](https://www.niso.org/publications/ansiniso-z3919-2005-r2010) for monolingual selection.

1. Start with a tagging or search task. Inspect any registry. Help users find terms and variants across code, schemas, forms, wikis, knowledge bases, slides, marketing, tickets and search logs. Ask whose language is missing. Consult domain experts and published vocabularies. Stop when examples are covered and sampling reveals no further relevant distinctions. Flag gaps.
2. Preserve wording, context, source and language. Normalize for candidate matching. Merge only equivalent meanings. Qualify homographs. Log source-to-ID mappings, exclusions and deferrals with reviewer, date and rationale. Withhold unresolved senses.
3. Record ID, scheme, status and a sourced definition distinguishing each concept. Add scope notes for ambiguous boundaries and examples for difficult choices. Use alternative labels for synonyms and hidden labels for search-only forms.
4. Check [SKOS](https://www.w3.org/TR/skos-reference/#labels) [S13](assets/s13.rq) and [S14](assets/s14.rq). Require one preferred label per mandatory language (BCP 47). Resolve normalized preferred-label collisions with preferred or alternative labels per scheme and language.
5. Keep IDs through renames and retirement. Link merges to active survivors. Reassign records after splits. Reject duplicate keys, ID reuse, deletion and replacement cycles.

The [registry](assets/registry.ttl) treats approved concepts as active unless deprecated.
