# AGENTS.md — tests/

Rules for writing or changing tests in this folder. They apply only when you
work on files under `tests/`.

- **Test through the public API.** Use `fastapi.testclient.TestClient` and real
  HTTP calls (`client.post("/shorten", ...)`, `client.get(f"/{code}")`). Do not
  call internal helpers such as `encode` or query the database directly.
- **Cover success and failure.** Every new behavior needs at least one test for
  the happy path and at least one for an error or edge case (wrong input, a
  conflict, an unknown code), asserting the exact status code.
- **Keep tests independent.** Each test must pass on its own, in any order, and
  on repeated runs. Do not depend on data created by another test or on what is
  already in `links.db`; use unique values or an isolated database.
- **Assert behavior, not implementation.** Check status codes, response JSON,
  and redirect `location` headers — not private variables, SQL, or how a code
  was generated.
- **Name tests by behavior**, e.g. `test_alias_already_taken_returns_409`.
- Run the full suite with `pytest` from the repository root.
