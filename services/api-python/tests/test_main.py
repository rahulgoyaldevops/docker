from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_healthz():
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_readyz():
    resp = client.get("/readyz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready"}


def test_runtime_posture_fields():
    resp = client.get("/api/v1/info")
    assert resp.status_code == 200
    body = resp.json()
    assert body["service"] == "api-python"
    assert "version" in body
    assert "uid" in body
    assert "read_only_rootfs" in body
