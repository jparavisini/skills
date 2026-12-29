---
name: factory-init
description: Writes `.factory/factory.md`, the one file that declares a factory, where agents do the work, a person approves at gates, and corrections become decisions. Adds a GitHub Actions workflow when the factory runs there. Use when the user says "factory init", "make this repo a factory", or "set up a factory". Don't use when `.factory/factory.md` exists; edit it instead.
---

# factory-init

1. Stop when `.factory/factory.md` exists.
2. Copy [assets/factory.md](assets/factory.md) to `.factory/factory.md`.
3. Ask the user which tracker holds the requests. Rewrite the five Source commands for that tracker.
   - Linear: copy [assets/linear.sh](assets/linear.sh) to `.factory/linear.sh`, and use the commands in its usage text.
   - Plain files: use `grep`, `cat`, `sed`, and append over `.factory/requests/`, by the main checkout's absolute path, because steps run in a worktree.
4. Replace `{repo}` with the repo's name on the tracker. Set the `ci` check to the command that proves the build: the repo's test command, or `gh pr checks factory/{id} --watch` when CI runs on the pull request. Under Agents, keep the kinds whose command is installed, and give each step and check a kept kind. When two kinds build different work, name both on the step's `agent:` line, one with its condition and the other for all other work, and make the triage brief state that condition in its record. Leave the other placeholders.
5. Run the `intake` and `search` commands. Fix each command that fails.
6. List what the `move` command needs to exist, such as one label for each step and for `intake`, `person`, and `released`. Create it only after the user approves.
7. Ask the user where the factory runs. For GitHub Actions, copy [assets/factory.yml](assets/factory.yml) to `.github/workflows/factory.yml`, and follow the comments at its top.
8. Tell the user to commit the files and mark one request with `factory:intake`. On this machine, the user then runs `factory-start <id>`.
