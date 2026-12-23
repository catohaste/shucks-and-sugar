"""Tests for the web API, using the real word list."""

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_pattern():
    response = client.get("/api/pattern", params={"q": "a-e-t"})
    assert response.status_code == 200
    body = response.json()
    assert {"word": "agent", "level": 20} in body["results"]
    assert body["total"] == len(body["results"])


def test_anagram():
    response = client.get("/api/anagram", params={"q": "listen"})
    assert response.status_code == 200
    found = [result["word"] for result in response.json()["results"]]
    assert "silent" in found
    assert "listen" not in found


def test_nothing_found_is_not_an_error():
    response = client.get("/api/anagram", params={"q": "zzzzz"})
    assert response.status_code == 200
    assert response.json() == {"total": 0, "results": []}


def test_limit_shortens_the_list_but_not_the_total():
    body = client.get("/api/pattern", params={"q": "-----", "limit": 3}).json()
    assert len(body["results"]) == 3
    assert body["total"] > 1000


@pytest.mark.parametrize("path", ["/api/pattern", "/api/anagram"])
def test_unusable_text_gets_a_helpful_message(path):
    response = client.get(path, params={"q": "a1"})
    assert response.status_code == 400
    assert "Use only letters" in response.json()["detail"]


@pytest.mark.parametrize("params", [{}, {"q": ""}, {"q": "a" * 51}, {"q": "cat", "limit": 0}])
def test_requests_that_do_not_fit_are_refused(params):
    assert client.get("/api/pattern", params=params).status_code == 422
