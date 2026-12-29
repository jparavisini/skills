---
name: factory-triage
description: Starts one item, or every item at intake, in the factory declared in `.factory/factory.md`, and reports each triage result. An item stops after triage while the triage step's automation is `confirm`. Use when the user says "factory-triage", "triage the intake", or "triage <id>". Don't use to answer at a gate; use factory-start.
compatibility: Needs the factory-start skill.
---

# factory-triage

Input: an optional item id. Without one, the items are the output of the Source `intake` command.

1. For each item, run factory-start's `scripts/run.sh <id>` from the repo root. Run up to four items at once.
2. Report the items by triage result, with each `person` item's reason, and what each item waits for.
