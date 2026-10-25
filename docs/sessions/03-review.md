# Stage 3 — Review (no edits)

> Real headless Claude Code session (`claude -p`), converted from its stream-json log.
> The prompt and the agent's text are verbatim. Each tool call is shown by tool name and its
> main argument (command or file path); edit contents are not shown — see the git history for
> the actual code changes. Tool results are in collapsed blocks, cut at 1,500 characters where
> marked `[truncated N chars]`, with triple backticks replaced by `ʼʼʼ` so the Markdown renders.
> Model: `claude-opus-5-5` · permission mode: `plan` · turns: 3 · duration: 43s · error: False

**Prompt:**

> This is the REVIEW stage. Do not edit any files. Review the uncommitted change for Task 1 (Custom alias) in docs/TASKS.md: run git diff HEAD -- main.py tests/ to see it, and check it against the task, the root AGENTS.md (product boundaries, keep it simple), and tests/AGENTS.md (testing rules). You may run pytest. Check correctness, edge cases, test quality (success and failure coverage, independence, behavior over implementation), and unnecessary complexity. End your answer with a line that is exactly ACCEPT or REVISE, followed by a short explanation and, for REVISE, the specific findings to fix.

**Tool call — Bash:** `cd C:/Users/PC/courses/week4-agentic-codebase-structure && git diff HEAD -- main.py tests/ && cat docs/TASKS.md tests/AGENTS.md && cat main.py`

<details><summary>Tool result</summary>

```text
diff --git a/main.py b/main.py
index 06e3a65..331ee99 100644
--- a/main.py
+++ b/main.py
@@ -9,6 +9,7 @@ Run:
 Test:
     pytest
 """
+import re
 import sqlite3
 import string
 from contextlib import closing
@@ -20,6 +21,8 @@ from pydantic import BaseModel
 
 DB_PATH = Path(__file__).parent / "links.db"
 ALPHABET = string.ascii_letters + string.digits
+ALIAS_RE = re.compile(r"[A-Za-z0-9_-]{1,32}")
+RESERVED_ALIASES = {"shorten", "docs", "redoc"}  # would clash with app routes
 
 app = FastAPI(title="Link Shortener")
 
@@ -59,17 +62,38 @@ def encode(n: int) -> str:
 
 class ShortenRequest(BaseModel):
     url: str
+    alias: str | None = None
 
 
 @app.post("/shorten")
 def shorten(req: ShortenRequest):
     if not req.url.startswith(("http://", "https://")):
         raise HTTPException(status_code=400, detail="url must start with http:// or https://")
+    if req.alias is not None and (
+        not ALIAS_RE.fullmatch(req.alias) or req.alias in RESERVED_ALIASES
+    ):
+        raise HTTPException(
+            status_code=400,
+            detail="alias must be 1-32 characters of A-Z, a-z, 0-9, _ or - and not a reserved word",
+        )
     with closing(get_db()) as conn:
-        cur = conn.execute("INSERT INTO links (url) VALUES (?)", (req.url,))
-        row_id = cur.lastrowid
-        code = encode(row_id)
-        conn.execute("UPDATE links SET code = ? WHERE id = ?", (code, row_id))
+        if req.alias is not None:
+            code = req.alias
+            try:

... [truncated 9261 chars]
```

</details>

**Tool call — Bash:** `cd C:/Users/PC/courses/week4-agentic-codebase-structure && python -m pytest -q 2>&1 | tail -5 && python -m pytest -q -p no:randomly 2>&1 | tail -2 && python -m pytest -q tests/test_main.py::test_auto_code_skips_code_already_taken_by_alias 2>&1 | tail -2`

<details><summary>Tool result</summary>

```text
  C:\Users\PC\courses\week4-agentic-codebase-structure\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
14 passed, 1 warning in 0.57s
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
14 passed, 1 warning in 0.56s
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
1 passed, 1 warning in 0.45s
```

</details>

**Agent:**

## Review: Task 1, custom alias

I ran `pytest` twice and got 14 passed both times. The collision test also passes when run on its own. I didn't edit any files.

### Does it do what the task asks?
- **Alias used as the code:** `alias` is optional (`str | None = None`), so leaving it out or sending `null` keeps the old behavior. When it's given, it's stored directly as the `code`, and the response is `{"code": alias, "short_url": "/alias"}`.
- **409 when the alias is taken:** this comes from the `UNIQUE` constraint on `code` (the `IntegrityError` is caught), so there's no separate check-then-insert race. It works both for an alias someone already chose and for an alias that matches an auto-generated code. The original link is left alone.
- **A real collision is also handled.** An alias such as `c` can take a code that a later auto-generated link would have used. The retry loop deletes the conflicting row and moves to the next row id. Because the table uses `AUTOINCREMENT`, row ids are never reused, so the loop always finishes. Without this fix, that request would crash with a 500 error.
- **Validation:** an alias must be 1–32 characters from `[A-Za-z0-9_-]`, and `shorten`, `docs` and `redoc` are reserved. This goes a bit beyond the task, but it's justified: an alias like `a/b` or `docs` would never reach the redirect route. `openapi.json` is already rejected because it contains a dot. Invalid aliases get a 400 with a clear `detail`, which matches the existing style.
- **Order of checks:** the URL is checked first, so a bad URL never uses up the alias. A test covers this.

### Root AGENTS.md (scope and simplicity)
- It only uses plain `sqlite3`, a Pydantic model and `HTTPException`. There are no new dependencies and no restructuring. The only import added is the standard-library `re`.
- The amount of code fits the job. The retry loop is the only less obvious part, and it's needed and has a comment.

### tests/AGENTS.md (testing rules)
- **Public API only:** all tests use `TestClient` over HTTP. Nothing queries SQL or calls `encode`.
- **Success and failure cases:** there's a success test (code, response JSON, redirect `location`). Failure tests cover 409 for a taken alias, 409 for an alias that matches an auto code, 400 for six kinds of invalid alias, and a bad URL that leaves the alias free. Every test asserts the exact status code.
- **Independence:** aliases are unique (`uuid4().hex[:8]`), and the collision test uses its own database (`tmp_path` plus `monkeypatch` on `DB_PATH`), which the rules allow. Tests pass on repeated runs and on their own.
- **Names describe behavior,** as the rules ask.

### Minor points (none block acceptance)
1. The collision test picks alias `c` because it knows `encode(2) == "c"` in a fresh database, so it depends a little on how codes are generated. But its assertions only check behavior, and it's the only way to force the collision through the API.
2. `test_invalid_alias_returns_400` doesn't check the `detail` message. That's fine, since the rules only require the status code.
3. Style nit: `raise HTTPException(...) from None` in the 409 branch would make tracebacks cleaner.

ACCEPT. The change meets Task 1 with a small change in the existing style, handles the collision between aliases and auto-generated codes correctly, and its tests cover success and failure through the public API, are independent, and all pass.

