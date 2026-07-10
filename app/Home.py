"""Hệ thống gợi ý chuyên ngành lai: Expert System + Random Forest."""

import utils  # noqa: F401

import streamlit as st

from src.config import MAJOR_LABELS_VI
from utils.ui import apply_theme, badges, card, hero, section_title

st.set_page_config(
    page_title="Gợi ý Chuyên ngành CNTT",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

hero(
    "Hệ thống Gợi ý Chuyên ngành CNTT",
    "Phân tích điểm học phần bằng mô hình Random Forest kết hợp tập luật chuyên gia để đưa ra gợi ý minh bạch, có thể giải thích và dễ hiệu chỉnh.",
    "Hybrid Knowledge System",
)

col1, col2, col3 = st.columns(3)
with col1:
    card(
        "Gợi ý cho sinh viên",
        "Nhập điểm các môn cốt lõi, nhận chuyên ngành phù hợp kèm độ tin cậy và giải thích.",
        "",
    )
with col2:
    card(
        "Theo dõi mô hình",
        "Xem phân bố dữ liệu, độ chính xác, F1-macro, ma trận nhầm lẫn và feature importance.",
        "",
    )
with col3:
    card(
        "Quản trị tập luật",
        "Bật/tắt, thêm, sửa và kiểm tra luật chuyên gia trực tiếp trên giao diện quản trị.",
        "",
    )

section_title("Luồng xử lý")

flow_col, note_col = st.columns([1.25, 0.75])

with flow_col:
    st.markdown(
        """
```mermaid
flowchart LR
    A[Nhập điểm môn học] --> B[Random Forest]
    A --> C[Hệ chuyên gia SQLite]
    B --> D[Bộ suy diễn lai]
    C --> D
    D --> E[Gợi ý + Giải thích XAI]
```
        """
    )
with note_col:
    st.markdown("#### Vì sao dùng hệ lai?")
    st.markdown(
        """
        - AI học xu hướng từ dữ liệu điểm.
        - Luật chuyên gia giữ tri thức miền rõ ràng.
        - Kết quả có phần giải thích để dễ kiểm tra.
        """
    )

section_title("7 chuyên ngành được hỗ trợ")
badges(list(MAJOR_LABELS_VI.values()))

st.caption("Chọn trang ở sidebar để bắt đầu: Gợi ý chuyên ngành, Dashboard hoặc Quản trị luật.")
