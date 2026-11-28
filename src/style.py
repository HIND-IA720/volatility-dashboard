"""Identité visuelle du dashboard : couleurs, typographie, composants HTML."""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

NAVY = "#0E3B5C"
TEAL = "#2A7F82"
GOLD = "#C9A227"
TERRACOTTA = "#B5523B"
GREY = "#8A8F98"
INK = "#1B2433"
MUTED = "#5B6472"
LINE = "#DDD6C8"

REGIME_COLORS = {"Basse": TEAL, "Normale": NAVY, "Élevée": GOLD, "Très élevée": TERRACOTTA}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap');

html, body, .stApp, .stMarkdown, [data-testid="stSidebar"] {{
    font-family: 'IBM Plex Sans', sans-serif;
}}
.block-container {{ padding-top: 2.2rem; max-width: 1250px; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {LINE}; }}
[data-testid="stSidebar"] h2 {{ font-family: 'IBM Plex Serif', serif; color: {NAVY}; }}

.overline {{
    font-size: .72rem; letter-spacing: .16em; text-transform: uppercase;
    color: {TEAL}; font-weight: 600;
}}
.hero-title {{
    font-family: 'IBM Plex Serif', serif; font-size: 2.4rem; font-weight: 600;
    color: {NAVY}; margin: .25rem 0 .2rem 0; line-height: 1.15;
}}
.hero-sub {{ color: {MUTED}; font-size: .95rem; }}
.hero-rule {{ height: 3px; width: 64px; background: {GOLD}; margin: 1rem 0 0 0; }}

.verdict {{
    background: #FFFFFF; border-left: 6px solid var(--c); border-radius: 6px;
    padding: 1rem 1.3rem; margin: 1.4rem 0 1.2rem 0; font-size: 1.02rem; color: {INK};
    box-shadow: 0 1px 2px rgba(14, 59, 92, .06);
}}
.verdict b {{ color: var(--c); }}

.kpi-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: .8rem; margin-bottom: .6rem; }}
.kpi {{
    background: #FFFFFF; border: 1px solid {LINE}; border-top: 3px solid var(--c);
    border-radius: 6px; padding: .85rem 1rem;
}}
.kpi .label {{ font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; color: {MUTED}; }}
.kpi .value {{ font-family: 'IBM Plex Serif', serif; font-size: 1.75rem; color: {INK}; margin: .15rem 0; }}
.kpi .note {{ font-size: .8rem; color: {MUTED}; }}

.section {{
    display: flex; align-items: baseline; gap: .7rem;
    margin: 2.4rem 0 .4rem 0; padding-bottom: .45rem; border-bottom: 1px solid {LINE};
}}
.section .num {{ font-family: 'IBM Plex Serif', serif; color: {GOLD}; font-size: 1.5rem; font-weight: 600; }}
.section .title {{ font-family: 'IBM Plex Serif', serif; font-size: 1.4rem; color: {NAVY}; font-weight: 600; }}
.section .question {{ margin-left: auto; color: {MUTED}; font-size: .88rem; font-style: italic; }}

.lecture {{
    background: #FBF8F1; border: 1px dashed {LINE}; border-radius: 6px;
    padding: .7rem 1rem; color: {INK}; font-size: .92rem; margin: .3rem 0 .5rem 0;
}}
.lecture .tag {{
    font-size: .68rem; letter-spacing: .14em; text-transform: uppercase;
    color: {GOLD}; font-weight: 600; margin-right: .5rem;
}}

.footer {{
    margin-top: 3rem; padding-top: 1rem; border-top: 1px solid {LINE};
    color: {MUTED}; font-size: .82rem; display: flex; justify-content: space-between;
}}
</style>
"""


def apply_style() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    pio.templates["analyste"] = go.layout.Template(layout=dict(
        font=dict(family="IBM Plex Sans, sans-serif", color=INK, size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[NAVY, TEAL, GOLD, TERRACOTTA, GREY],
        xaxis=dict(showgrid=False, linecolor=LINE, ticks="outside", tickcolor=LINE),
        yaxis=dict(gridcolor="#E8E2D6", zeroline=False),
        hoverlabel=dict(bgcolor="white", bordercolor=LINE, font_family="IBM Plex Sans"),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.1, x=0),
        margin=dict(t=30, b=10, l=10, r=10),
    ))
    pio.templates.default = "plotly_white+analyste"


def hero(overline: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="overline">{overline}</div>'
        f'<div class="hero-title">{title}</div>'
        f'<div class="hero-sub">{subtitle}</div><div class="hero-rule"></div>',
        unsafe_allow_html=True,
    )


def verdict(text: str, color: str) -> None:
    st.markdown(f'<div class="verdict" style="--c:{color}">{text}</div>', unsafe_allow_html=True)


def kpi_cards(cards: list[tuple[str, str, str, str]]) -> None:
    """cards : liste de (libellé, valeur, note, couleur)."""
    html = "".join(
        f'<div class="kpi" style="--c:{c}"><div class="label">{l}</div>'
        f'<div class="value">{v}</div><div class="note">{n}</div></div>'
        for l, v, n, c in cards
    )
    st.markdown(f'<div class="kpi-grid">{html}</div>', unsafe_allow_html=True)


def section(num: str, title: str, question: str = "") -> None:
    st.markdown(
        f'<div class="section"><span class="num">{num}</span>'
        f'<span class="title">{title}</span><span class="question">{question}</span></div>',
        unsafe_allow_html=True,
    )


def lecture(text: str) -> None:
    st.markdown(f'<div class="lecture"><span class="tag">Lecture</span>{text}</div>', unsafe_allow_html=True)


def footer(left: str, right: str) -> None:
    st.markdown(f'<div class="footer"><span>{left}</span><span>{right}</span></div>', unsafe_allow_html=True)