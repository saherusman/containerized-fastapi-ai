import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_ready(client):
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_create_and_list_document(client):
    response = client.post(
        "/documents/",
        json={
            "title": "Docker Testing",
            "content": "Docker containers package applications.",
        },
    )
    assert response.status_code == 201

    document = response.json()
    listing = client.get("/documents/")

    assert listing.status_code == 200
    assert any(item["id"] == document["id"] for item in listing.json())


def test_keyword_search(client):
    response = client.post(
        "/search",
        json={"query": "Docker", "limit": 5},
    )
    assert response.status_code == 200
    assert len(response.json()["results"]) > 0


def test_semantic_search(client):
    response = client.post(
        "/search/semantic",
        json={"query": "container technology", "limit": 5},
    )
    assert response.status_code == 200
    assert len(response.json()["results"]) > 0
