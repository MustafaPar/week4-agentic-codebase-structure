# Stage 1 — Plan (no edits)

> Real headless Claude Code session (`claude -p`), converted from its stream-json log.
> The prompt and the agent's text are verbatim. Each tool call is shown by tool name and its
> main argument (command or file path); edit contents are not shown — see the git history for
> the actual code changes. Tool results are in collapsed blocks, cut at 1,500 characters where
> marked `[truncated N chars]`, with triple backticks replaced by `ʼʼʼ` so the Markdown renders.
> Model: `claude-opus-5-5` · permission mode: `plan` · turns: 3 · duration: 61s · error: False

**Prompt:**

> We are going to implement Task 1 (Custom alias) from docs/TASKS.md. This is the PLAN stage only: inspect the task, the repository guidance, the code, and the tests, then propose an implementation plan. Do not edit any files. Include: the expected behavior with status codes for success and each failure, the files you would change, the tests you would add (success and failure cases), and any edge cases or risks in the current code that the plan must handle. Keep the plan simple and within the product boundaries.

**Tool call — Bash:** `cd "C:/Users/PC/courses/week4-agentic-codebase-structure" && cat docs/TASKS.md main.py && ls -a tests && cat tests/*.py tests/AGENTS.md .claude/skills/implement-feature/SKILL.md requirements.txt; cat pytest.ini pyproject.toml 2>/dev/null`

<details><summary>Tool result</summary>

```text
Exit code 1
# Tasks

These are small, independent improvements to the link shortener. Complete **one** for this assignment.

Whichever task you choose, add behavioral tests for the successful behavior and at least one failure or edge case.

1. **Custom alias** — allow `POST /shorten` to accept an optional `alias`; use it as the code if it is available, otherwise return 409.
2. **Click counter** — track how many times each code has been visited; expose `GET /stats/{code}` returning `{ "url": ..., "clicks": N }`. Return 404 for an unknown code.
3. **Expiry** — accept an optional positive `expires_in_days`; return 410 for an expired link and reject invalid expiry values.
"""Link Shortener — starter app for Week 5.

A deliberately tiny FastAPI service you will make *agent-native*. Run it, read it,
then use your coding agent (Antigravity by default) plus the tasks in docs/TASKS.md.

Run:
    pip install -r requirements.txt
    uvicorn main:app --reload
Test:
    pytest
"""
import sqlite3
import string
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

DB_PATH = Path(__file__).parent / "links.db"
ALPHABET = string.ascii_letters + string.digits

app = FastAPI(title="Link Shortener")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_
... [truncated 5063 chars]
```

</details>

**Tool call — Write:** `C:\Users\PC\.claude\plans\we-are-going-to-generic-hollerith.md`

<details><summary>Tool result</summary>

```text
<tool_use_error>Error: No such tool available: Write. Write is disabled for this session, in subagents as well as here.</tool_use_error>
```

</details>

**Agent:**

I couldn't save the plan file because file writing is turned off in this session, so the plan is below. No repository files were changed.

# Plan: Task 1, custom alias

## Context
Task 1 in `docs/TASKS.md` says `POST /shorten` should accept an optional `alias`. If the alias is free, it becomes the short code; if it's taken, the request gets a 409. I'll follow the test-first steps in `.claude/skills/implement-feature/SKILL.md`. Only `main.py` and `tests/test_main.py` change. No new dependencies, no schema change, no restructuring.

## Expected behavior
| Request | Result |
|---|---|
| No alias | **200**, an auto-generated base62 code (same as today) |
| Free, valid alias | **200**, `{"code": "<alias>", "short_url": "/<alias>"}`; then `GET /<alias>` returns **307** to the URL |
| Alias already used, by another alias or by an auto-generated code | **409**, `detail="alias already in use"` |
| URL doesn't start with `http://` or `https://` (with or without an alias) | **400** (the existing check, which runs first) |
| Invalid alias: empty, over 32 characters, not `[A-Za-z0-9_-]`, or reserved (`shorten`, `docs`, `redoc`) | **400** with a clear `detail` |

