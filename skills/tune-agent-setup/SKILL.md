---
name: tune-agent-setup
description: >-
  Turns a list of agent problems (corrections, needless blocking, confusion,
  manual steps, permission prompts and denials, mistakes) into drafted setup
  changes at the cheapest layer that stops each one (design, automated check,
  verification, prose, or a step for the user), then applies only the drafts
  the user approves. Called by improve-yourself after it finds the problems;
  use directly when the user hands over a list of things agents keep getting
  wrong. Triggers: "tune the agent setup", "agents keep doing X", "stop agents
  from doing X", "fix my CLAUDE.md for this", "turn these into rules", "too
  many approval prompts". Don't use to find problems in the current session
  (use improve-yourself).
compatibility: >-
  Needs git when checking rule history or committing repo changes. Interactive
  (the user approves each change).
metadata:
  version: "1.9"
---

# tune-agent-setup

Turn problems into the smallest set of setup changes that stops them from happening again.

## Inputs

A list of problems, each with its evidence (a quote, a count, and the rule or skill step that caused it). If no list comes with the request, ask for one once. To find problems in the current session, use the `improve-yourself` skill.

## 1. Check what exists

Read the user's global agent instruction, rules, and settings files (such as `~/.claude/CLAUDE.md`, `~/.claude/rules/`, `~/.claude/settings.json`, or the active harness's equivalents), the `CLAUDE.md` or `AGENTS.md` and automated check config (linters, types, tests, CI, hooks) of each project the problems name, and each skill whose topic matches a problem. When a rule for a problem already exists, date the rule with `git log -S '<rule text>'` (or the dotfile manager's git log for managed global files). Reword an existing rule when its text allowed the wrong action. Move an existing rule to the home from step 2 that the agent reads before the decision when the agent did not have it loaded when it acted. When the rule was loaded and plain and the agent broke it anyway, rewording does not stop the problem: look for a design, automated check, or verification change in step 2, or a step for the user. With none, list the problem with the dropped problems in step 5. Never add a second rule.

## 2. Choose the layer

Fix each problem at the cheapest layer that stops it. Try the layers in this order. Stop at the first layer that stops the problem.

1. Design. Change the code so the wrong action cannot happen. Ask whether code hygiene, the architecture, the domain model (Domain-Driven Design), or the API shape caused the problem.
2. Automated check. Make a check fail: a linter rule, a type, a compiler setting, a test, a CI job, a git hook, or an agent hook or permission rule.
3. Verification. Catch the problem before it goes live. Ask whether code review catches the contract break. Ask whether formal or runtime checks (contract tests, smoke tests, canaries) would rule it out. Add the missing check.
4. Prose. Use prose only when no code change, check, or permission rule can stop the problem. Each prose draft says why. Pick its home from the list below.
5. A step for the user. Name what the user should look at, a habit to change, or a change to the user's own environment.

For a problem caused by a permission prompt or permission denial, propose the narrowest change that removes it: an allow rule for one exact command form, or a workflow change that makes the blocked action unnecessary. When a proposed allow rule would allow a destructive or outward-facing action, say so. Name what the allow rule lets through.

Homes for prose, in order. Use the first home that fits:

1. A skill: a project skill for a workflow in one repo, a global skill for a workflow reused across repos. Technical procedures and tool facts go in a skill.
2. The doc that covers the topic (a runbook, a system doc), for a fact about that topic.
3. Project `CLAUDE.md` or `AGENTS.md`: map lines that point to the repo's key docs and skills, never a technical procedure.
4. A global rules file (such as `~/.claude/rules/`): a standard for one kind of work that spans repos. Its first line states the scope.
5. Global `CLAUDE.md` or `AGENTS.md`: exceedingly rare. Only a standard that every session in every repo needs. The draft says why each home above fails.

## 3. Keep it simple

Change an existing line before you add one. Run the `disambiguate` skill on each prose draft.

## 4. Test each draft

For each draft, name the mechanism that stops its problem: a code change that makes the wrong action impossible, a check that fails, a permission rule that removes the prompt or denial, a fact the agent lacked, or a rule the agent did not have, placed where the agent reads it before the decision. Drop each draft that has none of these. List each dropped problem with the reason after the drafts in step 5. When every draft drops, list the dropped problems and the steps for the user, then stop. A step for the user is not a draft and skips this test.

## 5. Present the drafts

Show one fenced draft block per target file. Under each change, name its layer and its mechanism, and cite its evidence. After the drafts, list the steps for the user. Then ask about each problem where the user's own rules conflict. Do not pick a side. Edit nothing until the user approves. If other work comes between the drafts and the user's answer, present the drafts again in full when that work is done. Never refer back to the drafts by number.

## 6. Apply what the user approves

Apply only the approved changes:

- Global files: check whether the user's global agent config is managed by a dotfile manager (such as chezmoi or GNU Stow). If so, edit the managed source file, apply it, and confirm the diff is clean; otherwise edit the live file in place.
- Project docs and project `CLAUDE.md` or `AGENTS.md`: edit them in the repo and commit as that repo's instructions specify.
- Skills: create or edit the skill in place following the Agent Skills spec, and run the repo's skill validator when present.
- Design changes: make the change in the project. Show that the wrong action from the evidence no longer succeeds.
- Automated checks and verification checks: run each check once against a case it must catch. Show that the check fails.

A step for the user is reported, not verified.

Done when every approved change is applied and verified. Report each change with its file path. List each approved change you could not apply, with the reason.
