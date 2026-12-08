---
name: generalize
description: >-
  Rewrites a personal or org-specific agent skill or instruction file into a
  portable, public-ready version by stripping personal names, org details,
  private skill references, and machine-specific tooling while preserving the
  core judgment and workflow. Use when publishing an internal skill, porting a
  skill to a public repo, or removing hardcoded personal assumptions from an
  instruction file.
compatibility: >-
  No network required. Uses the destination repo's validator (such as
  skills-ref) when present.
metadata:
  version: "1.0"
---

# generalize

Turn a personal or org-specific skill or instruction file into a portable, public-ready version without diluting its judgment.

## Inputs

- The source: a skill directory or instruction file. With no source given, ask once.
- Optional destination path, when porting to another repo.
- The destination repo's skill list, when porting to a repo, to determine which referenced skills remain available.

## Process

1. **Audit couplings.** Read the source in full and list every assumption tied to one person, org, machine, or harness:
   - **Identity and org:** personal names, company names, team names, internal domains, private repos, ticket prefixes.
   - **Environment and tooling:** hardcoded dotfile managers (such as `chezmoi`), internal environment profiles, OS-only assumptions, single-harness paths when the rule applies across harnesses.
   - **Private references:** skills, scripts, templates, or docs absent from the destination repo and standard public tooling.
   - **Live identifiers:** account IDs, email addresses, internal URLs, workspace slugs.
2. **Decouple each item:**
   - Replace personal and org names with role terms (`the user`, `the team`, `the repo`).
   - Replace hardcoded environment assumptions with inspect-first rules (for example, check whether global config files are managed by a dotfile manager before editing; check both `CLAUDE.md` and `AGENTS.md`).
   - For each private reference: keep references that exist in the destination repo, make optional handoffs conditional (`if installed`), or inline the minimal behavior and drop the dangling reference.
   - Delete live identifiers, or replace them with explicit inputs.
3. **Preserve the core.** Keep every decision rule, layer order, verification check, and output contract intact. Do not soften sharp rules into generic advice.
4. **Tighten.** Apply `disambiguate` and `timeless-docs` to the rewritten text.
5. **Verify.** Search the rewritten file for any remaining personal names, org names, internal profile names, or dangling references. Run the destination repo's validator when present.

## Output

- The generalized file written to the destination, or returned in a fenced block when no destination is given.
- A table of couplings removed: original coupling → replacement or drop reason.
- Any coupling that requires a user decision (such as co-publishing a companion skill).

Done when the generalized file passes verification and zero unresolved couplings remain.
