"""Hiring Manager Executive Portal for HireSense AI (Zero Emojis)."""

from __future__ import annotations

import html
from typing import Any, Dict, List
import plotly.graph_objects as go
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


_CHART_PALETTE = ["#3B82F6", "#6366F1", "#10B981", "#F59E0B", "#8B5CF6"]


def _build_radar_comparison_chart(evaluated_candidates: List[Dict[str, Any]]) -> go.Figure:
    """Renders dark-slate Plotly competency radar across shortlisted candidates."""
    fig = go.Figure()
    if not evaluated_candidates:
        return fig

    axes = list(evaluated_candidates[0]["category_scores"].keys())
    closed_axes = axes + [axes[0]]

    for idx, cand in enumerate(evaluated_candidates[:5]):
        vals = [cand["category_scores"].get(ax, 0.0) for ax in axes]
        vals.append(vals[0])
        color = _CHART_PALETTE[idx % len(_CHART_PALETTE)]
        fig.add_trace(
            go.Scatterpolar(
                r=vals,
                theta=closed_axes,
                fill="toself",
                name=f"{cand['candidate_name']} ({cand['overall_score']:.1f}%)",
                line=dict(color=color, width=2.3),
                opacity=0.82,
            )
        )

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(17, 24, 39, 0.65)",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="#1E293B",
                tickfont=dict(color="#94A3B8", size=10),
            ),
            angularaxis=dict(
                gridcolor="#1E293B",
                tickfont=dict(color="#E2E8F0", size=11),
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC", family="Inter, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=28, b=65),
        height=400,
    )
    return fig


def _build_pillar_bar_chart(evaluated_candidates: List[Dict[str, Any]]) -> go.Figure:
    """Renders grouped scoring-pillar comparison chart."""
    fig = go.Figure()
    if not evaluated_candidates:
        return fig

    names = [c["candidate_name"] for c in evaluated_candidates[:6]]
    fig.add_trace(
        go.Bar(
            name="Skill Coverage (50%)",
            x=names,
            y=[c["skill_match_score"] for c in evaluated_candidates[:6]],
            marker_color="#3B82F6",
        )
    )
    fig.add_trace(
        go.Bar(
            name="TF-IDF Context (40%)",
            x=names,
            y=[c["semantic_score"] for c in evaluated_candidates[:6]],
            marker_color="#6366F1",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Experience Fit (10%)",
            x=names,
            y=[c["experience_fit_score"] for c in evaluated_candidates[:6]],
            marker_color="#10B981",
        )
    )

    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17, 24, 39, 0.5)",
        font=dict(color="#F8FAFC", family="Inter, sans-serif"),
        yaxis=dict(range=[0, 105], title="Score (%)", gridcolor="#1E293B"),
        xaxis=dict(gridcolor="#1E293B"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
        margin=dict(l=35, r=25, t=25, b=65),
        height=400,
    )
    return fig


