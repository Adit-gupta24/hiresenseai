"""Role-Based Authentication Gateway & Dedicated Role Login Screens (Zero Emojis)."""

from __future__ import annotations

import html
from typing import Dict, Optional
import streamlit as st

from utils.storage import authenticate_user, register_user, reset_store_to_demo
from utils.ui_helpers import SVG_ICONS, render_hero_banner


ROLE_META: Dict[str, Dict[str, str]] = {
    "candidate": {
        "login_heading": "Candidate & Internal Applicant Sign In",
        "portal_name": "Candidate / Employee Portal",
        "badge": "CANDIDATE",
        "demo_email": "candidate@hiresense.ai",
        "demo_pass": "Demo@123",
        "desc": (
            "Browse published company requisitions, upload your PDF, DOCX, or TXT resume for "
            "instant ATS readiness diagnostics, apply directly, and track application status."
        ),
    },
    "hr": {
        "login_heading": "HR Talent Acquisition Sign In",
        "portal_name": "HR Recruiter Portal",
        "badge": "HR RECRUITER",
        "demo_email": "hr@hiresense.ai",
        "demo_pass": "Demo@123",
        "desc": (
            "Define custom company requisitions and skill matrices, run single or bulk resume "
            "screening, shortlist qualified applicants for managers, and export CSV reports."
        ),
    },
    "manager": {
        "login_heading": "Hiring Manager Executive Sign In",
        "portal_name": "Hiring Manager Portal",
        "badge": "HIRING MANAGER",
        "demo_email": "manager@hiresense.ai",
        "demo_pass": "Demo@123",
        "desc": (
            "Evaluate HR-shortlisted finalists with side-by-side competency comparison charts, "
            "structured gap interview questions, and final hiring approval controls."
        ),
    },
}


