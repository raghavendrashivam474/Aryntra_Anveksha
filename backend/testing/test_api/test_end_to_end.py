from __future__ import annotations
from fastapi.testclient import TestClient

class TestCompleteScreeningWorkflow:
    def test_full_workflow_all_yes_answers(self, test_client: TestClient):
        patient = test_client.post("/patients", json={"full_name": "John Workflow", "age": 45, "gender": "male", "email": "john@example.com"}).json()
        assert patient["full_name"] == "John Workflow"

        session = test_client.post("/screenings", json={"patient_id": patient["id"]}).json()
        assert session["status"] == "in_progress"

        questions = test_client.get("/questions").json()
        assert len(questions) == 10

        for q in questions:
            resp = test_client.post("/responses", json={"session_id": session["id"], "question_id": q["id"], "answer": "yes"})
            assert resp.status_code == 201
            assert resp.json()["score"] is not None

        result = test_client.post(f"/screenings/{session['id']}/complete").json()
        assert result["session"]["status"] == "completed"
        assert result["session"]["risk_level"] is not None
        assert result["assessment"]["total_score"] >= 0.0
        assert result["assessment"]["risk_level"] in ("low", "medium", "high")
        assert len(result["recommendations"]) > 0
        for rec in result["recommendations"]:
            assert rec["title"]
            assert rec["description"]
            assert rec["priority"] in ("low", "medium", "high")

    def test_full_workflow_all_no_answers_produces_low_risk(self, test_client: TestClient):
        patient_id = test_client.post("/patients", json={"full_name": "Low Risk", "age": 25, "gender": "female"}).json()["id"]
        session_id = test_client.post("/screenings", json={"patient_id": patient_id}).json()["id"]
        for q in test_client.get("/questions").json():
            test_client.post("/responses", json={"session_id": session_id, "question_id": q["id"], "answer": "no"})
        result = test_client.post(f"/screenings/{session_id}/complete").json()
        assert result["assessment"]["total_score"] == 0.0
        assert result["assessment"]["risk_level"] == "low"
        for rec in result["recommendations"]:
            assert rec["priority"] == "low"

    def test_health_check(self, test_client: TestClient):
        r = test_client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"
