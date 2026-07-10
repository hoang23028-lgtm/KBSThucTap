"""Thành phần giao diện dùng chung cho Streamlit app."""

from __future__ import annotations

import html

import streamlit as st


PRIMARY = "#2563eb"
PRIMARY_DARK = "#1e40af"
ACCENT = "#06b6d4"
SUCCESS = "#16a34a"
WARNING = "#f59e0b"
TEXT = "#0f172a"
MUTED = "#64748b"
SURFACE = "#ffffff"
SOFT_BG = "#f8fafc"


def apply_theme() -> None:
    """Áp dụng CSS nhẹ để giao diện Streamlit nhất quán và hiện đại hơn."""

    st.markdown(
        f"""
        <style>
        :root {{
            --primary: {PRIMARY};
            --primary-dark: {PRIMARY_DARK};
            --accent: {ACCENT};
            --success: {SUCCESS};
            --warning: {WARNING};
            --text: {TEXT};
            --muted: {MUTED};
            --surface: {SURFACE};
            --soft-bg: {SOFT_BG};
        }}

        .stApp {{
            background: #f8fafc;
            color: var(--text);
        }}

        .stApp,
        .stMarkdown,
        .stMarkdown p,
        .stMarkdown li,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] *,
        label,
        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricDelta"] {{
            color: var(--text) !important;
        }}

        .stCaptionContainer,
        .stCaptionContainer *,
        small,
        div[data-testid="stHelp"] {{
            color: var(--muted) !important;
        }}

        section[data-testid="stSidebar"] {{
            background: #ffffff;
            border-right: 1px solid rgba(148, 163, 184, 0.24);
        }}

        section[data-testid="stSidebar"] * {{
            color: var(--text) !important;
        }}

        .block-container {{
            padding-top: 2.2rem;
            padding-bottom: 3rem;
            max-width: 1220px;
        }}

        h1, h2, h3 {{
            letter-spacing: -0.03em;
            color: var(--text);
        }}

        p, li, span, label, div {{
            color: inherit;
        }}

        input,
        textarea,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {{
            background: #ffffff !important;
            color: #0f172a !important;
            -webkit-text-fill-color: #0f172a !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: #64748b !important;
            opacity: 1;
        }}

        [data-baseweb="select"] > div {{
            background: #ffffff !important;
            color: #0f172a !important;
            border-color: rgba(148, 163, 184, 0.45) !important;
        }}

        [data-baseweb="select"] * {{
            color: #0f172a !important;
            -webkit-text-fill-color: #0f172a !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="popover"] *,
        [role="listbox"],
        [role="listbox"] * {{
            background-color: #ffffff !important;
            color: #0f172a !important;
        }}

        div[data-testid="stAlert"] *,
        div[data-testid="stNotification"] * {{
            color: #0f172a !important;
        }}

        div[data-testid="stExpander"] {{
            background: #ffffff;
            border: 1px solid rgba(148, 163, 184, 0.24);
        }}

        div[data-testid="stExpander"] * {{
            color: #0f172a !important;
        }}

        div[data-testid="stDataFrame"],
        div[data-testid="stTable"],
        div[data-testid="stPlotlyChart"] {{
            background: #ffffff !important;
            border: 1px solid rgba(148, 163, 184, 0.22);
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.05);
        }}

        div[data-testid="stDataFrame"] *,
        div[data-testid="stTable"] * {{
            color: #0f172a !important;
        }}

        .js-plotly-plot,
        .js-plotly-plot *,
        .plotly,
        .plotly * {{
            color: #0f172a !important;
        }}

        .js-plotly-plot .main-svg text,
        .js-plotly-plot svg text {{
            fill: #0f172a !important;
        }}

        .js-plotly-plot .legendtext,
        .js-plotly-plot .gtitle,
        .js-plotly-plot .xtick text,
        .js-plotly-plot .ytick text {{
            fill: #0f172a !important;
        }}

        div[data-testid="stMetric"],
        div[data-testid="stExpander"],
        div[data-testid="stDataFrame"],
        div[data-testid="stPlotlyChart"] {{
            border-radius: 18px;
        }}

        div[data-testid="stMetric"] {{
            background: rgba(255,255,255,0.82);
            border: 1px solid rgba(148, 163, 184, 0.22);
            padding: 1rem;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.06);
        }}

        div[data-testid="stMetric"] * {{
            color: #0f172a !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.35rem;
            background: #ffffff;
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 999px;
            padding: 0.35rem;
        }}

        .stTabs [data-baseweb="tab"] {{
            border-radius: 999px;
            padding: 0.5rem 1rem;
            color: var(--muted);
        }}

        .stTabs [data-baseweb="tab"] p {{
            color: var(--muted);
        }}

        .stTabs [aria-selected="true"] {{
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white !important;
        }}

        .stTabs [aria-selected="true"] p {{
            color: white !important;
        }}

        .stButton > button {{
            border-radius: 999px;
            font-weight: 700;
            border: 1px solid rgba(37, 99, 235, 0.18);
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.12);
            color: var(--primary-dark);
            background: #ffffff;
        }}

        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border: none;
            color: #ffffff !important;
        }}

        .kbs-hero {{
            position: relative;
            overflow: hidden;
            border-radius: 28px;
            padding: 2rem;
            margin-bottom: 1.4rem;
            background:
                linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(30, 64, 175, 0.92)),
                radial-gradient(circle at top right, rgba(6, 182, 212, 0.38), transparent 26rem);
            color: white;
            box-shadow: 0 24px 70px rgba(15, 23, 42, 0.22);
        }}

        .kbs-hero,
        .kbs-hero *,
        .kbs-hero h1,
        .kbs-hero p,
        .kbs-eyebrow {{
            color: #ffffff !important;
        }}

        .kbs-hero::after {{
            content: "";
            position: absolute;
            width: 18rem;
            height: 18rem;
            right: -6rem;
            top: -7rem;
            background: rgba(255,255,255,0.10);
            border-radius: 999px;
        }}

        .kbs-eyebrow {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.35rem 0.72rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.12);
            border: 1px solid rgba(255,255,255,0.20);
            color: #ffffff;
            font-size: 0.86rem;
            font-weight: 700;
            margin-bottom: 0.8rem;
        }}

        .kbs-hero h1 {{
            margin: 0;
            color: white;
            font-size: clamp(2.1rem, 4vw, 3.6rem);
            line-height: 1.04;
        }}

        .kbs-hero p {{
            max-width: 760px;
            color: #eff6ff;
            font-size: 1.05rem;
            margin: 0.9rem 0 0;
        }}

        .kbs-card {{
            height: 100%;
            padding: 1.1rem 1.2rem;
            border-radius: 22px;
            background: #ffffff;
            border: 1px solid rgba(148, 163, 184, 0.22);
            box-shadow: 0 16px 42px rgba(15, 23, 42, 0.07);
        }}

        .kbs-card h3 {{
            margin: 0 0 0.45rem;
            color: var(--text);
        }}

        .kbs-card p {{
            margin: 0;
            color: var(--muted);
            line-height: 1.58;
        }}

        .kbs-result {{
            padding: 1.35rem;
            border-radius: 24px;
            background: #ecfdf5;
            border: 1px solid rgba(22, 163, 74, 0.32);
        }}

        .kbs-result h2 {{
            margin: 0;
            color: #065f46;
        }}

        .kbs-result p {{
            margin: 0.35rem 0 0;
            color: #0f766e;
            font-weight: 700;
        }}

        .kbs-badge {{
            display: inline-block;
            padding: 0.28rem 0.65rem;
            border-radius: 999px;
            background: #e0f2fe;
            color: #075985;
            font-weight: 700;
            font-size: 0.84rem;
            margin: 0.15rem;
        }}

        .kbs-section-title {{
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 1.2rem 0 0.7rem;
        }}

        .kbs-section-title span {{
            width: 0.72rem;
            height: 0.72rem;
            border-radius: 999px;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            box-shadow: 0 0 0 0.38rem rgba(37, 99, 235, 0.10);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str, eyebrow: str = "Hệ thống gợi ý chuyên ngành") -> None:
    st.markdown(
        f"""
        <div class="kbs-hero">
            <div class="kbs-eyebrow">{html.escape(eyebrow)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def card(title: str, body: str, icon: str = "") -> None:
    heading = f"{icon} {title}".strip()
    st.markdown(
        f"""
        <div class="kbs-card">
            <h3>{html.escape(heading)}</h3>
            <p>{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str) -> None:
    st.markdown(
        f"""<div class="kbs-section-title"><span></span><h2>{html.escape(title)}</h2></div>""",
        unsafe_allow_html=True,
    )


def badges(labels: list[str]) -> None:
    items = "".join(f'<span class="kbs-badge">{html.escape(label)}</span>' for label in labels)
    st.markdown(items, unsafe_allow_html=True)


def result_panel(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="kbs-result">
            <h2>{html.escape(title)}</h2>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
