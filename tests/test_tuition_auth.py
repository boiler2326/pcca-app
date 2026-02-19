import os

from fastapi.testclient import TestClient

from app.main import app


def test_tuition_requires_api_key():
    client = TestClient(app)
    path = "/tuition/students/1/plan"
    expected = os.getenv("PCCA_API_KEY")

    response = client.get(path)

    if not expected:
        assert response.status_code == 500
        assert "PCCA_API_KEY" in response.json().get("detail", "")
        return

    assert response.status_code == 401

    response_with_key = client.get(path, headers={"X-API-Key": expected})
    assert response_with_key.status_code != 401
