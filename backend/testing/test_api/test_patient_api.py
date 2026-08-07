from __future__ import annotations
from fastapi.testclient import TestClient

class TestCreatePatientEndpoint:
    def test_returns_201(self, test_client: TestClient):
        r = test_client.post("/patients", json={"full_name": "Jane Smith", "age": 34, "gender": "female"})
        assert r.status_code == 201

    def test_response_contains_id(self, test_client: TestClient):
        r = test_client.post("/patients", json={"full_name": "Jane Smith", "age": 34, "gender": "female"})
        assert r.json()["id"].startswith("pat_")

    def test_response_contains_patient_data(self, test_client: TestClient):
        r    = test_client.post("/patients", json={"full_name": "Jane Smith", "age": 34, "gender": "female"})
        data = r.json()
        assert data["full_name"] == "Jane Smith"
        assert data["age"] == 34
        assert data["gender"] == "female"

    def test_with_optional_email(self, test_client: TestClient):
        r = test_client.post("/patients", json={"full_name": "Jane", "age": 34, "gender": "female", "email": "jane@example.com"})
        assert r.status_code == 201
        assert r.json()["email"] == "jane@example.com"

    def test_missing_required_field_returns_422(self, test_client: TestClient):
        r = test_client.post("/patients", json={"full_name": "Jane", "age": 34})
        assert r.status_code == 422

    def test_invalid_age_returns_422(self, test_client: TestClient):
        r = test_client.post("/patients", json={"full_name": "Jane", "age": -1, "gender": "female"})
        assert r.status_code == 422

class TestGetPatientEndpoint:
    def test_get_existing_patient(self, test_client: TestClient):
        create     = test_client.post("/patients", json={"full_name": "Alice", "age": 28, "gender": "female"})
        patient_id = create.json()["id"]
        r          = test_client.get(f"/patients/{patient_id}")
        assert r.status_code == 200
        assert r.json()["full_name"] == "Alice"

    def test_get_nonexistent_patient_returns_404(self, test_client: TestClient):
        assert test_client.get("/patients/does_not_exist").status_code == 404
