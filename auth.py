"""Role-Based Authentication Gateway, Dedicated Login Screens & Profile Manager (Zero Emojis)."""

from __future__ import annotations

import html
from typing import Dict, Optional
import streamlit as st

from utils.storage import (
    authenticate_user,
    clear_workspace_records,
    register_user,
    reset_store_to_empty,
    update_user_profile,
)
from utils.ui_helpers import SVG_ICONS, render_hero_banner


ROLE_META: Dict[str, Dict[str, str]] = {
    "candidate": {
        "login_heading": "Candidate & Internal Applicant Sign In",
        "portal_name": "Candidate / Employee Portal",
        "badge": "CANDIDATE",
        "desc": (
            "Browse open company positions, upload your resume for ATS readiness analysis, "
            "apply to active roles, and track review progress."
        ),
    },
    "hr": {
        "login_heading": "HR Talent Acquisition Sign In",
        "portal_name": "HR Recruiter Portal",
        "badge": "HR RECRUITER",
        "desc": (
            "Create custom job requisitions and skill lists, screen uploaded resumes alongside "
            "candidate submissions, shortlist applicants, and export reports."
        ),
    },
    "manager": {
        "login_heading": "Hiring Manager Executive Sign In",
        "portal_name": "Hiring Manager Portal",
        "badge": "HIRING MANAGER",
        "desc": (
            "Review HR-shortlisted candidates, evaluate skill match summaries and interview "
            "questions, and record final hiring decisions."
        ),
    },
}


def init_auth_state() -> None:
    """Initializes authentication keys safely in st.session_state."""
    if "auth_user" not in st.session_state:
        st.session_state["auth_user"] = None
    if "auth_selected_role" not in st.session_state:
        st.session_state["auth_selected_role"] = None


def logout_user() -> None:
    """Signs out the active user and returns to the role selection gateway."""
    st.session_state["auth_user"] = None
    st.session_state["auth_selected_role"] = None


