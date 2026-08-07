from __future__ import annotations
from fastapi.testclient import TestClient

def create_patient(client, name="Jane Smith"):
    r = client.post("/patients", json={"full_name": name, "age": 34, "gender": "female"})
    assert r.status_code == 201
    return r.json()["id"]

def create_screening(client, patient_id):
    r = client.post("/screenings", json={"patient_id": patient_id})
    assert r.status_code == 201
    return r.json()["id"]

class TestCreateScreeningEndpoint:
    def test_returns_201(self, test_client: TestClient):
        r = test_client.post("/screenings", json={"patient_id": create_patient(test_client)})
        assert r.status_code == 201

    def test_response_contains_session_id(self, test_client: TestClient):
        r = test_client.post("/screenings", json={"patient_id": create_patient(test_client)})
        assert r.json()["id"].startswith("ses_")

    def test_status_is_in_progress(self, test_client: TestClient):
        r = test_client.post("/screenings", json={"patient_id": create_patient(test_client)})
        assert r.json()["status"] == "in_progress"

    def test_nonexistent_patient_returns_404(self, test_client: TestClient):
        assert test_client.post("/screenings", json={"patient_id": "does_not_exist"}).status_code == 404

class TestGetScreeningEndpoint:
    def test_get_existing_session(self, test_client: TestClient):
        pid = create_patient(test_client)
        sid = create_screening(test_client, pid)
        r   = test_client.get(f"/screenings/{sid}")
        assert r.status_code == 200
        assert r.json()["id"] == sid

    def test_get_nonexistent_session_returns_404(self, test_client: TestClient):
        assert test_client.get("/screenings/does_not_exist").status_code == 404

class TestCompleteScreeningEndpoint:
    def _full_workflow(self, client):
        pid = create_patient(client)
        sid = create_screening(client, pid)
        for q in client.get("/questions").json():
            client.post("/responses", json={"session_id": sid, "question_id": q["id"], "answer": "yes"})
        return sid

    def test_complete_returns_200(self, test_client: TestClient):
        sid = self._full_workflow(test_client)
        assert test_client.post(f"/screenings/{sid}/complete").status_code == 200

    def test_result_contains_session(self, test_client: TestClient):
        sid    = self._full_workflow(test_client)
        result = test_client.post(f"/screenings/{sid}/complete").json()
        assert result["session"]["status"] == "completed"

    def test_result_contains_assessment(self, test_client: TestClient):
        sid    = self._full_workflow(test_client)
        result = test_client.post(f"/screenings/{sid}/complete").json()
        assert "risk_level" in result["assessment"]
        assert "total_score" in result["assessment"]

    def test_result_contains_recommendations(self, test_client: TestClient):
        sid    = self._full_workflow(test_client)
        result = test_client.post(f"/screenings/{sid}/complete").json()
        assert len(result["recommendations"]) > 0

    def test_complete_nonexistent_session_returns_404(self, test_client: TestClient):
        assert test_client.post("/screenings/does_not_exist/complete").status_code == 404

    def test_complete_twice_returns_400(self, test_client: TestClient):
        sid = self._full_workflow(test_client)
        test_client.post(f"/screenings/{sid}/complete")
        assert test_client.post(f"/screenings/{sid}/complete").status_code == 400