def render_manager_portal(user: Dict[str, str]) -> None:
    """Renders Hiring Manager finalist evaluation, charts, interview guides, and approvals."""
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
    avg_match = (
        round(sum(c["overall_score"] for c in evaluated_shortlist) / len(evaluated_shortlist), 1)
        if evaluated_shortlist
        else 0.0
    )

    with st.sidebar:
        st.markdown('<div class="micro-label" style="margin-bottom:0.4rem;">Executive Navigation</div>', unsafe_allow_html=True)
        mgr_nav = st.radio(
            "Manager Workspace",
            ["Executive Review Queue", "Side-by-Side Comparison"],
            key="mgr_sidebar_nav",
            label_visibility="collapsed",
        )
        st.markdown("---")
        status_scope = st.multiselect(
            "Filter Shortlist Stage",
            options=["Shortlisted for Manager", "Final Panel Scheduled", "Offer Approved"],
            default=["Shortlisted for Manager", "Final Panel Scheduled", "Offer Approved"],
            key="mgr_status_multiselect",
        )

    render_hero_banner(
        eyebrow="Hiring Manager Executive Suite",
        title=f"Finalist Evaluation Console — {user.get('full_name', 'Hiring Manager')}",
        subtitle=(
            "Review HR-shortlisted candidates, compare cross-domain competency charts side-by-side, "
            "inspect targeted skill-gap interview questions, and issue synchronized hiring approvals."
        ),
        chips=[
            f"Active Requisitions: {len(active_jobs)}",
            f"HR Shortlisted: {len(evaluated_shortlist)}",
            f"Average Match Score: {avg_match:.1f}%",
        ],
    )

    render_kpi_grid([
        ("Active Requisitions", str(len(active_jobs)), "Open company roles"),
        ("Total Applicants", str(len(all_apps)), "Across hiring pipeline"),
        ("HR Shortlisted", str(len(evaluated_shortlist)), "Qualified finalists"),
        ("Average Match Score", f"{avg_match:.1f}%", "Shortlist composite fit"),
    ])

    if not evaluated_shortlist:
        st.info(
            "No finalists are currently shortlisted by HR. Use the HR Recruiter Portal to shortlist candidates."
        )
        return

    filtered_list = [c for c in evaluated_shortlist if c["app"].get("status") in status_scope]

    if mgr_nav == "Side-by-Side Comparison":
        st.subheader("Side-by-Side Shortlisted Candidate Comparison")
        cand_names = [f"{c['candidate_name']} — {c['job_title']} ({c['overall_score']:.1f}%)" for c in evaluated_shortlist]
        chosen_labels = st.multiselect(
            "Select Shortlisted Candidates to Compare",
            options=cand_names,
            default=cand_names[: min(3, len(cand_names))],
            key="mgr_compare_multiselect",
        )
        chosen = [c for c, lbl in zip(evaluated_shortlist, cand_names) if lbl in chosen_labels]

        if not chosen:
            st.warning("Select one or more shortlisted candidates to display comparison analytics.")
            return

        ch1, ch2 = st.columns(2, gap="large")
        with ch1:
            st.markdown("##### Domain Competency Radar")
            st.plotly_chart(_build_radar_comparison_chart(chosen), use_container_width=True, key="mgr_radar_chart")
        with ch2:
            st.markdown("##### Scoring Pillar Comparison")
            st.plotly_chart(_build_pillar_bar_chart(chosen), use_container_width=True, key="mgr_bar_chart")

        st.markdown("##### Executive Comparison Matrix")
        matrix_cols = st.columns(len(chosen[:4]), gap="medium")
        for col, c in zip(matrix_cols, chosen[:4]):
            app = c["app"]
            with col:
                st.markdown(
                    f"""
                    <div class="exec-card">
                        <div style="font-size:1.02rem;font-weight:700;color:#F8FAFC;">{html.escape(c['candidate_name'])}</div>
                        <div style="font-size:0.78rem;color:#94A3B8;margin-bottom:0.45rem;">{html.escape(c['job_title'])}</div>
                        {status_tag_html(app.get('status', 'Shortlisted for Manager'))}
                        <div style="font-size:1.45rem;font-weight:800;color:#60A5FA;margin:0.55rem 0 0.25rem 0;">
                            {c['overall_score']:.1f}%
                        </div>
                        <div style="font-size:0.78rem;color:#CBD5E1;">
                            Skill Match: <strong>{c['skill_match_score']:.1f}%</strong><br>
                            Experience: <strong>~{c['years_experience']:.1f} yrs</strong><br>
                            Education: {html.escape(c['education_level'])}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("**Matched Skills**")
                st.markdown(skill_pills_html(c["matched_required_skills"][:6], "matched"), unsafe_allow_html=True)
                st.markdown("**Skill Gaps**")
                st.markdown(skill_pills_html(c["missing_required_skills"][:5], "missing", "No critical gaps"), unsafe_allow_html=True)
        return

    # Default View: Executive Review Queue
    st.subheader("HR-Shortlisted Finalist Queue")

    if len(filtered_list) >= 2:
        with st.expander("Shortlist Skill & Score Comparison Charts", expanded=True):
            vc1, vc2 = st.columns(2, gap="large")
            with vc1:
                st.plotly_chart(_build_radar_comparison_chart(filtered_list), use_container_width=True, key="mgr_dash_radar")
            with vc2:
                st.plotly_chart(_build_pillar_bar_chart(filtered_list), use_container_width=True, key="mgr_dash_bar")

    if not filtered_list:
        st.info("No candidates match the selected sidebar stage filter.")
        return

    for idx, c in enumerate(filtered_list, start=1):
        app = c["app"]
        app_id = app["app_id"]
        current_status = app.get("status", "Shortlisted for Manager")

        st.markdown(
            f"""
            <div class="exec-card">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.6rem;">
                    <div>
                        <div style="font-size:1.1rem;font-weight:700;color:#F8FAFC;">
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
                        <span style="font-size:1.2rem;font-weight:800;color:#60A5FA;">{c['overall_score']:.1f}%</span>
                        {status_tag_html(current_status)}
                    </div>
                </div>
                <p style="font-size:0.85rem;color:#CBD5E1;margin:0.7rem 0 0.25rem 0;line-height:1.5;">
                    <strong>Executive Summary:</strong> {html.escape(c['executive_summary'])}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(score_bar_html(c["overall_score"], "Overall Fit"), unsafe_allow_html=True)
        with m2:
            st.markdown(score_bar_html(c["skill_match_score"], "Skill Coverage"), unsafe_allow_html=True)
        with m3:
            st.markdown(score_bar_html(c["semantic_score"], "Context Alignment"), unsafe_allow_html=True)

        with st.expander(f"Interview Focus Areas & Final Decision — {c['candidate_name']}", expanded=(idx == 1)):
            d1, d2 = st.columns(2)
            with d1:
                st.markdown("**Verified Role Competencies**")
                st.markdown(skill_pills_html(c["matched_required_skills"], "matched"), unsafe_allow_html=True)
                st.markdown("**Preferred Bonus Skills**")
                st.markdown(skill_pills_html(c["matched_preferred_skills"], "preferred"), unsafe_allow_html=True)
            with d2:
                st.markdown("**Skill Gaps to Probe**")
                st.markdown(skill_pills_html(c["missing_required_skills"], "missing", "Zero required gaps"), unsafe_allow_html=True)
                if app.get("hr_notes"):
                    st.info(f"HR Recruiter Assessment: {app['hr_notes']}")

            st.markdown("**Generated Interview Focus Questions**")
            for q_idx, q in enumerate(c.get("interview_questions", []), start=1):
                st.markdown(f"{q_idx}. {q}")

            st.markdown("---")
            remarks_val = st.text_area(
                "Hiring Manager Written Feedback (Synced Across Portals)",
                value=app.get("manager_notes", ""),
                height=80,
                key=f"mgr_remarks_{app_id}",
                placeholder="Enter interview panel observations, hiring approval notes, or reason for returning to HR...",
            )

            dc1, dc2, dc3 = st.columns(3)
            with dc1:
                if st.button(
                    "Approve for Hire",
                    type="primary",
                    key=f"mgr_btn_approve_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Offer Approved", manager_notes=remarks_val)
                    st.success(f"{c['candidate_name']} marked Offer Approved.")
                    st.rerun()
            with dc2:
                if st.button(
                    "Schedule Final Panel",
                    key=f"mgr_btn_panel_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Final Panel Scheduled", manager_notes=remarks_val)
                    st.info(f"Final panel scheduled for {c['candidate_name']}.")
                    st.rerun()
            with dc3:
                if st.button(
                    "Return to HR",
                    key=f"mgr_btn_return_{app_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Under HR Review", manager_notes=remarks_val)
                    st.warning(f"{c['candidate_name']} returned to HR Recruiter review queue.")
                    st.rerun()