def _render_gateway_screen() -> None:
    """Streamlined role gateway landing page without pre-filled credentials."""
    render_hero_banner(
        eyebrow="HireSense AI",
        title="Automated Resume Screening & Talent Workflow",
        subtitle="Select your portal role below to sign in or create a new account.",
    )

    cols = st.columns(3, gap="large")
    for col, role_key in zip(cols, ("candidate", "hr", "manager")):
        meta = ROLE_META[role_key]
        icon_svg = SVG_ICONS[role_key]
        with col:
            st.markdown(
                f"""
                <div class="portal-card" style="min-height:215px;">
                    <div>
                        <div class="portal-icon-wrap">{icon_svg}</div>
                        <div class="micro-label" style="color:#60A5FA;margin-bottom:0.35rem;">{meta['badge']}</div>
                        <div class="portal-card-title">{html.escape(meta['portal_name'])}</div>
                        <div class="portal-card-desc" style="margin-bottom:0;">{html.escape(meta['desc'])}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
            if st.button(
                f"Continue to {meta['badge'].title()} Login",
                key=f"btn_open_login_{role_key}",
                type="primary",
                use_container_width=True,
            ):
                st.session_state["auth_selected_role"] = role_key
                st.rerun()


def _render_role_login_screen(role_key: str) -> None:
    """Dedicated Sign In and Registration screen for the selected role."""
    meta = ROLE_META[role_key]

    nav_l, nav_r = st.columns([1.4, 4.1])
    with nav_l:
        if st.button("Back to Portals", key="btn_back_to_gateway", use_container_width=True):
            st.session_state["auth_selected_role"] = None
            st.rerun()
    with nav_r:
        other_roles = [r for r in ("candidate", "hr", "manager") if r != role_key]
        sw_cols = st.columns(len(other_roles))
        for sw_col, r_k in zip(sw_cols, other_roles):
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
    )

    _, center_col, _ = st.columns([1, 2.1, 1])
    with center_col:
        tab_signin, tab_register = st.tabs(["Sign In", "Register Account"])

        with tab_signin:
            with st.form(key=f"form_signin_{role_key}", clear_on_submit=False):
                email_val = st.text_input(
                    "Email Address",
                    value="",
                    placeholder="name@company.com",
                    key=f"signin_email_{role_key}",
                )
                pass_val = st.text_input(
                    "Password",
                    value="",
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
                    placeholder="Enter your full name",
                    key=f"reg_name_{role_key}",
                )
                reg_email = st.text_input(
                    "Email Address",
                    placeholder="name@company.com",
                    key=f"reg_email_{role_key}",
                )
                rc1, rc2 = st.columns(2)
                with rc1:
                    reg_title = st.text_input(
                        "Role / Job Title",
                        placeholder="e.g., Engineering Lead",
                        key=f"reg_title_{role_key}",
                    )
                with rc2:
                    reg_company = st.text_input(
                        "Company Name",
                        placeholder="e.g., Acme Corp",
                        key=f"reg_company_{role_key}",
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
                    f"Create {meta['badge'].title()} Account & Sign In",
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
                            company=reg_company,
                        )
                        if ok and new_user:
                            st.session_state["auth_user"] = new_user
                            st.rerun()
                        else:
                            st.error(msg)


def render_auth_gate() -> Optional[Dict[str, str]]:
    """Enforces authentication before allowing portal access."""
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
    """Renders active user identity, Profile/Company editor, and Logout controls."""
    role_key = user.get("role", "candidate")
    meta = ROLE_META.get(role_key, ROLE_META["candidate"])
    company_display = user.get("company") or "Independent"

    with st.sidebar:
        st.markdown(
            f"""
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:1.05rem;font-weight:800;color:#F8FAFC;letter-spacing:-0.02em;">HireSense AI</div>
                <div class="micro-label" style="color:#60A5FA;margin-top:0.1rem;">Talent Screening Platform</div>
            </div>
            <div class="sidebar-identity">
                <div class="sidebar-role-tag">{meta['badge']}</div>
                <div style="font-size:0.96rem;font-weight:700;color:#F8FAFC;">{html.escape(user.get('full_name', 'User'))}</div>
                <div style="font-size:0.78rem;color:#CBD5E1;margin-top:0.1rem;">
                    {html.escape(user.get('title', ''))} &middot; {html.escape(company_display)}
                </div>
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

        with st.expander("Edit Profile & Company Details", expanded=False):
            with st.form(key="form_edit_profile_sidebar", clear_on_submit=False):
                ed_name = st.text_input("Display Name", value=user.get("full_name", ""), key="prof_ed_name")
                ed_title = st.text_input("Job Title", value=user.get("title", ""), key="prof_ed_title")
                ed_company = st.text_input("Company Name", value=user.get("company", ""), key="prof_ed_company")
                ed_email = st.text_input("Login Email", value=user.get("email", ""), key="prof_ed_email")
                ed_pass = st.text_input(
                    "New Password (optional)",
                    value="",
                    type="password",
                    placeholder="Leave blank to keep current",
                    key="prof_ed_pass",
                )
                save_prof = st.form_submit_button("Save Profile Changes", use_container_width=True)
                if save_prof:
                    ok, msg, updated_user = update_user_profile(
                        current_email=user.get("email", ""),
                        full_name=ed_name,
                        title=ed_title,
                        company=ed_company,
                        new_email=ed_email,
                        new_password=ed_pass.strip() or None,
                    )
                    if ok and updated_user:
                        st.session_state["auth_user"] = updated_user
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        st.markdown("---")
        with st.expander("Workspace Reset", expanded=False):
            st.caption("Clear all jobs and resumes back to zero, or wipe all accounts and workspace records.")
            if st.button("Clear Jobs & Resumes (Zero Data)", key="btn_clear_workspace_records", use_container_width=True):
                clear_workspace_records()
                st.success("Jobs and resumes cleared to zero.")
                st.rerun()
            if st.button("Reset Entire Store (Accounts + Data)", key="btn_reset_entire_store", use_container_width=True):
                reset_store_to_empty()
                logout_user()
                st.rerun()
