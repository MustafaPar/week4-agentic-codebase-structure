---
name: implement-feature
description: Implement one feature from docs/TASKS.md in the link shortener using a test-first workflow. Use when asked to add or change behavior in main.py, e.g. "implement task 1" or "add custom aliases".
---

# Implement a feature (test-first)

Work through these steps in order. Do not skip ahead to coding.

1. **Read the task and guidance.** Open `docs/TASKS.md` and find the selected task
   (`$ARGUMENTS` if given). Re-read the root `AGENTS.md` and `tests/AGENTS.md`.
2. **Inspect the related code and tests.** Read `main.py` and `tests/test_main.py`.
   Note the routes, request model, database schema, and existing error style.
3. **State the plan before editing.** Write down, briefly:
   - the expected behavior, including status codes for success and each failure;
   - the files you will change (normally `main.py` and `tests/test_main.py`);
   - edge cases that could break existing behavior.
4. **Add a failing behavioral test.** Write tests through the public API for the
   success path and at least one failure or edge case, following `tests/AGENTS.md`.
   Run `pytest` and confirm the new tests fail for the expected reason.
5. **Implement the smallest change** in `main.py` that makes the tests pass. Stay
   inside the product boundaries in `AGENTS.md`; add no dependencies or unrelated
   refactors.
6. **Run `pytest`.** All original and new tests must pass. If any fail, fix the
   cause and run again.
7. **Summarize.** Report the files changed, the behavior added, the final `pytest`
   result, and any remaining risks or follow-ups.
