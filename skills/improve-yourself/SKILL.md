---
name: improve-yourself
description: >-
  Reviews the current session for agent problems (user corrections, needless
  blocking, confusion, manual steps, permission prompts and denials, mistakes)
  and produces a list of them, each with quoted evidence and the rule or skill
  step that caused it, then hands the list to tune-agent-setup to turn into
  setup changes. Use at the end of a session, or when the user wants the agent
  to learn from what went wrong. Triggers: "improve yourself",
  "/improve-yourself", "what did you get wrong", "review this session",
  "session retro", "learn from this session", "how can you do better". Don't
  use when the user already has a list of problems (use tune-agent-setup
  directly).
compatibility: >-
  Needs the current session in context. Interactive (not headless/CI
  compatible).
metadata:
  version: "1.2"
---

# improve-yourself

## 1. Find the problems

Review the whole session, including any summary of earlier context. List each moment where:

- The user corrected you.
- You asked the user or waited for the user on a decision or action that no instruction file (`CLAUDE.md`, `AGENTS.md`, or rules file) reserves for the user.
- The user asked about your output, or restated it to check what it means.
- The user ran a manual step for you.
- A permission prompt or permission denial stopped work the user asked for.
- You made a mistake, whether or not the user caught it.

## 2. Record the evidence

For each problem, quote the moment. Name the instruction line, rule, or skill step that caused the problem, if one did. For a manual step, state why you could not run it. Merge repeats of the same problem into one entry with a count.

## 3. Hand off

If step 1 finds no problems, report that the session has no problems and stop. Otherwise, pass the list to the `tune-agent-setup` skill if installed and follow it until its done condition is met; if `tune-agent-setup` is not installed, return the problem list directly.