def init_auth_state() -> None:
    """Initializes session state keys safely."""
    defaults = {
        "auth_user": None,
        "auth_selected_role": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def logout_user() -> None:
    """Signs out the active user and returns to the role authentication gateway."""
    st.session_state["auth_user"] = None
    st.session_state["auth_selected_role"] = None


def _render_gateway_screen() -> None:
    """Renders the 3-portal authentication gateway before any workspace content."""
    render_hero_banner(
        eyebrow="HireSense Enterprise Gateway",
        title="HireSense AI — Talent Intelligence & Screening Platform",
        subtitle=(
            "Restricted role-based recruitment workspace. Select your designated portal below "
            "to proceed to its dedicated authentication screen."
        ),
        chips=[
            "Multi-Layer PDF & OCR Extraction",
            "Synonym-Aware Hybrid NLP Matching",
            "Synchronized Cross-Portal Workflow",
        ],
    )

    st.markdown(
        '<div style="margin:0.4rem 0 1rem 0;">'
        '<div class="micro-label">Portal Authentication Directory</div>'
        '<div style="color:#94A3B8;font-size:0.88rem;margin-top:0.25rem;">'
        "Choose a role portal to open its dedicated Sign In and Account Registration screen."
        "</div></div>",
        unsafe_allow_html=True,
    )

    cols = st.columns(3, gap="large")
    for col, role_key in zip(cols, ("candidate", "hr", "manager")):
        meta = ROLE_META[role_key]
        icon_svg = SVG_ICONS[role_key]
        with col:
            st.markdown(
                f"""
                <div class="portal-card">
                    <div>
                        <div class="portal-icon-wrap">{icon_svg}</div>
                        <div class="micro-label" style="color:#60A5FA;margin-bottom:0.35rem;">{meta['badge']}</div>
                        <div class="portal-card-title">{html.escape(meta['portal_name'])}</div>
                        <div class="portal-card-desc">{html.escape(meta['desc'])}</div>
                    </div>
                    <div class="demo-cred-panel">
                        <div style="color:#64748B;font-size:0.66rem;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.2rem;">
                            Evaluator Reference
                        </div>
                        <div>Email: <strong style="color:#F8FAFC;">{meta['demo_email']}</strong></div>
                        <div>Pass:  <strong style="color:#93C5FD;">{meta['demo_pass']}</strong></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
            if st.button(
                f"Proceed to {meta['badge'].title()} Login",
                key=f"btn_open_login_{role_key}",
                type="primary",
                use_container_width=True,
            ):
                st.session_state["auth_selected_role"] = role_key
                st.rerun()


def _render_role_login_screen(role_key: str) -> None:
    """Renders a dedicated Sign In and Registration screen for the selected role."""
    meta = ROLE_META[role_key]

    nav_l, nav_r = st.columns([1.3, 4.2])
    with nav_l:
        if st.button("Back to Portal Selection", key="btn_back_to_gateway", use_container_width=True):
            st.session_state["auth_selected_role"] = None
            st.rerun()
    with nav_r:
        sw1, sw2, sw3 = st.columns(3)
        for sw_col, r_k in zip((sw1, sw2, sw3), ("candidate", "hr", "manager")):
            if r_k != role_key:
                with sw_col:
                    if st.button(
                        f"Switch to {ROLE_META[r_k]['badge'].title()} Login",
                        key=f"btn_switch_login_{r_k}",
                        use_container_width=True,
                    ):
                        st.session_state["auth_selected_role"] = r_k
                        st.rerun()

    render_hero_banner(
        eyebrow=f"Portal Access / {meta['badge']}",
        title=meta["login_heading"],
        subtitle=meta["desc"],
        chips=[
            f"Portal: {meta['portal_name']}",
            f"Demo Email: {meta['demo_email']}",
        ],
    )

    _, center_col, _ = st.columns([1, 2.0, 1])
    with center_col:
        ev_l, ev_r = st.columns([2.1, 1.4])
        with ev_l:
            st.markdown(
                f"""
                <div class="demo-cred-panel" style="margin-bottom:0.85rem;">
                    <strong>Evaluator Credentials:</strong>
                    <code>{meta['demo_email']}</code> | <code>{meta['demo_pass']}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with ev_r:
            if st.button(
                "Use Evaluator Demo Credentials",
                key=f"btn_use_demo_creds_{role_key}",
                use_container_width=True,
            ):
                st.session_state[f"signin_email_{role_key}"] = meta["demo_email"]
                st.session_state[f"signin_pass_{role_key}"] = meta["demo_pass"]
                st.rerun()

        tab_signin, tab_register = st.tabs(["Sign In", "Register Account"])

        with tab_signin:
            with st.form(key=f"form_signin_{role_key}", clear_on_submit=False):
                email_val = st.text_input(
                    "Email Address",
                    placeholder=meta["demo_email"],
                    key=f"signin_email_{role_key}",
                )
                pass_val = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter password",
                    key=f"signin_pass_{role_key}",
                )
                submitted = st.form_submit_button(
                    f"Sign In to {meta['portal_name']}",
                    type="primary",
                    use_container_width=True,
                )
                if submitted:
                    ok, msg, user = authenticate_user(email_val, pass_val, expected_role=role_key)
                    if ok and user:
                        st.session_state["auth_user"] = user
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_register:
            with st.form(key=f"form_register_{role_key}", clear_on_submit=False):
                reg_name = st.text_input(
                    "Full Name",
                    placeholder="e.g., Jordan Patel",
                    key=f"reg_name_{role_key}",
                )
                reg_email = st.text_input(
                    "Work or Personal Email",
                    placeholder="jordan@company.com",
                    key=f"reg_email_{role_key}",
                )
                reg_title = st.text_input(
                    "Current Title (Optional)",
                    placeholder="e.g., Senior Engineer / Talent Partner",
                    key=f"reg_title_{role_key}",
                )
                reg_pass = st.text_input(
                    "Password (minimum 6 characters)",
                    type="password",
                    key=f"reg_pass_{role_key}",
                )
                reg_confirm = st.text_input(
                    "Confirm Password",
                    type="password",
                    key=f"reg_confirm_{role_key}",
                )
                reg_submit = st.form_submit_button(
                    f"Create {meta['badge'].title()} Account",
                    type="primary",
                    use_container_width=True,
                )
                if reg_submit:
                    if reg_pass != reg_confirm:
                        st.error("Passwords do not match.")
                    else:
                        ok, msg, new_user = register_user(
                            full_name=reg_name,
                            email=reg_email,
                            password=reg_pass,
                            role=role_key,
                            title=reg_title,
                        )
                        if ok and new_user:
                            st.session_state["auth_user"] = new_user
                            st.rerun()
                        else:
                            st.error(msg)


def render_auth_gate() -> Optional[Dict[str, str]]:
    """Enforces role authentication before rendering any portal."""
    init_auth_state()
    user = st.session_state.get("auth_user")
    if user:
        return user

    selected_role = st.session_state.get("auth_selected_role")
    if selected_role in ROLE_META:
        _render_role_login_screen(selected_role)
    else:
        _render_gateway_screen()
    return None


def render_sidebar_user_panel(user: Dict[str, str]) -> None:
    """Renders logged-in identity, Role Tag, and Logout / Switch Role controls."""
    role_key = user.get("role", "candidate")
    meta = ROLE_META.get(role_key, ROLE_META["candidate"])

    with st.sidebar:
        st.markdown(
            f"""
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:1.05rem;font-weight:800;color:#F8FAFC;letter-spacing:-0.02em;">HireSense AI</div>
                <div class="micro-label" style="color:#60A5FA;margin-top:0.1rem;">Talent Intelligence Suite</div>
            </div>
            <div class="sidebar-identity">
                <div class="sidebar-role-tag">{meta['badge']}</div>
                <div style="font-size:0.96rem;font-weight:700;color:#F8FAFC;">{html.escape(user.get('full_name', 'User'))}</div>
                <div style="font-size:0.78rem;color:#94A3B8;margin-top:0.1rem;">{html.escape(user.get('title', ''))}</div>
                <div class="mono" style="font-size:0.72rem;color:#64748B;margin-top:0.25rem;word-break:break-all;">
                    {html.escape(user.get('email', ''))}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Logout / Switch Role", key="btn_sidebar_logout", type="primary", use_container_width=True):
            logout_user()
            st.rerun()

        st.markdown("---")
        with st.expander("Workspace Data Reset", expanded=False):
            st.caption("Restore default enterprise requisitions and pre-screened sample candidates.")
            if st.button("Restore Seed Dataset", key="btn_reset_demo_store", use_container_width=True):
                reset_store_to_demo()
                st.success("Seed dataset restored.")
                st.rerun()
