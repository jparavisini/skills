# Factory

A person changes this file. Every agent reads all of it, decisions included, before it acts.

## Source

The item's step is the `factory:<step>` marker in `read` output. An item with no marker is at intake, and its `{from}` is `intake`.

- intake: `gh issue list --label factory:intake --json number,title`
- read: `gh issue view {id} --json title,body,labels,comments`
- move: `gh issue edit {id} --remove-label factory:{from} --add-label factory:{to}`
- comment: `gh issue comment {id} --body-file -`
- search: `gh search issues --repo {repo} "{text} in:comments" --json number,title`
- branch: `factory/{id}`

## Agents

Each kind is a command that reads one prompt on stdin and runs a fresh agent in the current directory. The first kind runs factory-next.

- claude: `claude -p --permission-mode auto`
- codex: `codex exec --sandbox workspace-write -c sandbox_workspace_write.network_access=true -`

## Steps

Steps run in order. A triage result names the next step. A send-back returns the item to the nearest agent step before it. After 6 send-backs, the item goes to a person.

An agent step names its agent kind and its automation: `confirm` waits for a person's approval before each move, `auto` moves without it. Gates always wait.

A check names its power. `flag` reports to the next gate. `send-back` returns the item when the check denies and cites a declared rule: a decision below, or a rule that the check's line names.

### triage

- agent: claude
- automation: confirm

Read the request. Result `plan` when the design is unsettled. Result `plan-gate` when the request already says exactly what to build. Result `person` when only a person can do it, and say why.

### plan

- agent: claude
- automation: auto

Write the plan: what changes, the acceptance checks, and the risks. Cite decisions instead of restating them.

### plan-gate

- gate: approve the plan

### build

- agent: claude
- automation: auto

Implement the approved plan on the item's branch. Make its acceptance checks pass. Commit, push, and open a draft pull request that closes the item. After a send-back, fix each reason, and push.

### checks

- tests: run `npm test`
- review: agent codex, power flag. Review the diff against the plan, and report each finding with its file and line. Result `approve` or `deny`. After a send-back, judge only whether each earlier finding is fixed and whether the fix broke something.

### work-gate

- gate: approve the work against the plan and the evidence

### release-gate

- gate: approve the release
- release: `gh pr ready factory/{id} && gh pr merge factory/{id} --squash`

## Decisions

One numbered line each. A changed decision is a new line that names the one it replaces.
