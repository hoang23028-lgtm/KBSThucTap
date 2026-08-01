"""Bộ suy diễn lai tối ưu: Random Forest + Hệ chuyên gia + Caching."""

from __future__ import annotations

from typing import Any

from src.config import (
    COURSE_LABELS_VI,
    HYBRID_AI_WEIGHT,
    HYBRID_EXPERT_WEIGHT,
    MAJOR_LABELS_VI,
    MAJORS,
)
from src.cache import prediction_cache
from src.database import open_db
from src.expert_system import ExpertSystem
from src.formatting import format_number
from src.ml_model import MajorClassifier


class HybridRecommendationEngine:
    def __init__(
        self,
        classifier: MajorClassifier | None = None,
        expert: ExpertSystem | None = None,
    ):
        self.classifier = classifier or MajorClassifier.load()
        self.expert = expert or ExpertSystem()
        
        self.history_db = open_db(rules=False)

    def _combine(
        self,
        ai_proba: dict[str, float],
        expert_proba: dict[str, float],
        *,
        apply_expert: bool = True,
    ) -> dict[str, float]:
        """Kết hợp khi hệ chuyên gia có bằng chứng và đồng thuận với AI."""
        ai_top = max(ai_proba, key=ai_proba.get)
        expert_total = sum(expert_proba.values())
        expert_top = max(expert_proba, key=expert_proba.get) if expert_total else None
        use_expert = apply_expert and expert_top == ai_top

        combined = {}
        for major in MAJORS:
            ai_p = ai_proba.get(major, 0.0)
            ex_p = expert_proba.get(major, 0.0)
            combined[major] = (
                HYBRID_AI_WEIGHT * ai_p + HYBRID_EXPERT_WEIGHT * ex_p
                if use_expert
                else ai_p
            )

        total = sum(combined.values())
        if total > 0:
            combined = {k: round(v / total, 4) for k, v in combined.items()}
        return combined

    def recommend(
        self, scores: dict, student_id: str = "", save_history: bool = True
    ) -> dict[str, Any]:
        """
        Gợi ý chuyên ngành với caching.
        
        Args:
            scores: dict với điểm các môn học
            student_id: ID sinh viên (optional)
            save_history: có lưu vào history không
        
        Returns:
            dict với gợi ý, xác suất, lời giải thích, ...
        """
        # Kiểm tra cache trước
        cached_result = prediction_cache.get(scores)
        if cached_result is not None:
            if save_history:
                self._save_history(student_id, scores, cached_result)
            return cached_result

        # Không có cache → tính toán
        ai_proba = self.classifier.predict_proba(scores)
        expert_proba, fired_rules = self.expert.infer(scores)
        final_proba = self._combine(ai_proba, expert_proba)
        expert_top = (
            max(expert_proba, key=expert_proba.get)
            if sum(expert_proba.values())
            else None
        )
        expert_applied = expert_top == max(ai_proba, key=ai_proba.get)

        ranked = sorted(final_proba.items(), key=lambda x: x[1], reverse=True)
        top_major = ranked[0][0]
        ranking_margin = ranked[0][1] - ranked[1][1]
        evidence_status = (
            "moderate"
            if expert_applied and ranking_margin >= 0.05
            else "weak"
        )
        top_recommendations = [
            {
                "rank": index,
                "major": major,
                "major_vi": MAJOR_LABELS_VI.get(major, major),
                "final_score": final_proba[major],
                "ai_score": ai_proba.get(major, 0),
                "expert_score": expert_proba.get(major, 0),
            }
            for index, (major, _) in enumerate(ranked[:3], start=1)
        ]
        top_features = self.classifier.get_top_features(scores, top_n=3)

        explanations = self._build_explanations(
            top_major,
            ai_proba,
            expert_proba,
            final_proba,
            fired_rules,
            top_features,
            expert_applied,
        )

        result = {
            "recommended_major": top_major,
            "recommended_major_vi": MAJOR_LABELS_VI.get(top_major, top_major),
            "confidence": final_proba[top_major],
            "ranking_margin": round(ranking_margin, 4),
            "evidence_status": evidence_status,
            "evidence_message": (
                "AI và ít nhất một luật đã đạt chuẩn cùng đồng thuận; vẫn cần đối chiếu sở thích và mục tiêu nghề nghiệp."
                if evidence_status == "moderate"
                else "Bằng chứng chưa đủ để kết luận một ngành duy nhất; chỉ sử dụng Top-3 làm danh sách trao đổi với cố vấn."
            ),
            "top_recommendations": top_recommendations,
            "score_label": "Điểm kết hợp chưa hiệu chỉnh xác suất",
            "ranking": [
                {
                    "major": m,
                    "major_vi": MAJOR_LABELS_VI.get(m, m),
                    "final_score": final_proba[m],
                    "ai_score": ai_proba.get(m, 0),
                    "expert_score": expert_proba.get(m, 0),
                }
                for m, _ in ranked
            ],
            "ai_prediction": max(ai_proba, key=ai_proba.get),
            "ai_proba": ai_proba,
            "expert_proba": expert_proba,
            "final_proba": final_proba,
            "fired_rules": fired_rules,
            "expert_applied": expert_applied,
            "input_warnings": self.classifier.get_input_warnings(scores),
            "explanations": explanations,
            "top_features": [
                {
                    "course": c,
                    "course_vi": COURSE_LABELS_VI.get(c, c),
                    "score": s,
                    "importance": imp,
                }
                for c, s, imp in top_features
            ],
        }

        # Cache result trước khi save history
        prediction_cache.set(scores, result)

        if save_history:
            self._save_history(student_id, scores, result)

        return result

    def _build_explanations(
        self,
        top_major: str,
        ai_proba: dict,
        expert_proba: dict,
        final_proba: dict,
        fired_rules: list,
        top_features: list,
        expert_applied: bool,
    ) -> list[str]:
        """Xây dựng lời giải thích cho gợi ý."""
        lines = []
        ai_pct = ai_proba.get(top_major, 0) * 100
        ex_pct = expert_proba.get(top_major, 0) * 100
        final_pct = final_proba.get(top_major, 0) * 100

        lines.append(
            f"AI Random Forest dự đoán {MAJOR_LABELS_VI.get(top_major, top_major)} "
            f"với điểm mô hình {format_number(ai_pct, 1)}%. Điểm này chưa hiệu chỉnh xác suất."
        )

        relevant_rules = [r for r in fired_rules if r["target_major"] == top_major]
        if relevant_rules:
            rule_names = ", ".join(f"Luật #{r['rule_id']}: {r['name']}" for r in relevant_rules)
            if expert_applied:
                lines.append(
                    f"Hệ chuyên gia đồng thuận qua {len(relevant_rules)} luật: "
                    f"{rule_names}. Điểm chuyên gia {format_number(ex_pct, 1)}% được dùng để hỗ trợ."
                )
            else:
                lines.append(
                    f"Có {len(relevant_rules)} luật liên quan: {rule_names}. Tuy nhiên luật "
                    "không được trộn vì hệ chuyên gia không đồng thuận với dự đoán AI."
                )
        else:
            lines.append(
                f"Hệ chuyên gia không kích hoạt luật trực tiếp cho ngành này. Đóng góp chuyên gia {format_number(ex_pct, 1)}%."
            )

        feat_desc = ", ".join(
            f"{COURSE_LABELS_VI.get(c, c)} {s:.0f} điểm" for c, s, _ in top_features
        )
        lines.append(
            f"Các môn có tầm quan trọng toàn cục cao trong Random Forest: {feat_desc}. "
            "Đây không phải mức đóng góp riêng cho dự đoán này."
        )

        if expert_applied:
            method = (
                f"{HYBRID_AI_WEIGHT*100:.0f}% AI + "
                f"{HYBRID_EXPERT_WEIGHT*100:.0f}% Chuyên gia"
            )
        else:
            method = "AI; luật chỉ dùng làm thông tin tham khảo do không đồng thuận"
        lines.append(
            f"Kết quả theo phương pháp {method}: {format_number(final_pct, 1)}% cho "
            f"{MAJOR_LABELS_VI.get(top_major, top_major)}. "
            "Đây là điểm xếp hạng, không phải xác suất đã hiệu chỉnh."
        )

        exclude_rules = [r for r in fired_rules if r["action_type"] == "exclude"]
        if exclude_rules:
            excluded = ", ".join(
                MAJOR_LABELS_VI.get(r["target_major"], r["target_major"]) for r in exclude_rules
            )
            lines.append(f"Các ngành bị loại trừ bởi luật chuyên gia: {excluded}.")

        return lines

    def _save_history(self, student_id: str, scores: dict, result: dict) -> None:
        """Lưu lịch sử gợi ý vào database đã cấu hình."""
        self.history_db.insert(
            {
                "student_id": student_id,
                "scores": scores,
                "recommended_major": result["recommended_major"],
                "confidence": result["confidence"],
                "ranking": result["ranking"],
                "fired_rules": result["fired_rules"],
                "explanations": result["explanations"],
            }
        )

    def get_cache_stats(self) -> dict:
        """Lấy thống kê cache."""
        return {
            "prediction_cache": prediction_cache.stats(),
        }

    def clear_cache(self) -> None:
        """Xóa cache."""
        prediction_cache.clear()

    def get_history(self, limit: int = 50) -> list[dict]:
        """Lấy lịch sử gợi ý (mới nhất trước)."""
        return self.history_db.all(limit=limit)

    def compare_methods(self, scores: dict) -> dict:
        """So sánh 3 phương pháp: chỉ AI, chỉ chuyên gia, lai."""
        ai_proba = self.classifier.predict_proba(scores)
        expert_proba, fired_rules = self.expert.infer(scores)
        hybrid_proba = self._combine(ai_proba, expert_proba)
        expert_only = (
            max(expert_proba, key=expert_proba.get) if fired_rules else None
        )

        return {
            "ai_only": max(ai_proba, key=ai_proba.get),
            "expert_only": expert_only,
            "hybrid": max(hybrid_proba, key=hybrid_proba.get),
            "ai_proba": ai_proba,
            "expert_proba": expert_proba,
            "hybrid_proba": hybrid_proba,
        }
