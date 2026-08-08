"""REST API dùng lại Random Forest, hệ chuyên gia và Supabase hiện tại."""

from __future__ import annotations

import os
from functools import lru_cache
from hmac import compare_digest
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.config import (
    COURSE_LABELS_VI,
    COURSES,
    HYBRID_AI_WEIGHT,
    HYBRID_EXPERT_WEIGHT,
    MAJOR_LABELS_VI,
    MAJORS,
)
from src.data_loader import get_dataset_summary, load_raw_data
from src.expert_system import ExpertSystem
from src.hybrid_engine import HybridRecommendationEngine
from src.ml_model import MajorClassifier


DEFAULT_CORS_ORIGINS = (
    "http://localhost:3000",
    "https://kbs-thuctap.vercel.app",
)


def _cors_origins() -> list[str]:
    raw = os.environ.get("CORS_ORIGINS", ",".join(DEFAULT_CORS_ORIGINS))
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return list(DEFAULT_CORS_ORIGINS) if "*" in origins else origins


app = FastAPI(
    title="KBS Tư vấn chuyên ngành API",
    version="1.0.0",
    description="API cho Random Forest, hệ chuyên gia và dữ liệu đánh giá.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Admin-Password"],
)


class RecommendationRequest(BaseModel):
    scores: dict[str, float]
    student_id: str = Field(default="", max_length=100)
    save_history: bool = False


class RuleCreateRequest(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=1000)
    conditions: list[dict[str, Any]]
    logic: str = "AND"
    action_type: str
    target_major: str
    weight: float = Field(ge=0, le=1)
    rule_family: str = Field(default="", max_length=100)
    priority: int = Field(default=0, ge=0)


class RuleUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    conditions: list[dict[str, Any]] | None = None
    logic: str | None = None
    action_type: str | None = None
    target_major: str | None = None
    weight: float | None = Field(default=None, ge=0, le=1)
    rule_family: str | None = Field(default=None, max_length=100)
    priority: int | None = Field(default=None, ge=0)
    active: bool | None = None


@lru_cache(maxsize=1)
def get_engine() -> HybridRecommendationEngine:
    return HybridRecommendationEngine(
        classifier=get_classifier(),
        expert=get_expert(),
    )


@lru_cache(maxsize=1)
def get_classifier() -> MajorClassifier:
    return MajorClassifier.load()


@lru_cache(maxsize=1)
def get_expert() -> ExpertSystem:
    return ExpertSystem()


@lru_cache(maxsize=1)
def get_summary() -> dict[str, Any]:
    """CSV huấn luyện là bất biến trong một phiên chạy nên chỉ đọc một lần."""
    return get_dataset_summary(load_raw_data())


def _comparison_from_result(result: dict[str, Any]) -> dict[str, Any]:
    """Tạo bảng đối chiếu từ lần suy luận hiện có, không chạy model lần hai."""
    expert_proba = result["expert_proba"]
    expert_only = (
        max(expert_proba, key=expert_proba.get)
        if sum(expert_proba.values()) > 0
        else None
    )
    return {
        "ai_only": result["ai_prediction"],
        "expert_only": expert_only,
        "hybrid": result["recommended_major"],
        "ai_proba": result["ai_proba"],
        "expert_proba": expert_proba,
        "hybrid_proba": result["final_proba"],
    }


def require_admin(x_admin_password: str = Header(default="")) -> None:
    expected = os.environ.get("ADMIN_PASSWORD", "")
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend chưa cấu hình ADMIN_PASSWORD.",
        )
    if not compare_digest(x_admin_password, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Mật khẩu quản trị không đúng.",
        )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/config")
def public_config() -> dict[str, Any]:
    return {
        "courses": [
            {
                "key": course,
                "label": COURSE_LABELS_VI.get(course, course),
                "min": 0,
                "max": 100,
                "step": 0.5,
                "default": 75,
            }
            for course in COURSES
        ],
        "majors": [
            {"key": major, "label": MAJOR_LABELS_VI.get(major, major)}
            for major in MAJORS
        ],
        "weights": {"ai": HYBRID_AI_WEIGHT, "expert": HYBRID_EXPERT_WEIGHT},
    }


