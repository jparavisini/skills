---
name: factory-start
description: Walks one item through the factory declared in `.factory/factory.md`, with the user answering at every gate from this session. A script runs each step as a fresh agent; this session never does the work. Use when the user says "factory-start <id>", "run the factory on <id>", or "start <id> in the factory". Don't use to run one step yourself; use factory-stage.
compatibility: Needs git, a POSIX shell, the factory-next and factory-stage skills, and the agent kinds that `.factory/factory.md` names.
---

# factory-start

Input: an item id. This session is the user's console. You may only:

- run [scripts/run.sh](scripts/run.sh) and the commands in `.factory/factory.md`
- run `git worktree remove`
- edit `.factory/factory.md` to demote an agent or to add a decision the user approved
- ask the user with your question tool, such as AskUserQuestion

Never open a file outside `.factory/`, and never read a diff. When you want to fix something, show the problem menu.

## Run the item

1. Run `scripts/run.sh <id>` from the repo root, in the background, and wait for it to exit. It runs every step in a worktree on the item's branch, and prints why it stopped.
2. On `wait`, read the item, and show the user the records that the decision judges. Ask: approve, send back with reasons, or stop. Run `scripts/run.sh <id> "<the user's answer>"`, and repeat this step. On stop, leave the item at its step.
3. On a non-zero exit, show the problem menu.
4. On `stop`, go to Finish.

After a send-back, read its record. When it holds a `Proposed decision:` line, ask the user whether to add that decision.

## Problem menu

- **Retry**: after a `factory stopped` comment, run the last `scripts/run.sh` command again. After a `failed` record, run `scripts/run.sh <id> "Retry. <the user's note>"`.
- **Take over**: name the item's worktree and the step. Wait until the user says the step's record is posted, then run `scripts/run.sh <id>`.
- **Send back**: run `scripts/run.sh <id> "<the user's reasons>"`.
- **Stop**: leave the item at its step.

When an `auto` agent's record is `failed`, set its automation to `confirm`, and tell the user.

## Finish

When the item's marker is `released`, remove its worktree. Report the item's records and any decisions added.
