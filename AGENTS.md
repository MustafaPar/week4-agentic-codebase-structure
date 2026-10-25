# AGENTS.md — Link Shortener

Guidance for coding agents working in this repository. Read this first.

## What this is

A tiny FastAPI + SQLite service that turns long `http(s)` URLs into short codes
and redirects visitors from a short code to the original URL.

- `POST /shorten` with `{"url": "https://..."}` returns `{"code": ..., "short_url": "/<code>"}`.
  An optional `alias` (1–32 chars of `A-Z a-z 0-9 _ -`, not `shorten`/`docs`/`redoc`)
  becomes the code; a taken alias returns `409`, an invalid alias or URL returns `400`.
- `GET /{code}` returns a `307` redirect, or `404` for an unknown code.

## Where things are

| Path | Purpose |
|---|---|
| `main.py` | The whole app: DB setup, base62 `encode`, request model, both routes |
| `tests/` | pytest suite (has its own `AGENTS.md` with testing rules) |
| `docs/TASKS.md` | The backlog of small features to choose from |
| `links.db` | Local SQLite file created at runtime; git-ignored, never commit it |

## Commands

```bash
pip install -r requirements.txt   # install
pytest                            # run all tests (must pass before you finish)
uvicorn main:app --reload         # run locally at http://localhost:8000 (docs at /docs)
```

## Product boundaries

In scope: creating short codes for `http://` / `https://` URLs, redirecting, and
the small features listed in `docs/TASKS.md`.

Out of scope unless a task explicitly asks for it:
- user accounts, auth, or API keys
- a frontend, dashboards, or analytics beyond what a task specifies
- new services or dependencies (Redis, Postgres, queues, ORMs)
- splitting `main.py` into packages or other restructuring

Keep changes small and in the existing style: plain `sqlite3`, Pydantic request
models, and `HTTPException` with a clear `detail` for errors.

## Change workflow

1. **Understand** — read the task, `main.py`, and the related tests.
2. **Test** — add a failing behavioral test for the new behavior.
3. **Implement** — make the smallest change in `main.py` that passes it.
4. **Verify** — run `pytest`; all old and new tests must pass. Summarize what
   changed and any remaining risks.

For feature work, use the `implement-feature` skill
(`.claude/skills/implement-feature/SKILL.md`), which encodes this workflow.
