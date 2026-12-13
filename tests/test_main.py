import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)
    monkeypatch.delenv("FAIL_READY", raising=False)
    return TestClient(app)


def test_root_returns_service_and_version(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": "gitops-demo", "version": "1.2.3"}


def test_root_default_version_is_dev(client):
    assert client.get("/").json()["version"] == "dev"


def test_healthz_ok(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readyz_ok(client):
    response = client.get("/readyz")
    assert response.status_code == 200
    assert response.json() == {"ready": True}


def test_readyz_fails_when_flag_set(client, monkeypatch):
    monkeypatch.setenv("FAIL_READY", "1")
    response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json() == {"ready": False}


def test_metrics_exposed(client):
    client.get("/")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
