---
name: unix-philosophy
description: >-
  Applies the Unix philosophy (McIlroy, Raymond's TAUP, clig.dev) to design or
  review CLI tools, shell pipelines, and composable agent skills. Triggers:
  "unix philosophy", "CLI design", "design a CLI", "make this composable",
  "single-purpose skill", "modular skill", "split this tool", "split this
  skill", "pipeable output". Don't use for internal code module decomposition;
  use strategic-programming.
---

# Unix philosophy

A **unit** is a CLI tool, pipeline stage, or agent skill. For internal code modules, use `strategic-programming` (Ousterhout).

Cite the canonical source when invoking a rule: McIlroy (*BSTJ* 1978; Salus 1994), Raymond ([*TAUP*](http://www.catb.org/~esr/writings/taoup/html/) 2003), [clig.dev](https://clig.dev/), POSIX.

## Core rules

- **Single-purpose** (McIlroy; TAUP *Parsimony*): Split units whose one-sentence description joins jobs with "and"; add a separate unit instead of a mode.
- **Composability** (McIlroy; TAUP *Composition*): Prefer filters over monoliths.
- **Orthogonality** (TAUP Ch. 4): Non-overlapping scope, zero cross-unit side effects.
- **Compactness** (TAUP Ch. 4): At most 7 primary commands or modes.
- **Rule of Separation** (TAUP Ch. 1): Separate capability (mechanism) from workflow or schedule (policy).
- **SPOT Rule** (Kernighan, TAUP Ch. 4): Reference shared specs or sibling skills; never copy rules.
- **Rule of Silence** (TAUP Ch. 1): No banners or status prose on `stdout` on success.
- **Rule of Repair** (TAUP Ch. 1): Fail on first invalid input with an explicit error.

## CLI tools

- **Streams** (`clig.dev`): Data to `stdout`, logs/errors to `stderr`; read `stdin` if file omitted or `-`.
- **Dual-mode output** (`clig.dev`): When human-formatted on a TTY, support `--json` or `--plain`; emit plain/structured data with no ANSI color or banners when piped.
- **Non-interactive** (`clig.dev`): Never prompt on non-TTY `stdin`; take inputs via flags/`stdin`, exit `2` if missing.
- **Exit codes** (POSIX; `clig.dev`): `0` success, `1` runtime error, `2` usage error, `3`–`125` only when callers branch; reserve `126`–`255` for POSIX shell/signal codes.
- **Rule of Least Surprise** (TAUP; POSIX/GNU): Support `-h`/`--help`, `--version`, `--`, `-q`/`--quiet`, `NO_COLOR`.

## Agent skills

- **Mechanism vs policy:** No schedules in skills; sequence atomic skills in an orchestrator.
- **Eager extraction:** Extract any standalone reusable step into a separate skill; invoke by name.
- **I/O contract:** Declare inputs, stop conditions, and output shape (including empty and failure cases).
- **Orthogonal triggers:** Add "Don't use when" naming adjacent skills.

## In reviews

Tag findings with label and canonical rule: `multi-job unit`, `non-composable output`, `stdout pollution`, `interactive trap`, `reserved exit code`, `policy in mechanism`, `overlapping scope`, `anti-compact surface`, `duplicated rule`, `chatty success`, `silent failure`, `surprising convention`.

State rule violated, broken workflow, and split/interface fix. Lead with composition-breaking findings. Omit non-violations.
