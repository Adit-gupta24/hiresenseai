"""Hiring Manager Portal for HireSense AI (Simplified Executive View, Zero Emojis)."""

from __future__ import annotations

import html
from typing import Any, Dict, List
import pandas as pd
import streamlit as st

from utils.matcher import score_candidate_for_job
from utils.storage import (
    MANAGER_VISIBLE_STATUSES,
    get_all_applications,
    get_all_jobs,
    update_application_decision,
)
from utils.ui_helpers import (
    render_hero_banner,
    render_kpi_grid,
    score_bar_html,
    skill_pills_html,
    status_tag_html,
)


def render_manager_portal(user: Dict[str, str]) -> None:
    """Renders a clean, simplified Hiring Manager review and final decision portal."""
    all_jobs = get_all_jobs(active_only=False)
    active_jobs = [j for j in all_jobs if j.get("is_active", True)]
    job_lookup = {j["job_id"]: j for j in all_jobs}

    all_apps = get_all_applications()
    shortlisted_apps = [a for a in all_apps if a.get("status") in MANAGER_VISIBLE_STATUSES]

    evaluated_shortlist: List[Dict[str, Any]] = []
    for app in shortlisted_apps:
        job = job_lookup.get(app.get("job_id")) or (all_jobs[0] if all_jobs else None)
        if not job:
            continue
        resume_proxy = {
            "candidate_name": app.get("candidate_name", "Candidate"),
            "filename": app.get("filename", "resume.pdf"),
            "text": app.get("resume_text", ""),
            "email": app.get("email"),
            "phone": app.get("phone"),
            "linkedin": app.get("linkedin"),
            "github": app.get("github"),
            "page_count": app.get("page_count", 1),
            "extraction_method": app.get("extraction_method", "Parsed"),
        }
        scored = score_candidate_for_job(resume_proxy, job)
        scored["app"] = app
        scored["job"] = job
        evaluated_shortlist.append(scored)

    evaluated_shortlist.sort(key=lambda x: x["overall_score"], reverse=True)
    approved_cnt = sum(1 for c in evaluated_shortlist if c["app"].get("status") == "Offer Approved")
    avg_match = (
        round(sum(c["overall_score"] for c in evaluated_shortlist) / len(evaluated_shortlist), 1)
        if evaluated_shortlist
        else 0.0
    )
    mgr_company = user.get("company") or "Enterprise"

    with st.sidebar:
        st.markdown('<div class="micro-label" style="margin-bottom:0.4rem;">Stage Filter</div>', unsafe_allow_html=True)
        status_scope = st.multiselect(
            "Filter Shortlisted Candidates",
            options=["Shortlisted for Manager", "Final Panel Scheduled", "Offer Approved"],
            default=["Shortlisted for Manager", "Final Panel Scheduled", "Offer Approved"],
            key="mgr_status_multiselect",
        )

    render_hero_banner(
        eyebrow=f"Hiring Manager Suite / {mgr_company}",
        title=f"Hiring Manager Review — {user.get('full_name', 'Hiring Manager')}",
        subtitle=(
            "Review HR-shortlisted candidates, inspect matched and missing skills with interview "
            "questions, and record final hiring decisions."
        ),
        chips=[
            f"Active Requisitions: {len(active_jobs)}",
            f"HR Shortlisted: {len(evaluated_shortlist)}",
            f"Offer Approved: {approved_cnt}",
        ],
    )

    render_kpi_grid([
        ("Active Requisitions", str(len(active_jobs)), "Open company roles"),
        ("HR Shortlisted", str(len(evaluated_shortlist)), "Ready for manager review"),
        ("Offer Approved", str(approved_cnt), "Final hiring approvals"),
        ("Average Match Score", f"{avg_match:.1f}%", "Shortlist composite score"),
    ])

    if not evaluated_shortlist:
        st.info(
            "0 candidates are shortlisted for manager review yet. Shortlist a candidate in the HR Recruiter Portal to review them here."
        )
        return

    filtered_list = [c for c in evaluated_shortlist if c["app"].get("status") in status_scope]
    if not filtered_list:
        st.info("No shortlisted candidates match the selected stage filter.")
        return

    # Simple Overview Summary Table
    st.subheader("Shortlisted Candidates Summary")
    summary_rows = []
    for c in filtered_list:
        app = c["app"]
        summary_rows.append({
            "Candidate": c["candidate_name"],
            "Role": c["job_title"],
            "Match Score %": c["overall_score"],
            "Matched Skills": ", ".join(c["matched_required_skills"]) or "None",
            "Missing Skills": ", ".join(c["missing_required_skills"]) or "None",
            "Status": app.get("status", "Shortlisted for Manager"),
        })

    st.dataframe(
        pd.DataFrame(summary_rows),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Match Score %": st.column_config.ProgressColumn("Match Score %", min_value=0, max_value=100, format="%.1f%%"),
        },
    )

    # Straightforward Candidate Decision Cards
    st.subheader("Shortlisted Candidate Review & Decisions")
    for idx, c in enumerate(filtered_list, start=1):
        app = c["app"]
        app_id = app["app_id"]
        current_status = app.get("status", "Shortlisted for Manager")

        st.markdown(
            f"""
            <div class="exec-card">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.6rem;">
                    <div>
                        <div style="font-size:1.08rem;font-weight:700;color:#F8FAFC;">
                            {html.escape(c['candidate_name'])}
                            <span style="font-size:0.84rem;color:#93C5FD;font-weight:600;">
                                — {html.escape(c['job_title'])}
                            </span>
                        </div>
                        <div style="font-size:0.79rem;color:#94A3B8;margin-top:0.2rem;">
                            Experience: ~{c['years_experience']:.1f} yrs &nbsp;|&nbsp;
                            Education: {html.escape(c['education_level'])} &nbsp;|&nbsp;
                            Contact: {html.escape(app.get('email') or app.get('candidate_email') or 'N/A')}
                        </div>
                    </div>
                    <div style="display:flex;align-items:center;gap:0.65rem;">
                        <span style="font-size:1.18rem;font-weight:800;color:#60A5FA;">{c['overall_score']:.1f}%</span>
                        {status_tag_html(current_status)}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(score_bar_html(c["overall_score"], "Overall Match Score"), unsafe_allow_html=True)

        with st.expander(f"Skills, Interview Questions & Decision — {c['candidate_name']}", expanded=(idx == 1)):
            s1, s2 = st.columns(2)
            with s1:
                st.markdown("**Matched Skills**")
                st.markdown(skill_pills_html(c["matched_required_skills"], "matched"), unsafe_allow_html=True)
            with s2:
                st.markdown("**Missing Skills**")
                st.markdown(skill_pills_html(c["missing_required_skills"], "missing", "Zero required gaps"), unsafe_allow_html=True)

            if app.get("hr_notes"):
                st.info(f"HR Note: {app['hr_notes']}")

            st.markdown("**Suggested Interview Questions**")
            for q_idx, q in enumerate(c.get("interview_questions", []), start=1):
                st.markdown(f"{q_idx}. {q}")

            remarks_val = st.text_area(
                "Manager Decision Notes",
                value=app.get("manager_notes", ""),
                height=75,
                key=f"mgr_remarks_{app_id}",
                placeholder="Optional feedback synced back to HR and Candidate status...",
            )

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button(
                    "Approve",
                    type="primary",
                    key=f"mgr_btn_approve_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Offer Approved", manager_notes=remarks_val)
                    st.success(f"{c['candidate_name']} approved for hire.")
                    st.rerun()
            with b2:
                if st.button(
                    "Schedule Interview",
                    key=f"mgr_btn_interview_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Final Panel Scheduled", manager_notes=remarks_val)
                    st.info(f"Interview scheduled for {c['candidate_name']}.")
                    st.rerun()
            with b3:
                if st.button(
                    "Reject",
                    key=f"mgr_btn_reject_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Not Selected", manager_notes=remarks_val)
                    st.warning(f"{c['candidate_name']} marked Not Selected.")
                    st.rerun()
