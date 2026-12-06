"""Candidate / Employee Portal for HireSense AI (Zero Emojis, Clean Empty-Start Flow)."""

from __future__ import annotations

import html
from typing import Any, Dict, Optional
import streamlit as st

from utils.matcher import compute_resume_readiness, score_candidate_for_job
from utils.storage import add_application, get_all_applications, get_all_jobs
from utils.ui_helpers import (
    cached_scan_uploaded_file,
    render_hero_banner,
    render_kpi_grid,
    score_bar_html,
    skill_pills_html,
    status_tag_html,
)


def _render_job_opening_card(job: Dict[str, Any]) -> None:
    req_skills = job.get("required_skills", [])
    pref_skills = job.get("preferred_skills", [])
    min_exp = job.get("target_experience_years", 3.0)

    st.markdown(
        f"""
        <div class="exec-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-size:1.08rem;font-weight:700;color:#F8FAFC;">{html.escape(job.get('job_title', 'Role'))}</div>
                    <div style="font-size:0.8rem;color:#94A3B8;margin-top:0.2rem;">
                        Department: {html.escape(job.get('department', 'Engineering'))} &nbsp;|&nbsp;
                        Location: {html.escape(job.get('location', 'Hybrid'))} &nbsp;|&nbsp;
                        Min Experience: {min_exp:.0f}+ Years &nbsp;|&nbsp;
                        Education: {html.escape(job.get('target_education', 'Bachelor'))}
                    </div>
                </div>
                <span class="status-tag tag-shortlisted">Active Requisition</span>
            </div>
            <p style="font-size:0.85rem;color:#CBD5E1;margin:0.65rem 0 0.5rem 0;line-height:1.5;">
                {html.escape(job.get('company_needs') or job.get('description_text', '')[:220])}
            </p>
            <div class="micro-label" style="margin-top:0.55rem;">Required Skills</div>
            {skill_pills_html(req_skills, variant="preferred")}
            <div class="micro-label" style="margin-top:0.45rem;">Preferred Skills</div>
            {skill_pills_html(pref_skills, variant="neutral", empty_label="None specified")}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_candidate_portal(user: Dict[str, str]) -> None:
    """Renders Candidate & Employee application, ATS readiness, and status portal."""
    cand_name = user.get("full_name", "Applicant")
    cand_email = user.get("email", "").lower()
    cand_company = user.get("company") or "Independent"

    active_jobs = get_all_jobs(active_only=True)
    all_apps = get_all_applications()
    my_apps = [a for a in all_apps if (a.get("candidate_email") or "").lower() == cand_email]

    shortlisted_count = sum(
        1 for a in my_apps
        if a.get("status") in ("Shortlisted for Manager", "Final Panel Scheduled", "Offer Approved")
    )
    approved_count = sum(1 for a in my_apps if a.get("status") == "Offer Approved")

    with st.sidebar:
        st.markdown('<div class="micro-label" style="margin-bottom:0.4rem;">Candidate Navigation</div>', unsafe_allow_html=True)
        nav = st.radio(
            "Navigate Candidate Portal",
            [
                "Apply & ATS Readiness",
                "Open Requisitions",
                "My Application Status",
            ],
            key="cand_sidebar_nav",
            label_visibility="collapsed",
        )

    render_hero_banner(
        eyebrow="Candidate & Employee Workspace",
        title=f"Candidate Portal — {cand_name}",
        subtitle=(
            "Browse company openings published by HR, run an ATS readiness scan on your resume, "
            "submit your application directly to HR, and track status updates."
        ),
        chips=[
            f"Organization: {cand_company}",
            f"Open Requisitions: {len(active_jobs)}",
            f"My Applications: {len(my_apps)}",
        ],
    )

    render_kpi_grid([
        ("Open Requisitions", str(len(active_jobs)), "Published by HR"),
        ("My Applications", str(len(my_apps)), "Submitted applications"),
        ("Shortlisted / Active", str(shortlisted_count), "Advancing in pipeline"),
        ("Offer Approved", str(approved_count), "Final hiring stage"),
    ])

    if nav == "Open Requisitions":
        st.subheader("Active Company Requisitions")
        if not active_jobs:
            st.info("No active company requisitions have been published yet. Requisitions created by HR will appear here.")
            return
        for job in active_jobs:
            _render_job_opening_card(job)
            with st.expander(f"Full Job Description — {job.get('job_title')}", expanded=False):
                st.text(job.get("description_text", ""))
        return

    if nav == "My Application Status":
        st.subheader("My Applications & Status")
        if not my_apps:
            st.info("You have 0 submitted applications. Go to 'Apply & ATS Readiness' to upload a resume and apply.")
            return

        job_lookup = {j["job_id"]: j for j in get_all_jobs(active_only=False)}
        for app in my_apps:
            job = job_lookup.get(app.get("job_id"), {})
            job_title = job.get("job_title", "Company Role")
            resume_proxy = {
                "candidate_name": app.get("candidate_name"),
                "filename": app.get("filename"),
                "text": app.get("resume_text", ""),
                "email": app.get("email"),
                "phone": app.get("phone"),
                "linkedin": app.get("linkedin"),
                "github": app.get("github"),
                "page_count": app.get("page_count", 1),
                "extraction_method": app.get("extraction_method", "Parsed"),
            }
            eval_res = score_candidate_for_job(resume_proxy, job) if job else None

            st.markdown(
                f"""
                <div class="exec-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                        <div>
                            <div style="font-size:1.05rem;font-weight:700;color:#F8FAFC;">{html.escape(job_title)}</div>
                            <div style="font-size:0.8rem;color:#94A3B8;margin-top:0.15rem;">
                                File: <code>{html.escape(app.get('filename', 'resume'))}</code> &nbsp;|&nbsp;
                                Submitted: {html.escape(app.get('submitted_at', ''))} &nbsp;|&nbsp;
                                Updated: {html.escape(app.get('updated_at', ''))}
                            </div>
                        </div>
                        {status_tag_html(app.get('status', 'Submitted'))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if eval_res:
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(score_bar_html(eval_res["overall_score"], "Overall Role Alignment"), unsafe_allow_html=True)
                with c2:
                    st.markdown(score_bar_html(eval_res["skill_match_score"], "Required Skill Match"), unsafe_allow_html=True)
                with c3:
                    st.markdown(score_bar_html(eval_res["semantic_score"], "Context Relevance"), unsafe_allow_html=True)

                with st.expander("Skill Alignment & Reviewer Notes", expanded=False):
                    sc1, sc2 = st.columns(2)
                    with sc1:
                        st.markdown("**Matched Skills**")
                        st.markdown(skill_pills_html(eval_res["matched_required_skills"], "matched"), unsafe_allow_html=True)
                    with sc2:
                        st.markdown("**Missing Skills**")
                        st.markdown(skill_pills_html(eval_res["missing_required_skills"], "missing", "None missing"), unsafe_allow_html=True)
                    if app.get("hr_notes"):
                        st.info(f"HR Review Note: {app['hr_notes']}")
                    if app.get("manager_notes"):
                        st.success(f"Hiring Manager Feedback: {app['manager_notes']}")
        return

    # Default View: Apply & ATS Readiness
    left_col, right_col = st.columns([1.15, 1.35], gap="large")
    target_job: Optional[Dict[str, Any]] = None

    with left_col:
        st.markdown("#### 1. Select Requisition & Upload Resume")
        if active_jobs:
            job_options = {f"{j['job_title']} ({j.get('department', 'Dept')})": j for j in active_jobs}
            selected_label = st.selectbox(
                "Target Company Opening",
                list(job_options.keys()),
                key="cand_target_job_select",
            )
            target_job = job_options[selected_label]
            _render_job_opening_card(target_job)
        else:
            st.warning(
                "No job openings are currently published by HR. You can still scan your resume "
                "below for general ATS readiness; submission unlocks as soon as HR publishes a role."
            )

        uploaded_file = st.file_uploader(
            "Upload Resume (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt"],
            key="cand_resume_uploader",
            help="Supports multi-column PDFs, custom embedded fonts, DOCX tables, and scanned PDFs.",
        )

    with right_col:
        st.markdown("#### 2. ATS Readiness & Application Submission")

        if uploaded_file is None:
            role_note = (
                f"benchmark alignment against <strong>{html.escape(target_job.get('job_title', ''))}</strong>"
                if target_job
                else "inspect extracted skills and structural resume completeness"
            )
            st.markdown(
                f"""
                <div class="exec-card" style="padding:2rem 1.5rem;">
                    <div class="micro-label" style="color:#60A5FA;margin-bottom:0.4rem;">Ready for Document Scan</div>
                    <div style="font-size:1.05rem;font-weight:700;color:#F8FAFC;">Upload a Resume to Start</div>
                    <p style="font-size:0.86rem;color:#94A3B8;margin:0.45rem 0 0 0;line-height:1.55;">
                        Upload a PDF, DOCX, or TXT resume to extract skills, verify completeness, and {role_note}.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        with st.spinner("Scanning document layout and extracting skills..."):
            parsed = cached_scan_uploaded_file(uploaded_file.getvalue(), uploaded_file.name)

        if not parsed.get("is_valid"):
            st.error(parsed.get("error") or "Unable to extract readable text from the uploaded file.")
            return

        readiness = compute_resume_readiness(parsed, target_job)
        preview = readiness["role_preview"]

        st.success(
            f"Parsed {parsed['filename']} via {parsed.get('extraction_method')} "
            f"({parsed.get('page_count', 1)} page(s), {readiness['word_count']} words)"
        )

        m1, m2, m3 = st.columns(3)
        m1.metric("ATS Completeness", f"{readiness['completeness_score']:.0f}%", readiness["readiness_grade"])
        m2.metric("Role Match Score", f"{preview['overall_score']:.1f}%" if preview else "N/A", preview["recommendation"] if preview else "No role selected")
        m3.metric("Skills Detected", f"{len(readiness['all_skills'])}", f"~{readiness['years_experience']:.1f} yrs exp")

        st.markdown(score_bar_html(readiness["completeness_score"], "Structural Completeness"), unsafe_allow_html=True)
        if preview and target_job:
            st.markdown(score_bar_html(preview["overall_score"], f"Role Alignment — {target_job['job_title']}"), unsafe_allow_html=True)

        check_items = []
        for chk_label, passed in readiness["checks"].items():
            prefix = "PASS" if passed else "MISS"
            cls = "skill-matched" if passed else "skill-missing"
            check_items.append(f'<span class="skill-pill {cls}">[{prefix}] {html.escape(chk_label)}</span>')
        st.markdown(f'<div class="skill-pill-wrap">{"".join(check_items)}</div>', unsafe_allow_html=True)

        tab_skills, tab_tips, tab_text = st.tabs(["Skills & Gaps", "Recommendations", "Extracted Text"])
        with tab_skills:
            if preview:
                st.markdown("**Matched Role Requirements**")
                st.markdown(skill_pills_html(preview["matched_required_skills"], "matched"), unsafe_allow_html=True)
                st.markdown("**Missing Required Skills**")
                st.markdown(skill_pills_html(preview["missing_required_skills"], "missing", "None missing"), unsafe_allow_html=True)
            st.markdown("**All Skills Extracted**")
            st.markdown(skill_pills_html(readiness["all_skills"], "preferred"), unsafe_allow_html=True)

        with tab_tips:
            if readiness["tips"]:
                for tip in readiness["tips"]:
                    st.info(tip)
            else:
                st.success("All structural and keyword readiness checks satisfied.")

        with tab_text:
            st.text_area(
                "Normalized Extracted Text",
                value=parsed.get("text", ""),
                height=220,
                key="cand_extracted_text_preview",
            )

        st.markdown("---")
        if target_job is None:
            st.info("Wait for HR to publish a requisition before submitting an application.")
            return

        applicant_display_name = st.text_input(
            "Confirm Full Name for Application",
            value=cand_name or parsed.get("candidate_name", ""),
            key="cand_apply_name_input",
        )
        if st.button(
            f"Submit Application to {target_job['job_title']}",
            type="primary",
            key="cand_submit_application_btn",
            use_container_width=True,
        ):
            saved_app = add_application(
                job_id=target_job["job_id"],
                resume_data=parsed,
                candidate_name=applicant_display_name.strip() or cand_name,
                candidate_email=cand_email,
                source="Candidate Portal",
                status="Submitted",
            )
            st.success(
                f"Application {saved_app['app_id']} submitted for {target_job['job_title']}. "
                "Your resume is now visible in the HR Recruiter Portal under Received from Candidate Portal."
            )
