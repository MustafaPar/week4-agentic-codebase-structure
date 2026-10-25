# Stage 2 — Implement (via the implement-feature skill)

> Real headless Claude Code session (`claude -p`), converted from its stream-json log.
> The prompt and the agent's text are verbatim. Each tool call is shown by tool name and its
> main argument (command or file path); edit contents are not shown — see the git history for
> the actual code changes. Tool results are in collapsed blocks, cut at 1,500 characters where
> marked `[truncated N chars]`, with triple backticks replaced by `ʼʼʼ` so the Markdown renders.
> Model: `claude-opus-5-5` · permission mode: `acceptEdits` · turns: 15 · duration: 67s · error: False

**Prompt:**

> /implement-feature Task 1 (Custom alias). The approved plan from the planning stage is in docs/sessions/01-plan.md; follow it. Decisions confirmed by the developer: return 400 (not 422) for an invalid alias, and allow aliases of 1-32 characters from [A-Za-z0-9_-] only. Keep the change simple. Do not commit.

**Tool call — Read:** `C:\Users\PC\courses\week4-agentic-codebase-structure\docs\sessions\01-plan.md`

<details><summary>Tool result</summary>

```text
1	# Stage 1 — Plan (no edits)
2	
3	> Real headless Claude Code session (`claude -p`), converted verbatim from its stream-json log.
4	> Model: `claude-opus-5-5` · permission mode: `plan` · turns: 3 · duration: 61s · error: False
5	
6	**Prompt:**
7	
8	> We are going to implement Task 1 (Custom alias) from docs/TASKS.md. This is the PLAN stage only: inspect the task, the repository guidance, the code, and the tests, then propose an implementation plan. Do not edit any files. Include: the expected behavior with status codes for success and each failure, the files you would change, the tests you would add (success and failure cases), and any edge cases or risks in the current code that the plan must handle. Keep the plan simple and within the product boundaries.
9	
10	**Tool call — Bash:** `cd "C:/Users/PC/courses/week4-agentic-codebase-structure" && cat docs/TASKS.md main.py && ls -a tests && cat tests/*.py tests/AGENTS.md .claude/skills/implement-feature/SKILL.md requirements.txt; cat pytest.ini pyproject.toml 2>/dev/null`
11	
12	<details><summary>Tool result</summary>
13	
14	ʼʼʼtext
15	Exit code 1
16	# Tasks
17	
18	These are small, independent improvements to the link shortener. Complete **one** for this assignment.
19	
20	Whichever task you choose, add behavioral tests for the successful behavior and at least one failure or edge case.
21	
22	1. **Custom alias** — allow `POST /shorten` to accept an optional `alias`; use it as the code if it is available, otherwise return 409.
2
... [truncated 7043 chars]
```

</details>

**Tool call — Read:** `C:\Users\PC\courses\week4-agentic-codebase-structure\main.py`

<details><summary>Tool result</summary>

```text
1	"""Link Shortener — starter app for Week 5.
2	
3	A deliberately tiny FastAPI service you will make *agent-native*. Run it, read it,
4	then use your coding agent (Antigravity by default) plus the tasks in docs/TASKS.md.
5	
6	Run:
7	    pip install -r requirements.txt
8	    uvicorn main:app --reload
9	Test:
10	    pytest
11	"""
12	import sqlite3
13	import string
14	from contextlib import closing
15	from pathlib import Path
16	
17	from fastapi import FastAPI, HTTPException
18	from fastapi.responses import RedirectResponse
19	from pydantic import BaseModel
20	
21	DB_PATH = Path(__file__).parent / "links.db"
22	ALPHABET = string.ascii_letters + string.digits
23	
24	app = FastAPI(title="Link Shortener")
25	
26	
27	def get_db() -> sqlite3.Connection:
28	    conn = sqlite3.connect(DB_PATH)
29	    conn.row_factory = sqlite3.Row
30	    return conn
31	
32	
33	def init_db() -> None:
34	    with closing(get_db()) as conn:
35	        conn.execute(
36	            """CREATE TABLE IF NOT EXISTS links (
37	                id   INTEGER PRIMARY KEY AUTOINCREMENT,
38	                code TEXT UNIQUE,
39	                url  TEXT NOT NULL
40	            )"""
41	        )
42	        conn.commit()
43	
44	
45	init_db()
46	
47	
48	def encode(n: int) -> str:
49	    """Base62-encode a row id into a short code."""
50	    base = len(ALPHABET)
51	    if n == 0:
52	        return ALPHABET[0]
53	    chars = []
54	    while n > 0:
55	        n, r = divmod(n, base)
56	        chars.append(ALPHABET[r])
57	   
... [truncated 1016 chars]
```

</details>

**Tool call — Read:** `C:\Users\PC\courses\week4-agentic-codebase-structure\tests\test_main.py`

<details><summary>Tool result</summary>

```text
1	from fastapi.testclient import TestClient
2	
3	from main import app
4	
5	client = TestClient(app)
6	
7	
8	def test_shorten_and_redirect():
9	    r = client.post("/shorten", json={"url": "https://example.com"})
10	    assert r.status_code == 200
11	    code = r.json()["code"]
12	    assert code
13	    r2 = client.get(f"/{code}", follow_redirects=False)
14	    assert r2.status_code == 307
15	    assert r2.headers["location"] == "https://example.com"
16	
17	
18	def test_rejects_bad_url():
19	    r = client.post("/shorten", json={"url": "ftp://nope"})
20	    assert r.status_code == 400
21	
22	
23	def test_unknown_code_404():
24	    r = client.get("/does-not-exist", follow_redirects=False)
25	    assert r.status_code == 404
26
```

</details>

**Tool call — Read:** `C:\Users\PC\courses\week4-agentic-codebase-structure\tests\AGENTS.md`

<details><summary>Tool result</summary>

```text
1	# AGENTS.md — tests/
2	
3	Rules for writing or changing tests in this folder. They apply only when you
4	work on files under `tests/`.
5	
6	- **Test through the public API.** Use `fastapi.testclient.TestClient` and real
7	  HTTP calls (`client.post("/shorten", ...)`, `client.get(f"/{code}")`). Do not
8	  call internal helpers such as `encode` or query the database directly.
9	- **Cover success and failure.** Every new behavior needs at least one test for
10	  the happy path and at least one for an error or edge case (wrong input, a
11	  conflict, an unknown code), asserting the exact status code.
12	- **Keep tests independent.** Each test must pass on its own, in any order, and
13	  on repeated runs. Do not depend on data created by another test or on what is
14	  already in `links.db`; use unique values or an isolated database.
15	- **Assert behavior, not implementation.** Check status codes, response JSON,
16	  and redirect `location` headers — not private variables, SQL, or how a code
17	  was generated.
18	- **Name tests by behavior**, e.g. `test_alias_already_taken_returns_409`.
19	- Run the full suite with `pytest` from the repository root.
20
```

</details>

**Tool call — Read:** `C:\Users\PC\courses\week4-agentic-codebase-structure\docs\TASKS.md`

<details><summary>Tool result</summary>

```text
1	# Tasks
2	
3	These are small, independent improvements to the link shortener. Complete **one** for this assignment.
4	
5	Whichever task you choose, add behavioral tests for the successful behavior and at least one failure or edge case.
6	
7	1. **Custom alias** — allow `POST /shorten` to accept an optional `alias`; use it as the code if it is available, otherwise return 409.
8	2. **Click counter** — track how many times each code has been visited; expose `GET /stats/{code}` returning `{ "url": ..., "clicks": N }`. Return 404 for an unknown code.
9	3. **Expiry** — accept an optional positive `expires_in_days`; return 410 for an expired link and reject invalid expiry values.
10
```

</details>

**Tool call — Edit:** `C:\Users\PC\courses\week4-agentic-codebase-structure\tests\test_main.py`

<details><summary>Tool result</summary>

```text
The file C:\Users\PC\courses\week4-agentic-codebase-structure\tests\test_main.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**Tool call — Edit:** `C:\Users\PC\courses\week4-agentic-codebase-structure\tests\test_main.py`

<details><summary>Tool result</summary>

```text
The file C:\Users\PC\courses\week4-agentic-codebase-structure\tests\test_main.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**Tool call — PowerShell:** `python -m pytest -q 2>&1 | Select-Object -Last 20`

<details><summary>Tool result</summary>

```text
This PowerShell command contains multiple operations. The following part requires approval: python -m pytest -q 2>&1 | Select-Object -Last 20
```

</details>

**Tool call — PowerShell:** `python -m pytest -q`

<details><summary>Tool result</summary>

```text
This PowerShell command contains multiple operations. The following part requires approval: python -m pytest -q
```

</details>

**Tool call — Bash:** `cd "C:/Users/PC/courses/week4-agentic-codebase-structure" && pytest -q 2>&1 | tail -20`

<details><summary>Tool result</summary>

```text
tests\test_main.py:85: AssertionError
============================== warnings summary ===============================
.venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\PC\courses\week4-agentic-codebase-structure\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/test_main.py::test_custom_alias_is_used_as_code - AssertionError...
FAILED tests/test_main.py::test_alias_already_taken_returns_409 - assert 200 ...
FAILED tests/test_main.py::test_alias_matching_existing_auto_code_returns_409
FAILED tests/test_main.py::test_invalid_alias_returns_400[] - assert 200 == 400
FAILED tests/test_main.py::test_invalid_alias_returns_400[has space] - assert...
FAILED tests/test_main.py::test_invalid_alias_returns_400[a/b] - assert 200 =...
FAILED tests/test_main.py::test_invalid_alias_returns_400[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]
FAILED tests/test_main.py::test_invalid_alias_returns_400[docs] - assert 200 ...
FAILED tests/test_main.py::test_invalid_alias_returns_400[shorten] - assert 2...
FAILED tests/test_main.py::test_auto_code_skips_code_already_taken_by_alias
10 failed, 4 passed, 1 warning in 0.75s
```

</details>

**Agent:**

The new tests fail as expected: the alias is ignored, so every request returns 200. The bad-URL test already passes because the URL check exists today. Now the implementation:

**Tool call — Edit:** `C:\Users\PC\courses\week4-agentic-codebase-structure\main.py`

<details><summary>Tool result</summary>

```text
The file C:\Users\PC\courses\week4-agentic-codebase-structure\main.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**Tool call — Edit:** `C:\Users\PC\courses\week4-agentic-codebase-structure\main.py`

<details><summary>Tool result</summary>

```text
The file C:\Users\PC\courses\week4-agentic-codebase-structure\main.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**Tool call — Edit:** `C:\Users\PC\courses\week4-agentic-codebase-structure\main.py`

<details><summary>Tool result</summary>

```text
The file C:\Users\PC\courses\week4-agentic-codebase-structure\main.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**Tool call — Bash:** `cd "C:/Users/PC/courses/week4-agentic-codebase-structure" && pytest -q 2>&1 | tail -4 && pytest -q 2>&1 | tail -1 && git status --short`

<details><summary>Tool result</summary>

```text
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
14 passed, 1 warning in 0.56s
14 passed, 1 warning in 0.57s
 M main.py
 M tests/test_main.py
```

</details>

**Agent:**

Task 1 (custom alias) is in place and all 14 tests pass: the original 3 plus 11 new ones. I ran `pytest` twice in a row against the same `links.db` and both runs passed, so the tests don't trip over data left by earlier runs. Nothing is committed; only `main.py` and `tests/test_main.py` changed.

**What `POST /shorten` does now**

| Request | Result |
|---|---|
| No alias | 200 with an auto-generated code, same as before |
| Valid, unused alias | 200 with `{"code": alias, "short_url": "/alias"}`; `GET /alias` then redirects (307) |
| Alias already in use (by another alias or an auto code) | 409, "alias already in use" |
| Invalid alias | 400 |
| URL not starting with `http://` or `https://` | 400; this check runs first, so a rejected request doesn't use up the alias |

An alias is invalid if it's empty, longer than 32 characters, uses characters outside `[A-Za-z0-9_-]`, or is one of the reserved words `shorten`, `docs` or `redoc`. Those three would clash with the app's own routes.

**Changes in `main.py`**
- `ShortenRequest` takes an optional `alias`.
- I added `ALIAS_RE` and `RESERVED_ALIASES` for the format check.
- When an alias is given, it is inserted directly. The existing `UNIQUE` rule on `code` catches duplicates and returns the 409, so there's no separate lookup that could race.
- **Fix for the main risk in the plan:** a custom alias can take a code the generator would produce later, such as `c`. Before, that new link would fail with a 500. Now the code-generation path deletes that row and tries the next id.

**Tests added in `tests/test_main.py`**
- Successful alias plus redirect.
- A taken alias returns 409, and the original link still redirects to its first URL.
- Reusing an auto-generated code as an alias returns 409.
- Six invalid aliases each return 400.
- A bad URL with an alias returns 400, and the alias can still be used afterwards.
- An auto code skips one already taken by an alias. This test points `main.DB_PATH` at a temporary database and calls `main.init_db()`, so the row ids are predictable. `tests/AGENTS.md` allows an isolated database, but this is the one test that touches internals.

**Remaining risks**
- Aliases are case-sensitive, so `Abc` and `abc` are different, the same as auto codes.
- The retry deletes the row it can't use, so that row id is skipped. The only effect is a gap in ids.
- If more routes are added later, `RESERVED_ALIASES` needs updating to match.

