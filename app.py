"""HireSense AI — Enterprise Talent Intelligence & Resume Screening Platform."""

from __future__ import annotations

import sys
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from auth import render_auth_gate, render_sidebar_user_panel
from portals.candidate import render_candidate_portal
from portals.hr import render_hr_portal
from portals.manager import render_manager_portal


st.set_page_config(
    page_title="HireSense AI — Enterprise Talent & Screening Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _inject_custom_css() -> None:
    css_path = ROOT_DIR / "assets" / "style.css"
    try:
        css_text = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_text}</style>", unsafe_allow_html=True)
    except Exception:
        pass


def main() -> None:
    _inject_custom_css()

    user = render_auth_gate()
    if not user:
        return

    render_sidebar_user_panel(user)

    role = user.get("role", "candidate")
    if role == "candidate":
        render_candidate_portal(user)
    elif role == "hr":
        render_hr_portal(user)
    elif role == "manager":
        render_manager_portal(user)
    else:
        st.error("Invalid portal role assignment. Please log out and re-authenticate.")


if __name__ == "__main__":
    main()
