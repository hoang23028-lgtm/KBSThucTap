"""Trang gợi ý chuyên ngành cho sinh viên."""

import utils  # noqa: F401

import re

import pandas as pd
import streamlit as st

from src.config import COURSE_LABELS_VI, COURSES, MAJOR_LABELS_VI
from src.formatting import format_number, format_percent
from src.hybrid_engine import HybridRecommendationEngine
from utils.charts import method_comparison_chart, recommendation_bar_chart
from utils.ui import apply_theme, hero, result_panel, section_title

st.set_page_config(page_title="Gợi ý chuyên ngành", page_icon="", layout="wide")

apply_theme()

hero(
    "Gợi ý chuyên ngành",
    "Nhập điểm các môn học cốt lõi để hệ thống so sánh tín hiệu từ mô hình AI và luật chuyên gia.",
    "Tư vấn học tập có giải thích",
)


@st.cache_resource
def get_engine():
    return HybridRecommendationEngine()


engine = get_engine()


def clean_display_text(text: str) -> str:
    """Loại bỏ icon và cụm trong ngoặc khi hiển thị giải thích."""
    text = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "", str(text))
    text = re.sub(r"\([^()]*\)", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    text = text.replace("**", "")
    return text.strip()


def render_score_inputs(default_scores: dict | None = None) -> dict:
    default_scores = default_scores or {c: 75.0 for c in COURSES}
    scores = {}
    cols = st.columns(2)
    for i, course in enumerate(COURSES):
        label = COURSE_LABELS_VI.get(course, course)
        with cols[i % 2]:
            scores[course] = st.slider(
                label,
                min_value=0.0,
                max_value=100.0,
                value=float(default_scores.get(course, 75.0)),
                step=0.5,
                format="%g",
                key=f"score_{course}",
            )
    return scores


with st.sidebar:
    st.header("Thông tin phiên gợi ý")
    student_id = st.text_input("Mã sinh viên (tùy chọn)", value="", placeholder="VD: SV2024001")
    save_history = st.checkbox(
        "Lưu lịch sử gợi ý",
        value=False,
        help="Chỉ bật khi sinh viên đồng ý lưu bộ điểm và kết quả.",
    )

section_title("Bảng điểm đầu vào")
scores = render_score_inputs()

if st.button("Phân tích và gợi ý chuyên ngành", type="primary", use_container_width=True):
    with st.spinner("Đang suy diễn (AI + Hệ chuyên gia)..."):
        try:
            result = engine.recommend(
                scores,
                student_id=student_id,
                save_history=save_history,
            )
            comparison = engine.compare_methods(scores)
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

    st.session_state["last_result"] = result
    st.session_state["last_comparison"] = comparison

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    comparison = st.session_state.get("last_comparison", {})

    st.divider()
    for warning in result.get("input_warnings", []):
        st.warning(warning)

    st.subheader("Top 3 chuyên ngành có điểm xếp hạng cao nhất")
    top_three = result.get("top_recommendations", result["ranking"][:3])
    result_columns = st.columns(3)
    for index, (column, recommendation) in enumerate(
        zip(result_columns, top_three), start=1
    ):
        with column:
            result_panel(
                f"Hạng {index}: {recommendation['major_vi']}",
                "Điểm xếp hạng: "
                f"{format_percent(recommendation['final_score'], 1)}",
            )

    ai_top = MAJOR_LABELS_VI.get(result["ai_prediction"], result["ai_prediction"])
    expert_top = (
        MAJOR_LABELS_VI.get(comparison["expert_only"], comparison["expert_only"])
        if comparison.get("expert_only")
        else "Không đủ bằng chứng"
    )
    st.caption(f"Chỉ AI: {ai_top} · Chỉ chuyên gia: {expert_top}")
    if result.get("evidence_status") == "moderate":
        st.info(f"Mức bằng chứng: Trung bình. {result['evidence_message']}")
    else:
        st.warning(f"Mức bằng chứng: Yếu. {result.get('evidence_message', '')}")
    st.caption(
        "Điểm số phản ánh mức tương đồng với dữ liệu lịch sử, không chứng minh đây là ngành phù hợp nhất. "
        "Quyết định cần kết hợp sở thích, giá trị nghề nghiệp, điều kiện học tập và trao đổi với cố vấn."
    )

    tab1, tab2, tab3, tab4 = st.tabs(["Biểu đồ", "Giải thích XAI", "Luật kích hoạt", "So sánh phương pháp"])

    with tab1:
        st.plotly_chart(recommendation_bar_chart(result["ranking"]), use_container_width=True)

        rank_df = pd.DataFrame(result["ranking"])
        rank_df = rank_df[["major_vi", "final_score", "ai_score", "expert_score"]]
        rank_df.columns = ["Chuyên ngành", "Lai", "AI", "Chuyên gia"]
        rank_df["Lai"] = rank_df["Lai"].map(format_percent)
        rank_df["AI"] = rank_df["AI"].map(format_percent)
        rank_df["Chuyên gia"] = rank_df["Chuyên gia"].map(format_percent)
        st.dataframe(rank_df, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Giải thích kết quả")
        for line in result["explanations"]:
            st.markdown(clean_display_text(line))

        st.subheader("Tầm quan trọng toàn cục của môn học")
        st.caption(
            "Feature importance của toàn mô hình, không phải đóng góp riêng cho sinh viên này."
        )
        for feat in result["top_features"]:
            st.progress(
                min(feat["importance"], 1.0),
                text=(
                    f"{feat['course_vi']}: {format_number(feat['score'], 1)} điểm · "
                    f"importance {format_number(feat['importance'], 3)}"
                ),
            )

    with tab3:
        fired = result["fired_rules"]
        if not fired:
            st.warning("Không có luật chuyên gia nào được kích hoạt với bộ điểm này.")
        else:
            for rule in fired:
                action = "Loại trừ" if rule["action_type"] == "exclude" else f"Cộng +{rule['weight']*100:.0f}%"
                prefix = "Loại trừ" if rule["action_type"] == "exclude" else "Kích hoạt"
                st.markdown(
                    f"**{prefix}: Luật #{rule['rule_id']} — {rule['name']}**\n\n"
                    f"{rule['description']}\n\n"
                    f"→ {action} **{MAJOR_LABELS_VI.get(rule['target_major'], rule['target_major'])}**"
                )
                st.divider()

    with tab4:
        if comparison:
            st.plotly_chart(
                method_comparison_chart(
                    comparison["ai_proba"],
                    comparison["expert_proba"],
                    comparison["hybrid_proba"],
                ),
                use_container_width=True,
            )
            comp_data = {
                "Phương pháp": ["Chỉ AI", "Chỉ chuyên gia", "Lai (Hybrid)"],
                "Chuyên ngành": [
                    MAJOR_LABELS_VI.get(comparison["ai_only"], comparison["ai_only"]),
                    (
                        MAJOR_LABELS_VI.get(
                            comparison["expert_only"], comparison["expert_only"]
                        )
                        if comparison.get("expert_only")
                        else "Không đủ bằng chứng"
                    ),
                    MAJOR_LABELS_VI.get(comparison["hybrid"], comparison["hybrid"]),
                ],
            }
            st.table(pd.DataFrame(comp_data))

st.divider()
with st.expander("Lịch sử gợi ý gần đây"):
    history = engine.get_history(limit=10)
    if history:
        hist_df = pd.DataFrame(history)[
            ["timestamp", "student_id", "recommended_major", "confidence"]
        ]
        hist_df["recommended_major"] = hist_df["recommended_major"].map(
            lambda m: MAJOR_LABELS_VI.get(m, m)
        )
        hist_df["confidence"] = hist_df["confidence"].map(format_percent)
        hist_df.columns = ["Thời gian", "Mã SV", "Gợi ý", "Điểm xếp hạng"]
        st.dataframe(hist_df, use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có lịch sử gợi ý.")
