---
name: factory-next
description: Decides what happens next to one item in the factory declared in `.factory/factory.md`. Makes the moves that the item's records and a person's verdict call for, then prints the steps to run or the decision the item waits for. Use when told to advance a factory item, or to apply a person's verdict to one. Don't use to do a step's work; use factory-stage.
---

# factory-next

Inputs: an item id, and an optional verdict, which is a person's answer to the item's newest record.

Run only the commands in `.factory/factory.md`. Never open a file outside `.factory/`, and never do a step's work.

1. Read `.factory/factory.md` in full. Read the item. A record is a comment whose first line starts with `factory:`.
2. Apply the first rule below that matches the item. Repeat until a rule prints.

A verdict approves when it says so in plain words, such as `approve`, `go`, or `lgtm`. Any other verdict is a send-back, and its text is the reasons. Use the verdict once.

Before you post a `sent-back` record, count the item's `sent-back` records. At the declared limit, post `factory: <step> | escalated` with the limit as the reason instead, move the item to `person`, and print `wait`.

## Rules

1. **Out of the factory.** The marker is `person` or `released`: print `stop`.
2. **Intake.** Move the item to the first step.
3. **Agent step**, by the item's newest record:
   - It is not this step's record, or it is this step's `sent-back`: print `run`.
   - It is `done` or `nothing-to-do`, and the step is `auto`: move the item to the next step.
   - It is `done` or `nothing-to-do`, and the verdict approves: post `factory: <step> | approved`, and move the item to the next step.
   - A verdict in any other case: post `factory: <step> | sent-back` with the verdict as the reasons, and print `run`.
   - No verdict: print `wait`.

   After triage, the next step is the one its result names, and the result `person` moves the item to `person`. When a step's `agent:` line names more than one kind, take the kind that the line gives for this item.

4. **Checks step**, a step whose lines are checks. A check is due when it has no record newer than the newest record of the agent step before it.
   - The verdict is a send-back: post `factory: <step> | sent-back` with the reasons, move the item to the nearest agent step before, and print `run`.
   - A check is due: print `run` for each due check that names an agent kind or a `run` command. When no due check names either, print `wait`; those records come from outside the factory.
   - A `run` check `failed`, or a `power send-back` check denies and cites a declared rule: post `factory: <step> | sent-back` with those checks' findings, move the item to the nearest agent step before, and print `run`.
   - A check's outcome is not `done`: with an approving verdict, that check is due again. Otherwise print `wait`.
   - Otherwise: move the item to the next step.
5. **Gate.** Only this run's verdict passes a gate. No record does.
   - No verdict: print `wait`.
   - The verdict approves: post `factory: <gate> | approved`, run the gate's `release:` command when it has one, and move the item to the next step, or to `released` after the last step. When the command fails, leave the item at the gate, and print `wait` with the failure.
   - The verdict is a send-back: run `search` for a key phrase of the reasons. Post `factory: <gate> | sent-back` with the reasons, and with the line `Proposed decision: <one line>` when another item was sent back for the same reason. Move the item to the nearest agent step before.

## Output

Your final message holds only these lines:

- `run <step> <kind>` for an agent step or an agent check, and `run <check>` for a `run` check
- `wait <step>: <what a person must decide, in one sentence>`
- `stop`
