---
name: disambiguate
description: >-
  Rewrites text loaded into an LLM's context (a skill, CLAUDE.md, AGENTS.md,
  a rules or memory file, a prompt, a spec, a doc) so each sentence is
  necessary, singular, unambiguous, and verifiable, replacing custom
  explanations with canonical terms and stating local deltas explicitly.
  Returns the rewritten text, word counts, a glossary of canonical anchors
  and local deltas, and questions only where the text is ambiguous or
  underspecified. Use when writing or reviewing anything loaded into an
  LLM's context.
compatibility: >-
  Needs wc. No network. In a non-interactive run it cannot ask questions,
  so it reports them and leaves those passages unchanged.
metadata:
  version: "1.5"
---

# disambiguate

Apply the requirement-quality characteristics of ISO/IEC/IEEE 29148 to text loaded into an LLM's context so instructions invoke canonical concepts by name and state only what overrides the LLM's default behavior.

## Inputs

- The target: one or more files, or text passed in the conversation. Write conversation text to a scratch file first. With no target given, ask once.
- The reference files that set existing terms: the repo's `CLAUDE.md` or `AGENTS.md`, and the files the target links to.

## Process

1. **Measure.** Record `wc -w` for each target file.
2. **Read the whole target** before rewriting any sentence. List each concept the target names or describes, and the term the target uses for each.
3. **Necessary.** Keep only sentences that steer or override the LLM's default behavior: constraints, thresholds, house conventions, and canonical anchors. Delete general knowledge, restatements, motivation, preambles, summaries, and change history.
4. **Canonicalize.** Replace each custom explanation of a published standard, protocol, algorithm, or named pattern with its canonical name. Cite the source. Delete the re-explanation. Keep only parameters or deviations from the published definition.
5. **Singular.** Split each sentence that gives two instructions.
6. **Unambiguous.** Give each concept one term. Replace synonyms everywhere except inside a passage that step 8 turns into a question; leave that passage verbatim until the question is answered. When a published source defines a term for the concept, use that term and cite the source. When a local concept uses a term whose published meaning differs from the target's meaning, rename the local concept to a domain-specific term or state the exact delta from the published meaning once. Replace each vague pronoun ("this", "it", "that") with its noun.
7. **Verifiable.** Find words that set no testable condition: subjective words ("appropriate", "properly", "clean", "relevant"), loopholes ("if possible", "as needed", "try to", "ideally", "usually"), open endings ("etc.", "and so on"), and comparatives with no baseline ("better", "simpler"). Replace each with a threshold, an example, or a check. Delete every intensifier ("very", "carefully", "really") and every capitalized emphasis word ("IMPORTANT", "MUST").
8. **Sort what remains.** When the surrounding text or a reference file states which reading is meant, rewrite to that reading. Make a question of each passage that is ambiguous (two readings conflict), underspecified (a fact is missing), or whose rule contradicts the published meaning of its own term. Never pick a reading in silence.
9. **Ask.** Ask all questions in one batch. Each question quotes the passage, names the readings, and puts the recommended reading first. In a non-interactive run, skip this step and leave the questioned passages unchanged.
10. **Write.** Rewrite the target files in place, or return conversation text in a fenced block. A rewrite changes what the LLM does only through an answered question.
11. **Check.** Record `wc -w` for each rewritten file. Re-scan the rewritten file for unverifiable wording (step 7), unreplaced explanations of published concepts (step 4), or unexplained collisions with published meanings (step 6). If any findings remain, run steps 3 to 7 once more, then stop.

## Output

Per file:

- Words before and after, or "no change" for a file that needed no rewrite.
- The glossary, split into:
  - **Canonical anchors:** each published term or standard invoked, its one-line definition, and its source.
  - **Local deltas:** each project-specific term or override of a published term, and its one-line definition.
- The questions and the answers applied, or the open questions in a non-interactive run.

Done when every file is rewritten or reported as "no change", and every question is answered or reported.
