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

Each kind is a command that reads one prompt on stdin and runs a fresh agent in the current directory, which is the item's worktree. A kind that limits its agent to a workspace adds the main checkout to it, because the declaration and the git data are there. The agent loads the skills that its prompt and its brief name. The first kind runs factory-next.

- claude: `claude -p --permission-mode auto`
- codex: `codex exec --sandbox workspace-write --add-dir "$(dirname "$(git rev-parse --git-common-dir)")" -c sandbox_workspace_write.network_access=true -`
- pi: `pi -p --no-session --approve`
- agy: `agy --mode auto --add-dir "$(dirname "$(git rev-parse --git-common-dir)")" -p "$(cat)"`

## Steps

Steps run in order. A triage result names the next step. A send-back returns the item to the nearest agent step before it. After 6 send-backs, the item goes to a person.

The factory's product is a pull request that is green and that the reviewer approved. A red check or a `deny` returns the item to build, with no person in between.

An agent step names its agent kind and its automation: `confirm` waits for a person's approval before each move, `auto` moves without it. Gates always wait.

A check names its power. `flag` reports to the next gate. `send-back` returns the item when the check denies and cites a declared rule: a review rule or a decision below.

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

Use the strategic-programming skill to design the change. Implement the approved plan on the item's branch. Make its acceptance checks pass. Commit, push, and open a draft pull request that closes the item. After a send-back, read each reason and each failed check's output, fix the cause, and push.

### ci

- ci: run `npm test`

### review

- review: agent codex, power send-back. Review the diff once, in depth, against the plan and the review rules. Use the strategic-programming skill. Report each finding with its file, its line, and the rule it breaks. Result `approve` or `deny`; deny only for a finding that breaks a blocking rule. After a send-back, do not review again: judge only whether each earlier finding is fixed and whether the fix broke something.

### work-gate

- gate: approve the work against the plan and the evidence

### release-gate

- gate: approve the release
- release: `gh pr ready factory/{id} && gh pr merge factory/{id} --squash`

## Review rules

One numbered line each, ending in `(blocking)` or `(advisory)`. The reviewer judges by these rules and the decisions.

1. The diff does what the plan says, and nothing else. (blocking)
2. Each new behaviour has a test that fails when the behaviour breaks. (blocking)
3. No check, test, or lint rule is weakened or skipped. (blocking)
4. No red flag that the strategic-programming skill names. (advisory)

## Decisions

One numbered line each. A changed decision is a new line that names the one it replaces.
