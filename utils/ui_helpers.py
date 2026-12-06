"""Shared Executive UI Components, Inline SVGs & Cached Document Scanner (Zero Emojis)."""

from __future__ import annotations

import html
from typing import Any, Dict, List, Tuple
import streamlit as st

from utils.pdf_scanner import extract_resume_document


# Minimal 18px Feather-style inline SVGs (strictly zero text emojis)
SVG_ICONS: Dict[str, str] = {
    "candidate": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/></svg>'
    ),
    "hr": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2" y="7" width="20" height="14" rx="2" ry="2"/>'
        '<path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>'
    ),
    "manager": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 2L2 7l10 5 10-5-10-5z"/>'
        '<path d="M2 17l10 5 10-5"/>'
        '<path d="M2 12l10 5 10-5"/></svg>'
    ),
}


@st.cache_data(show_spinner=False)
def cached_scan_uploaded_file(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """Caches multi-layer document extraction across Streamlit reruns."""
    return extract_resume_document(file_bytes, filename=filename)


def status_tag_html(status: str) -> str:
    """Renders crisp uppercase status pill without emojis."""
    s_lower = (status or "Submitted").lower()
    if "offer approved" in s_lower or "approved" in s_lower:
        cls = "tag-approved"
    elif "shortlisted" in s_lower:
        cls = "tag-shortlisted"
    elif "panel" in s_lower or "interview" in s_lower:
        cls = "tag-panel"
    elif "not selected" in s_lower or "reject" in s_lower:
        cls = "tag-rejected"
    elif "hold" in s_lower or "review" in s_lower:
        cls = "tag-review"
    else:
        cls = "tag-submitted"

    return f'<span class="status-tag {cls}">{html.escape(status or "Submitted")}</span>'


def source_tag_html(source: str) -> str:
    """Renders crisp indicator distinguishing Candidate Portal submissions from HR Direct Uploads."""
    s_lower = (source or "").lower()
    if "candidate" in s_lower:
        return '<span class="source-tag source-cand">Received from Candidate Portal</span>'
    return '<span class="source-tag source-hr">Uploaded by HR</span>'


def skill_pills_html(
    skills: List[str],
    variant: str = "matched",
    empty_label: str = "None specified",
) -> str:
    """Renders clean bordered skill pills without emojis."""
    if not skills:
        return f'<span style="color:#64748B;font-size:0.8rem;">{html.escape(empty_label)}</span>'

    cls_map = {
        "matched": "skill-matched",
        "missing": "skill-missing",
        "preferred": "skill-preferred",
        "neutral": "skill-neutral",
    }
    pill_cls = cls_map.get(variant, "skill-neutral")
    pills = "".join(
        f'<span class="skill-pill {pill_cls}">{html.escape(str(s))}</span>'
        for s in skills
    )
    return f'<div class="skill-pill-wrap">{pills}</div>'


def score_bar_html(score: float, label: str = "") -> str:
    """Renders a sleek horizontal gradient progress bar."""
    val = max(0.0, min(100.0, float(score)))
    if val >= 70.0:
        color = "linear-gradient(90deg, #10B981, #3B82F6)"
    elif val >= 55.0:
        color = "linear-gradient(90deg, #3B82F6, #6366F1)"
    elif val >= 40.0:
        color = "linear-gradient(90deg, #F59E0B, #FBBF24)"
    else:
        color = "linear-gradient(90deg, #F43F5E, #FB7185)"

    label_row = (
        f'<div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#CBD5E1;">'
        f'<span>{html.escape(label)}</span><strong style="color:#F8FAFC;">{val:.1f}%</strong></div>'
        if label
        else ""
    )
    return (
        f'<div style="margin:0.3rem 0;">{label_row}'
        f'<div class="score-bar-track">'
        f'<div class="score-bar-fill" style="width:{val:.1f}%;background:{color};"></div>'
        f"</div></div>"
    )


def render_kpi_grid(cards: List[Tuple[str, str, str]]) -> None:
    """Renders a 4-column executive KPI grid."""
    items_html = []
    for label, value, subtext in cards:
        items_html.append(
            f'<div class="kpi-card">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{html.escape(value)}</div>'
            f'<div class="kpi-sub">{html.escape(subtext)}</div>'
            f"</div>"
        )
    st.markdown(f'<div class="kpi-grid">{"".join(items_html)}</div>', unsafe_allow_html=True)


def render_hero_banner(
    title: str,
    subtitle: str,
    eyebrow: str = "HireSense Enterprise",
    chips: List[str] | None = None,
) -> None:
    """Renders clean executive header block without emojis."""
    chip_html = ""
    if chips:
        chip_items = "".join(f'<span class="hero-chip">{html.escape(c)}</span>' for c in chips)
        chip_html = f'<div class="hero-chip-row">{chip_items}</div>'

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-eyebrow">{html.escape(eyebrow)}</div>
            <div class="hero-banner-title">{html.escape(title)}</div>
            <p class="hero-banner-sub">{html.escape(subtitle)}</p>
            {chip_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
