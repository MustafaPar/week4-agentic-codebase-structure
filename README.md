# Starter — Link Shortener

A tiny FastAPI + SQLite service that you will make easier for a coding agent to understand and modify. The application already works; you will add repository guidance, one scoped instruction, one reusable workflow, and complete one feature.

## Setup

```bash
pip install -r requirements.txt
pytest                       # 14 tests should pass (3 original + 11 for the custom alias)
uvicorn main:app --reload    # http://localhost:8000  (docs at /docs)
```

## Try it

```bash
curl -X POST localhost:8000/shorten -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com"}'
# -> {"code":"b","short_url":"/b"}  then GET localhost:8000/<code> redirects
```

## Files

- `main.py` — the app (`POST /shorten`, `GET /{code}`)
- `tests/test_main.py` — the existing pytest suite
- `AGENTS.md`, `tests/AGENTS.md`, `.claude/skills/implement-feature/SKILL.md` — guidance for coding agents
- `docs/TASKS.md` — choose one feature to implement (Task 1, custom alias, is implemented)
- `docs/sessions/` — Plan, Implement, and Review session transcripts
- `writeup.md` — assignment reflection

Start by running the existing tests, then read all three files before adding agent guidance.
