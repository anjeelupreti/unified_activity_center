from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_customers_empty():
    response = client.get("/customers")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_activities_filter_by_source():
    response = client.get("/activities?source=support")
    assert response.status_code == 200

def test_sync_runs():
    response = client.post("/sync")
    assert response.status_code == 200
    assert "results" in response.json()

