"""Biểu đồ Plotly phục vụ giao diện Streamlit."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import COURSE_LABELS_VI, COURSES, MAJOR_LABELS_VI, MAJORS
from src.data_loader import pivot_student_scores
from src.formatting import format_number

COLORWAY = ["#2563eb", "#06b6d4", "#16a34a", "#f59e0b", "#8b5cf6", "#ef4444", "#0f766e"]


def _style(fig: go.Figure, height: int | None = None) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        colorway=COLORWAY,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font={"family": "Inter, Segoe UI, Arial, sans-serif", "color": "#0f172a", "size": 13},
        title={"font": {"size": 20, "color": "#0f172a"}, "x": 0.02, "xanchor": "left"},
        margin={"l": 20, "r": 20, "t": 70, "b": 40},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": "#0f172a"},
        },
        hoverlabel={
            "bgcolor": "#ffffff",
            "bordercolor": "#94a3b8",
            "font": {"color": "#0f172a", "size": 13},
        },
        xaxis={"color": "#0f172a", "gridcolor": "#e2e8f0", "linecolor": "#94a3b8"},
        yaxis={"color": "#0f172a", "gridcolor": "#e2e8f0", "linecolor": "#94a3b8"},
    )
    if height:
        fig.update_layout(height=height)
    return fig


def major_distribution_chart(df: pd.DataFrame) -> go.Figure:
    wide = pivot_student_scores(df)
    counts = wide["major"].value_counts().reset_index()
    counts.columns = ["major", "count"]
    counts["major_vi"] = counts["major"].map(lambda m: MAJOR_LABELS_VI.get(m, m))
    fig = px.pie(
        counts,
        names="major_vi",
        values="count",
        title="Phân bố sinh viên theo chuyên ngành",
        hole=0.35,
    )
    fig = _style(fig, height=560)
    fig.update_layout(
        legend={
            "orientation": "v",
            "yanchor": "top",
            "y": 0.92,
            "xanchor": "left",
            "x": 1.02,
            "font": {"color": "#0f172a", "size": 13},
            "title": {"text": "Chuyên ngành", "font": {"color": "#0f172a", "size": 13}},
        },
        margin={"l": 20, "r": 210, "t": 95, "b": 35},
        title={"font": {"size": 20, "color": "#0f172a"}, "x": 0.02, "xanchor": "left", "y": 0.98},
    )
    fig.update_traces(
        textfont={"color": "#0f172a", "size": 13},
        hoverlabel={"bgcolor": "#ffffff", "bordercolor": "#94a3b8", "font": {"color": "#0f172a"}},
        hovertemplate="<b>%{label}</b><br>Số lượng: %{value}<br>Tỷ lệ: %{percent}<extra></extra>",
    )
    return fig


def gpa_histogram(df: pd.DataFrame) -> go.Figure:
    wide = pivot_student_scores(df)
    fig = px.histogram(
        wide,
        x="gpa",
        nbins=25,
        title="Phân bố GPA sinh viên",
        labels={"gpa": "GPA", "count": "Số lượng"},
        color_discrete_sequence=["#2563eb"],
    )
    return _style(fig)


def score_heatmap(df: pd.DataFrame) -> go.Figure:
    wide = pivot_student_scores(df)
    means = wide[COURSES].mean().sort_values(ascending=False)
    labels = [COURSE_LABELS_VI.get(c, c) for c in means.index]
    fig = go.Figure(
        data=go.Heatmap(
            z=[means.values],
            x=labels,
            y=["Điểm TB"],
            colorscale="Blues",
            text=[[format_number(v, 1) for v in means.values]],
            texttemplate="%{text}",
            showscale=True,
        )
    )
    fig.update_layout(title="Điểm trung bình theo môn học")
    return _style(fig, height=300)


def feature_importance_chart(importance: dict) -> go.Figure:
    items = sorted(importance.items(), key=lambda x: x[1], reverse=True)
    courses = [COURSE_LABELS_VI.get(c, c) for c, _ in items]
    values = [v for _, v in items]
    fig = px.bar(
        x=values,
        y=courses,
        orientation="h",
        title="Mức độ quan trọng đặc trưng (Random Forest)",
        labels={"x": "Importance", "y": "Môn học"},
        color=values,
        color_continuous_scale="Viridis",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
    return _style(fig)


def confusion_matrix_chart(confusion: np.ndarray) -> go.Figure:
    labels = [MAJOR_LABELS_VI.get(m, m) for m in MAJORS]
    fig = px.imshow(
        confusion,
        x=labels,
        y=labels,
        text_auto=True,
        color_continuous_scale="Blues",
        title="Ma trận nhầm lẫn (Confusion Matrix)",
        labels={"x": "Dự đoán", "y": "Thực tế"},
    )
    return _style(fig, height=550)


def recommendation_bar_chart(ranking: list[dict]) -> go.Figure:
    df = pd.DataFrame(ranking)
    df["label"] = df["major_vi"]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Kết quả lai",
            x=df["label"],
            y=df["final_score"],
            marker_color="#2563eb",
        )
    )
    fig.add_trace(
        go.Bar(
            name="AI",
            x=df["label"],
            y=df["ai_score"],
            marker_color="#16a34a",
            opacity=0.7,
        )
    )
    fig.add_trace(
        go.Bar(
            name="Chuyên gia",
            x=df["label"],
            y=df["expert_score"],
            marker_color="#ea580c",
            opacity=0.7,
        )
    )
    fig.update_layout(
        barmode="group",
        title="So sánh xác suất gợi ý theo phương pháp",
        yaxis_title="Xác suất",
        xaxis_tickangle=-35,
    )
    return _style(fig, height=440)


def method_comparison_chart(ai_proba: dict, expert_proba: dict, hybrid_proba: dict) -> go.Figure:
    labels = [MAJOR_LABELS_VI.get(m, m) for m in MAJORS]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=[ai_proba.get(m, 0) for m in MAJORS], theta=labels, fill="toself", name="Chỉ AI"))
    fig.add_trace(
        go.Scatterpolar(
            r=[expert_proba.get(m, 0) for m in MAJORS],
            theta=labels,
            fill="toself",
            name="Chỉ chuyên gia",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=[hybrid_proba.get(m, 0) for m in MAJORS],
            theta=labels,
            fill="toself",
            name="Lai (Hybrid)",
        )
    )
    fig.update_layout(
        polar={"radialaxis": {"visible": True, "range": [0, 1]}},
        title="Radar chart: So sánh 3 phương pháp suy diễn",
    )
    return _style(fig, height=500)
