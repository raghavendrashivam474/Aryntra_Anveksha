from __future__ import annotations
from fastapi.testclient import TestClient

def setup_session(client):
    patient   = client.post("/patients", json={"full_name": "Test", "age": 30, "gender": "male"}).json()
    session   = client.post("/screenings", json={"patient_id": patient["id"]}).json()
    questions = client.get("/questions").json()
    return session["id"], questions

class TestSubmitResponseEndpoint:
    def test_returns_201(self, test_client: TestClient):
        sid, questions = setup_session(test_client)
        r = test_client.post("/responses", json={"session_id": sid, "question_id": questions[0]["id"], "answer": "yes"})
        assert r.status_code == 201

    def test_response_contains_score(self, test_client: TestClient):
        sid, questions = setup_session(test_client)
        r = test_client.post("/responses", json={"session_id": sid, "question_id": questions[0]["id"], "answer": "yes"})
        assert r.json()["score"] is not None

    def test_response_contains_answer(self, test_client: TestClient):
        sid, questions = setup_session(test_client)
        r = test_client.post("/responses", json={"session_id": sid, "question_id": questions[0]["id"], "answer": "no"})
        assert r.json()["answer"] == "no"

    def test_nonexistent_session_returns_404(self, test_client: TestClient):
        _, questions = setup_session(test_client)
        r = test_client.post("/responses", json={"session_id": "does_not_exist", "question_id": questions[0]["id"], "answer": "yes"})
        assert r.status_code == 404

    def test_empty_answer_returns_422(self, test_client: TestClient):
        sid, questions = setup_session(test_client)
        r = test_client.post("/responses", json={"session_id": sid, "question_id": questions[0]["id"], "answer": ""})
        assert r.status_code == 422
