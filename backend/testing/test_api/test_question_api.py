from __future__ import annotations
from fastapi.testclient import TestClient

class TestGetQuestionsEndpoint:
    def test_returns_200(self, test_client: TestClient):
        assert test_client.get("/questions").status_code == 200

    def test_returns_list(self, test_client: TestClient):
        assert isinstance(test_client.get("/questions").json(), list)

    def test_returns_ten_questions(self, test_client: TestClient):
        assert len(test_client.get("/questions").json()) == 10

    def test_questions_have_required_fields(self, test_client: TestClient):
        for q in test_client.get("/questions").json():
            for field in ("id", "question", "category", "answer_type", "weight", "order"):
                assert field in q

    def test_questions_ordered_by_order_field(self, test_client: TestClient):
        orders = [q["order"] for q in test_client.get("/questions").json()]
        assert orders == sorted(orders)

    def test_seed_is_idempotent(self, test_client: TestClient):
        test_client.get("/questions")
        test_client.get("/questions")
        assert len(test_client.get("/questions").json()) == 10