Checks run in this order: URL, then alias format, then the database insert (which gives the 409). I use `HTTPException(400)` for a bad alias rather than a Pydantic validator (which would return 422), because the existing URL check works that way.

## Changes to `main.py`
1. Add `alias: str | None = None` to `ShortenRequest`.
2. Add `ALIAS_RE = re.compile(r"[A-Za-z0-9_-]{1,32}")` and `RESERVED = {"shorten", "docs", "redoc"}` next to `ALPHABET`.
3. In `shorten()`:
   - **With an alias:** run `INSERT INTO links (code, url) VALUES (?, ?)`. If that raises `sqlite3.IntegrityError`, return 409. The existing `UNIQUE` rule on `code` does the conflict check, so there's no gap between a "does it exist?" lookup and the insert.
   - **Without an alias:** keep the current insert, then `UPDATE code = encode(id)`. If the UPDATE raises `IntegrityError`, delete that row and try again with a fresh id (risk #1 below).
4. No schema change: `code TEXT UNIQUE` already supports this, so existing `links.db` files keep working.

## Tests to add (through the public API only, per `tests/AGENTS.md`)
Each test builds its alias from `uuid4().hex[:8]`. That way, reruns against the saved `links.db` don't collide with data from earlier runs.
- `test_custom_alias_is_used_as_code`: returns 200 with `code == alias` and the right `short_url`; `GET /{alias}` returns 307 with the correct `location`.
- `test_alias_already_taken_returns_409`: the second request with the same alias gets 409, and the original link still redirects to the first URL.
- `test_alias_matching_existing_auto_code_returns_409`: create a link without an alias, then reuse its code as an alias; expect 409.
- `test_invalid_alias_returns_400`: parametrized over `""`, `"has space"`, `"a/b"`, `"x"*33`, `"docs"`, `"shorten"`; all return 400.
- `test_alias_with_bad_url_returns_400`: an `ftp://` URL with a valid alias returns 400, and the alias stays free (a later valid request with it returns 200).
- The 3 existing tests stay as they are and must still pass. They cover the no-alias path.

## Edge cases and risks in the current code
1. **An alias can take a code the generator will produce later. This is the main risk.** Auto codes are `encode(row_id)`, which gives short values like `b`, `c`, `ba`. If someone claims `c` before row 2 gets its code, today's `UPDATE` breaks the `UNIQUE` rule. The request then fails with a 500, and the row is left with no code. The retry in step 3 fixes this. I can't write a reliable API-level test for it, because that would mean predicting the next row id. An optional test with an isolated temporary database (by monkeypatching `DB_PATH`, which `tests/AGENTS.md` allows) could cover it.
2. **Some aliases would be unreachable.** FastAPI registers `/docs` and `/redoc` before `/{code}`, so those two aliases would never redirect; that's why they're reserved. `openapi.json` and `docs/oauth2-redirect` are already blocked by the allowed characters. `shorten` is reserved to avoid confusion with the endpoint.
3. **URL safety:** the allowed characters keep `short_url` safe, with no `/`, `?`, `#`, `%` or spaces.
4. **Case sensitivity:** SQLite comparisons are case-sensitive, so `Abc` and `abc` are different aliases. Auto codes behave the same way, so I'd leave it as is.
5. **Empty string:** `""` is treated as an invalid alias (400), not as "no alias". Only `null` or leaving the field out means auto-generate.
6. **Leftover test data:** `links.db` keeps data between runs, so fixed alias strings would make tests fail with 409 on the second run. The unique aliases above avoid that.

## Verification
1. Write the tests first and run `pytest`. The new tests should fail, because the alias is currently ignored, so no 409 or 400 comes back.
2. Implement, then run `pytest`. All old and new tests must pass. Run it twice to confirm reruns still pass.
3. Optionally, start `uvicorn main:app --reload`, create an alias through `/docs`, and open `/<alias>` in a browser.

Two choices to confirm before I implement: returning 400 rather than 422 for a bad alias, and the 32-character limit with `[A-Za-z0-9_-]` only.

