from fastapi.testclient import TestClient

from backend.main import (
    DEFAULT_CORS_ORIGINS,
    _comparison_from_result,
    _cors_origins,
    app,
    get_engine,
)
from src.config import COURSES


client = TestClient(app)


def test_cors_wildcard_falls_back_to_known_frontends(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "*")
    assert _cors_origins() == list(DEFAULT_CORS_ORIGINS)


def test_comparison_has_no_expert_winner_when_expert_scores_are_zero():
    result = {
        "ai_prediction": "DATA SCIENCE",
        "recommended_major": "DATA SCIENCE",
        "ai_proba": {"DATA SCIENCE": 1.0},
        "expert_proba": {"DATA SCIENCE": 0.0},
        "final_proba": {"DATA SCIENCE": 1.0},
        "fired_rules": [{"action_type": "exclude"}],
    }

    assert _comparison_from_result(result)["expert_only"] is None


def test_health_and_public_config():
    assert client.get("/health").json() == {"status": "ok"}

    response = client.get("/api/config")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["courses"]) == 14
    assert len(payload["majors"]) == 7
    assert payload["weights"]["ai"] + payload["weights"]["expert"] == 1


def test_recommendation_returns_top_three():
    response = client.post(
        "/api/recommendations",
        json={
            "scores": {course: 75 for course in COURSES},
            "student_id": "",
            "save_history": False,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["result"]["top_recommendations"]) == 3
    assert len(payload["result"]["ranking"]) == 7
    assert payload["comparison"]["hybrid"]


def test_dashboard_returns_model_and_dataset_data():
    response = client.get("/api/dashboard")

    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]["total_students"] > 0
    assert len(payload["major_distribution"]) == 7
    assert len(payload["course_averages"]) == 14


def test_history_returns_only_masked_summary():
    class FakeEngine:
        def get_history(self, limit: int):
            assert limit == 10
            return [
                {
                    "id": 1,
                    "timestamp": "2026-08-02 10:30:00",
                    "student_id": "SV2026001",
                    "recommended_major": "DATA SCIENCE",
                    "confidence": 0.72,
                    "scores": {"Operating System": 80},
                }
            ]

    app.dependency_overrides[get_engine] = lambda: FakeEngine()
    try:
        response = client.get("/api/recommendations/history?limit=10")
    finally:
        app.dependency_overrides.pop(get_engine, None)

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "timestamp": "2026-08-02 10:30:00",
            "student_id": "SV***01",
            "recommended_major": "DATA SCIENCE",
            "recommended_major_vi": "Khoa học Dữ liệu",
            "confidence": 0.72,
        }
    ]


def test_rules_require_admin_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "test-password")

    response = client.get("/api/rules")
    assert response.status_code == 401

    response = client.get(
        "/api/rules", headers={"X-Admin-Password": "wrong-password"}
    )
    assert response.status_code == 401
