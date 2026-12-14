# Week 4 Writeup — Structuring a Repo for Agents

**Agent:** Claude Code (`claude-opus-5-5`). **Task:** 1, Custom alias. **Result:** 14 tests pass (3 original, 11 new). The reflections are based on my own thoughts and were translated from Turkish into English with AI assistance.

## 1. What is in `AGENTS.md`, and why is it broadly available?

`AGENTS.md` (55 lines) covers what the service does, a file map, install/run/test
commands, product boundaries (what does not belong in the service), and the workflow
understand → test → implement → verify. Every task needs this orientation, so it is always
loaded; area-specific detail was kept out to save context.

## 2. What instruction is scoped, and when does it load?

`tests/AGENTS.md` holds testing rules: test through the public API with `TestClient`, cover
success and failure, keep tests independent of order and of leftover `links.db` data, and
assert behavior rather than implementation. It only matters when tests are read or written,
so loading it for every task would waste context. It activates for files under `tests/`.

## 3. What procedure does the reusable workflow encode?

`.claude/skills/implement-feature/SKILL.md` encodes the seven required steps: read the task
and guidance, inspect code and tests, state behavior and affected files, add a failing
behavioral test, make the smallest change, run `pytest`, then summarize changes and risks.
In the Implement session, the agent skipped stating step 3 and relied on the approved
Plan-stage plan instead.

## 4. How does Claude Code discover or invoke each artifact?

The root `CLAUDE.md` imports `@AGENTS.md` at session start, so that guidance is always in
context. `tests/CLAUDE.md` is attached on demand when the agent first reads a file in
`tests/`. The logs showed an `@AGENTS.md` import there was *not* expanded, so Claude Code,
with my approval, replaced it with a sentence telling the agent to read `tests/AGENTS.md`. A fresh read-only session
confirmed the sentence appears after reading `tests/test_main.py`, and the agent then opened
`tests/AGENTS.md` (the root `AGENTS.md` also points there). The skill is invoked as
`/implement-feature`, as the Implement session was.

## 5. What did planning or review identify that improved the result?

Each stage was a separate, fresh headless session (transcripts in `docs/sessions/`). The
**plan** found two real problems: an alias such as `c` could claim a code the base62
generator produces later, crashing the `UNIQUE` update with a 500 (fixed with a retry and an
isolated-database test); and tests sharing a persistent `links.db` would fail on reruns if
they used fixed aliases (fixed with unique aliases). The **review** ran `pytest` three ways
and returned **ACCEPT**; its minor notes were optional and left as reviewed.

## 6. What did I learn?

I find separating tasks useful because multitasking is quite hard, and each task should be evaluated
and filtered separately for more accurate work. I think the work should be reviewed, because AI can
also make mistakes. I would like to define the rules in advance. I think this helps AI understand
which areas to focus on and what to pay attention to.
