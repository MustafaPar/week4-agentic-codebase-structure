# Week 4 Writeup — Structuring a Repo for Agents

**Agent:** Claude Code (`claude-opus-5-5`). **Task:** 1, Custom alias. **Result:** 14 tests pass (3 original, 11 new).

## 1. What is in `AGENTS.md`, and why is it broadly available?

`AGENTS.md` (53 lines) covers what the service does, a file map, install/run/test
commands, product boundaries (no auth, frontend, new dependencies, or restructuring), and
the workflow understand → test → implement → verify. Every task needs this orientation, so
it is always loaded; area-specific detail was kept out to save context.

## 2. What instruction is scoped, and when does it load?

`tests/AGENTS.md` holds testing rules: test through the public API with `TestClient`, cover
success and failure, keep tests independent of order and of leftover `links.db` data, and
assert behavior rather than implementation. It only matters when tests are read or written,
so loading it for every task would waste context. It activates for files under `tests/`.

## 3. What procedure does the reusable workflow encode?

`.claude/skills/implement-feature/SKILL.md` encodes the seven required steps: read the task
and guidance, inspect code and tests, state behavior and affected files, add a failing
behavioral test, make the smallest change, run `pytest`, then summarize changes and risks.

## 4. How does Claude Code discover or invoke each artifact?

Claude Code's memory file is `CLAUDE.md`, so each `CLAUDE.md` is one line, `@AGENTS.md`,
importing the tool-neutral file. The root one loads at session start; `tests/CLAUDE.md`
loads on demand when the agent works with files in `tests/`. Skills in
`.claude/skills/<name>/SKILL.md` are invoked as `/implement-feature` or chosen
automatically from their `description`. The Implement session started with
`/implement-feature Task 1 ...`.

## 5. What did planning or review identify that improved the result?

Each stage ran as a separate, fresh headless session. Transcripts are in `docs/sessions/`.
The **plan** found two real problems. First, a custom alias such as `c` can take a code that
the base62 generator would produce later, which would make the `UNIQUE` update crash with a
500. The fix is a retry that skips taken codes, with a test using an isolated database.
Second, tests share a persistent `links.db`, so fixed alias strings would fail with 409 on
the second run. The tests use unique aliases instead. It also proposed reserving `docs`,
`redoc`, and `shorten`, because `/docs` would shadow an alias. The **review** ran `pytest`
three ways and returned **ACCEPT**. Its minor notes, such as adding `from None` to the 409
`raise`, were optional and left as reviewed.

## 6. What did I learn?

Agent guidance works best in layers: a short always-on map, rules that load only where they
apply, and procedures packaged as skills that run on request. Separating plan, implement,
and review mattered more than I expected: the read-only planning session found the
collision bug before any code existed. Writing the testing rules down (especially
"independent on repeated runs") directly shaped the agent's tests. The planning session was told only
where the task list was; it located the code, tests, and `pytest` command on its own.
