from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def unique_alias() -> str:
    return uuid4().hex[:8]


def test_shorten_and_redirect():
    r = client.post("/shorten", json={"url": "https://example.com"})
    assert r.status_code == 200
    code = r.json()["code"]
    assert code
    r2 = client.get(f"/{code}", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.com"


def test_rejects_bad_url():
    r = client.post("/shorten", json={"url": "ftp://nope"})
    assert r.status_code == 400


def test_unknown_code_404():
    r = client.get("/does-not-exist", follow_redirects=False)
    assert r.status_code == 404


def test_custom_alias_is_used_as_code():
    alias = unique_alias()
    r = client.post("/shorten", json={"url": "https://example.com/a", "alias": alias})
    assert r.status_code == 200
    assert r.json() == {"code": alias, "short_url": f"/{alias}"}
    r2 = client.get(f"/{alias}", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.com/a"


def test_alias_already_taken_returns_409():
    alias = unique_alias()
    r = client.post("/shorten", json={"url": "https://first.example", "alias": alias})
    assert r.status_code == 200
    r2 = client.post("/shorten", json={"url": "https://second.example", "alias": alias})
    assert r2.status_code == 409
    r3 = client.get(f"/{alias}", follow_redirects=False)
    assert r3.headers["location"] == "https://first.example"


def test_alias_matching_existing_auto_code_returns_409():
    code = client.post("/shorten", json={"url": "https://example.com"}).json()["code"]
    r = client.post("/shorten", json={"url": "https://other.example", "alias": code})
    assert r.status_code == 409


@pytest.mark.parametrize("alias", ["", "has space", "a/b", "x" * 33, "docs", "shorten"])
def test_invalid_alias_returns_400(alias):
    r = client.post("/shorten", json={"url": "https://example.com", "alias": alias})
    assert r.status_code == 400


def test_alias_with_bad_url_returns_400_and_alias_stays_free():
    alias = unique_alias()
    r = client.post("/shorten", json={"url": "ftp://nope", "alias": alias})
    assert r.status_code == 400
    r2 = client.post("/shorten", json={"url": "https://example.com", "alias": alias})
    assert r2.status_code == 200


def test_auto_code_skips_code_already_taken_by_alias(tmp_path, monkeypatch):
    # Isolated DB so row ids are predictable: the alias takes row 1, and the
    # next auto code would naturally be "c" (row 2).
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "links.db")
    main.init_db()
    assert client.post("/shorten", json={"url": "https://alias.example", "alias": "c"}).status_code == 200
    r = client.post("/shorten", json={"url": "https://auto.example"})
    assert r.status_code == 200
    code = r.json()["code"]
    assert code != "c"
    assert client.get(f"/{code}", follow_redirects=False).headers["location"] == "https://auto.example"
    assert client.get("/c", follow_redirects=False).headers["location"] == "https://alias.example"