@app.post("/api/recommendations")
def recommend(
    payload: RecommendationRequest,
    engine: HybridRecommendationEngine = Depends(get_engine),
) -> dict[str, Any]:
    try:
        result = engine.recommend(
            payload.scores,
            student_id=payload.student_id.strip(),
            save_history=payload.save_history,
        )
        comparison = _comparison_from_result(result)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"result": result, "comparison": comparison}


@app.get("/api/recommendations/history")
def recommendation_history(
    limit: int = 10,
    engine: HybridRecommendationEngine = Depends(get_engine),
) -> list[dict[str, Any]]:
    rows = engine.get_history(limit=max(1, min(limit, 100)))
    history = []
    for row in rows:
        student_id = str(row.get("student_id") or "").strip()
        if not student_id:
            masked_student_id = "Ẩn danh"
        elif len(student_id) <= 4:
            masked_student_id = f"{student_id[:1]}***"
        else:
            masked_student_id = f"{student_id[:2]}***{student_id[-2:]}"

        major = str(row.get("recommended_major") or "")
        history.append(
            {
                "id": int(row.get("id") or 0),
                "timestamp": str(row.get("timestamp") or ""),
                "student_id": masked_student_id,
                "recommended_major": major,
                "recommended_major_vi": MAJOR_LABELS_VI.get(major, major),
                "confidence": float(row.get("confidence") or 0),
            }
        )
    return history


@app.get("/api/dashboard")
def dashboard(
    classifier: MajorClassifier = Depends(get_classifier),
) -> dict[str, Any]:
    summary = get_summary()
    feature_importance = sorted(
        (
            {
                "course": course,
                "course_vi": COURSE_LABELS_VI.get(course, course),
                "importance": float(value),
            }
            for course, value in classifier.feature_importance.items()
        ),
        key=lambda item: item["importance"],
        reverse=True,
    )
    return {
        "summary": summary,
        "metrics": classifier.metrics,
        "best_params": classifier.best_params,
        "metadata": classifier.metadata,
        "feature_importance": feature_importance,
        "confusion": (
            classifier.confusion.tolist()
            if classifier.confusion is not None
            else []
        ),
        "major_labels": [MAJOR_LABELS_VI.get(major, major) for major in MAJORS],
        "major_distribution": [
            {
                "major": major,
                "major_vi": MAJOR_LABELS_VI.get(major, major),
                "count": int(summary["majors"].get(major, 0)),
            }
            for major in MAJORS
        ],
        "course_averages": [
            {
                "course": course,
                "course_vi": COURSE_LABELS_VI.get(course, course),
                "average": float(summary["score_mean_by_course"].get(course, 0)),
            }
            for course in COURSES
        ],
    }


@app.get("/api/rules", dependencies=[Depends(require_admin)])
def list_rules(expert: ExpertSystem = Depends(get_expert)) -> list[dict[str, Any]]:
    return expert.get_all_rules()


@app.post(
    "/api/rules",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_rule(
    payload: RuleCreateRequest,
    expert: ExpertSystem = Depends(get_expert),
) -> dict[str, Any]:
    rule = payload.model_dump()
    valid, message = expert.validate_rule(rule)
    if not valid:
        raise HTTPException(status_code=422, detail=message)
    rule_id = expert.add_rule(rule)
    return expert.get_rule(rule_id) or {"id": rule_id}


@app.patch("/api/rules/{rule_id}", dependencies=[Depends(require_admin)])
def update_rule(
    rule_id: int,
    payload: RuleUpdateRequest,
    expert: ExpertSystem = Depends(get_expert),
) -> dict[str, Any]:
    current = expert.get_rule(rule_id)
    if current is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy luật.")

    updates = payload.model_dump(exclude_none=True)
    active = updates.pop("active", None)
    if updates:
        candidate = {**current, **updates}
        valid, message = expert.validate_rule(candidate)
        if not valid:
            raise HTTPException(status_code=422, detail=message)
        expert.update_rule(rule_id, updates)
    if active is not None:
        try:
            expert.toggle_rule(rule_id, active)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return expert.get_rule(rule_id) or {"id": rule_id}


@app.delete(
    "/api/rules/{rule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_rule(
    rule_id: int, expert: ExpertSystem = Depends(get_expert)
) -> Response:
    if expert.get_rule(rule_id) is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy luật.")
    expert.delete_rule(rule_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
