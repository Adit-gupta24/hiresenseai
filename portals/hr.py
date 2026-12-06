"""HR Recruiter Portal for HireSense AI (Zero Emojis, Source Tracking, Clean Empty Start)."""

from __future__ import annotations

import html
import io
from typing import Any, Dict, List
import pandas as pd
import streamlit as st

from utils.matcher import extract_skills_from_text, parse_skill_string, score_candidate_for_job
from utils.seed_data import JOB_PRESETS
from utils.storage import (
    add_application,
    delete_job,
    get_all_applications,
    get_all_jobs,
    update_application_decision,
    upsert_job,
)
from utils.ui_helpers import (
    cached_scan_uploaded_file,
    render_hero_banner,
    render_kpi_grid,
    score_bar_html,
    skill_pills_html,
    source_tag_html,
    status_tag_html,
)


def _render_job_builder_tab(all_jobs: List[Dict[str, Any]]) -> None:
    """Custom Company Needs & Job Requisition Builder synced across all portals."""
    st.subheader("Custom Company Needs & Job Builder")
    st.caption(
        "Create or customize job requisitions. Required skills, company requirements, and thresholds "
        "save immediately to shared storage across Candidate and Hiring Manager portals."
    )

    mode_opts = ["Create New Requisition", "Edit Existing Requisition"] if all_jobs else ["Create New Requisition"]
    mode = st.radio(
        "Requisition Mode",
        mode_opts,
        horizontal=True,
        key="hr_job_builder_mode",
    )

    if "hr_jb_req_tags" not in st.session_state:
        st.session_state["hr_jb_req_tags"] = []
    if "hr_jb_pref_tags" not in st.session_state:
        st.session_state["hr_jb_pref_tags"] = []
    if "hr_jb_loaded_key" not in st.session_state:
        st.session_state["hr_jb_loaded_key"] = None

    editing_job: Dict[str, Any] = {}
    if mode == "Edit Existing Requisition" and all_jobs:
        job_map = {f"{j['job_title']} ({j['job_id']})": j for j in all_jobs}
        sel_label = st.selectbox(
            "Select Requisition to Edit",
            list(job_map.keys()),
            key="hr_jb_select_existing",
        )
        editing_job = job_map[sel_label]
        load_token = f"edit_{editing_job['job_id']}"
    else:
        preset_names = ["Blank Custom Requisition"] + list(JOB_PRESETS.keys())
        preset_choice = st.selectbox(
            "Optional Role Template",
            preset_names,
            key="hr_jb_preset_template",
        )
        if preset_choice != "Blank Custom Requisition":
            p = JOB_PRESETS[preset_choice]
            editing_job = {
                "job_id": None,
                "job_title": p["job_title"],
                "department": p.get("department", "Engineering"),
                "location": p.get("location", "Hybrid / Remote"),
                "company_needs": p.get("company_needs", ""),
                "description_text": p["description_text"],
                "required_skills": parse_skill_string(p["required_skills"]),
                "preferred_skills": parse_skill_string(p["preferred_skills"]),
                "target_experience_years": p.get("target_experience_years", 4.0),
                "target_education": p.get("target_education", "Bachelor"),
                "threshold": p.get("threshold", 60.0),
                "is_active": True,
            }
        else:
            editing_job = {
                "job_id": None,
                "job_title": "",
                "department": "Engineering",
                "location": "Remote",
                "company_needs": "",
                "description_text": "",
                "required_skills": [],
                "preferred_skills": [],
                "target_experience_years": 3.0,
                "target_education": "Bachelor",
                "threshold": 60.0,
                "is_active": True,
            }
        load_token = f"new_{preset_choice}"

    if st.session_state["hr_jb_loaded_key"] != load_token:
        st.session_state["hr_jb_req_tags"] = list(editing_job.get("required_skills", []))
        st.session_state["hr_jb_pref_tags"] = list(editing_job.get("preferred_skills", []))
        st.session_state["hr_jb_title_input"] = editing_job.get("job_title", "")
        st.session_state["hr_jb_dept_input"] = editing_job.get("department", "Engineering")
        st.session_state["hr_jb_loc_input"] = editing_job.get("location", "Hybrid / Remote")
        st.session_state["hr_jb_needs_input"] = editing_job.get("company_needs", "")
        st.session_state["hr_jb_desc_input"] = editing_job.get("description_text", "")
        st.session_state["hr_jb_exp_input"] = float(editing_job.get("target_experience_years", 3.0))
        st.session_state["hr_jb_edu_input"] = editing_job.get("target_education", "Bachelor")
        st.session_state["hr_jb_thresh_input"] = float(editing_job.get("threshold", 60.0))
        st.session_state["hr_jb_active_input"] = bool(editing_job.get("is_active", True))
        st.session_state["hr_jb_loaded_key"] = load_token

    c1, c2, c3 = st.columns([2, 1.3, 1.2])
    with c1:
        job_title = st.text_input("Job Title", key="hr_jb_title_input", placeholder="e.g., Senior ML Engineer")
    with c2:
        department = st.text_input("Department", key="hr_jb_dept_input")
    with c3:
        location = st.text_input("Location", key="hr_jb_loc_input")

    company_needs = st.text_area(
        "Company Requirements Summary",
        height=75,
        key="hr_jb_needs_input",
        placeholder="Describe priority business outcomes and technical expectations...",
    )

    desc_col, btn_col = st.columns([4.2, 1.1])
    with desc_col:
        description_text = st.text_area(
            "Full Job Description",
            height=175,
            key="hr_jb_desc_input",
            placeholder="Paste detailed job responsibilities and qualifications...",
        )
    with btn_col:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Auto-Extract Skills", key="hr_jb_auto_extract", use_container_width=True):
            combined = f"{company_needs}\n{description_text}"
            detected = extract_skills_from_text(combined).get("all_skills", [])
            if detected:
                existing_low = {s.lower() for s in st.session_state["hr_jb_req_tags"]}
                for sk in detected:
                    if sk.lower() not in existing_low:
                        st.session_state["hr_jb_req_tags"].append(sk)
                        existing_low.add(sk.lower())
                st.success(f"Detected {len(detected)} skills.")
                st.rerun()
            else:
                st.warning("No matching taxonomy skills found in text.")

    st.markdown("##### Required Skills")
    req_tags: List[str] = st.session_state["hr_jb_req_tags"]
    st.markdown(skill_pills_html(req_tags, variant="preferred", empty_label="No required skills configured"), unsafe_allow_html=True)

    add_col1, add_col2, rem_col = st.columns([2.2, 0.9, 1.8])
    with add_col1:
        new_req_raw = st.text_input(
            "Add Required Skills (comma-separated)",
            placeholder="e.g., Python, ML, Postgres, Docker",
            key="hr_jb_add_req_text",
        )
    with add_col2:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Add Required", key="hr_jb_add_req_btn", use_container_width=True):
            for sk in parse_skill_string(new_req_raw):
                if sk.lower() not in {x.lower() for x in req_tags}:
                    req_tags.append(sk)
            st.rerun()
    with rem_col:
        if req_tags:
            to_remove = st.multiselect("Remove Required Skills", options=req_tags, key="hr_jb_rem_req_multi")
            if to_remove and st.button("Remove Selected Required", key="hr_jb_rem_req_btn"):
                st.session_state["hr_jb_req_tags"] = [s for s in req_tags if s not in to_remove]
                st.rerun()

    st.markdown("##### Preferred Skills")
    pref_tags: List[str] = st.session_state["hr_jb_pref_tags"]
    st.markdown(skill_pills_html(pref_tags, variant="neutral", empty_label="No preferred skills configured"), unsafe_allow_html=True)

    p_add1, p_add2, p_rem = st.columns([2.2, 0.9, 1.8])
    with p_add1:
        new_pref_raw = st.text_input(
            "Add Preferred Skills (comma-separated)",
            placeholder="e.g., Kubernetes, GraphQL, FastAPI",
            key="hr_jb_add_pref_text",
        )
    with p_add2:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Add Preferred", key="hr_jb_add_pref_btn", use_container_width=True):
            for sk in parse_skill_string(new_pref_raw):
                if sk.lower() not in {x.lower() for x in pref_tags}:
                    pref_tags.append(sk)
            st.rerun()
    with p_rem:
        if pref_tags:
            pref_to_remove = st.multiselect("Remove Preferred Skills", options=pref_tags, key="hr_jb_rem_pref_multi")
            if pref_to_remove and st.button("Remove Selected Preferred", key="hr_jb_rem_pref_btn"):
                st.session_state["hr_jb_pref_tags"] = [s for s in pref_tags if s not in pref_to_remove]
                st.rerun()

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        min_exp = st.number_input("Minimum Experience (Years)", min_value=0.0, max_value=25.0, step=0.5, key="hr_jb_exp_input")
    with p2:
        edu_target = st.selectbox("Target Education", ["Any", "Associate", "Bachelor", "Master", "Doctorate"], key="hr_jb_edu_input")
    with p3:
        thresh = st.slider("Pass Threshold (%)", min_value=30.0, max_value=90.0, step=5.0, key="hr_jb_thresh_input")
    with p4:
        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        is_active = st.checkbox("Publish to Candidate Portal", key="hr_jb_active_input")

    act1, act2 = st.columns([2.5, 1])
    with act1:
        if st.button("Save & Publish Requisition", type="primary", key="hr_jb_save_btn", use_container_width=True):
            if not job_title.strip():
                st.error("Enter a Job Title before saving.")
            else:
                saved = upsert_job({
                    "job_id": editing_job.get("job_id"),
                    "job_title": job_title,
                    "department": department,
                    "location": location,
                    "company_needs": company_needs,
                    "description_text": description_text or company_needs,
                    "required_skills": req_tags,
                    "preferred_skills": pref_tags,
                    "target_experience_years": min_exp,
                    "target_education": edu_target,
                    "threshold": thresh,
                    "is_active": is_active,
                })
                st.session_state["hr_jb_loaded_key"] = f"edit_{saved['job_id']}"
                st.success(f"Saved requisition {saved['job_title']} ({saved['job_id']}). Live across all portals.")
                st.rerun()
    with act2:
        if mode == "Edit Existing Requisition" and editing_job.get("job_id"):
            if st.button("Delete Requisition", key="hr_jb_del_btn", use_container_width=True):
                delete_job(editing_job["job_id"])
                st.session_state["hr_jb_loaded_key"] = None
                st.warning("Requisition deleted.")
                st.rerun()


def render_hr_portal(user: Dict[str, str]) -> None:
    """Renders HR Talent Acquisition screening, source tracking, job customization, and export."""
    all_jobs = get_all_jobs(active_only=False)
    all_apps = get_all_applications()

    cand_portal_count = sum(1 for a in all_apps if "candidate" in (a.get("source") or "").lower())
    hr_direct_count = len(all_apps) - cand_portal_count
    shortlisted_total = sum(1 for a in all_apps if a.get("status") == "Shortlisted for Manager")
    pending_total = sum(1 for a in all_apps if a.get("status") in ("Submitted", "Under HR Review"))
    hr_company = user.get("company") or "Enterprise"

    with st.sidebar:
        st.markdown('<div class="micro-label" style="margin-bottom:0.4rem;">HR Recruiter Navigation</div>', unsafe_allow_html=True)
        hr_menu = st.radio(
            "HR Workspace",
            ["Screening Engine & Leaderboard", "Custom Company Needs & Job Builder"],
            key="hr_sidebar_nav",
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.markdown('<div class="micro-label" style="margin-bottom:0.4rem;">Scoring Weights</div>', unsafe_allow_html=True)
        w_skill = st.slider("Skill Coverage Weight", 0.1, 0.8, 0.50, 0.05, key="hr_w_skill")
        w_sem = st.slider("Context Relevance Weight", 0.1, 0.8, 0.40, 0.05, key="hr_w_sem")
        w_exp = st.slider("Experience Fit Weight", 0.0, 0.5, 0.10, 0.05, key="hr_w_exp")

    render_hero_banner(
        eyebrow=f"HR Talent Acquisition / {hr_company}",
        title=f"Recruiter Screening Console — {user.get('full_name', 'Recruiter')}",
        subtitle=(
            "Define custom job requirements, review resumes received from the Candidate Portal alongside "
            "direct HR uploads, shortlist candidates for managers, and export reports."
        ),
        chips=[
            f"Requisitions: {len(all_jobs)}",
            f"Received from Candidate Portal: {cand_portal_count}",
            f"Uploaded Directly by HR: {hr_direct_count}",
        ],
    )

    render_kpi_grid([
        ("Total Pipeline Resumes", str(len(all_apps)), f"Pending review: {pending_total}"),
        ("Received from Candidate Portal", str(cand_portal_count), "Applicant self-submissions"),
        ("Uploaded Directly by HR", str(hr_direct_count), "Direct recruiter uploads"),
        ("Shortlisted for Manager", str(shortlisted_total), f"Active jobs: {len(all_jobs)}"),
    ])

    if hr_menu == "Custom Company Needs & Job Builder":
        _render_job_builder_tab(all_jobs)
        return

    if not all_jobs:
        st.info(
            "No company job requisitions exist yet (0 active roles). Open 'Custom Company Needs & Job Builder' "
            "in the sidebar to create your first job requisition and unlock resume screening."
        )
        return

    job_map = {f"{j['job_title']} ({j.get('department', 'Dept')})": j for j in all_jobs}
    top_c1, top_c2 = st.columns([2.2, 1.8], gap="large")
    with top_c1:
        selected_job_label = st.selectbox(
            "Active Requisition Benchmark",
            list(job_map.keys()),
            key="hr_active_screening_job",
        )
        active_job = job_map[selected_job_label]

        st.markdown(
            f"""
            <div class="exec-card" style="padding:1rem 1.2rem;">
                <div style="font-size:0.92rem;font-weight:700;color:#F8FAFC;">
                    {html.escape(active_job['job_title'])} — Threshold {active_job.get('threshold', 60):.0f}% | Min {active_job.get('target_experience_years', 3):.0f}+ yrs
                </div>
                <div style="font-size:0.8rem;color:#94A3B8;margin:0.25rem 0 0.4rem 0;">
                    {html.escape(active_job.get('company_needs') or 'Evaluated against custom JD and skill matrix.')}
                </div>
                {skill_pills_html(active_job.get('required_skills', []), "preferred")}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with top_c2:
        st.markdown("##### Direct HR Resume Upload")
        uploaded_resumes = st.file_uploader(
            "Upload Candidate Resumes (PDF, DOCX, TXT)",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            key="hr_bulk_uploader",
            help="Multi-column PDFs, embedded fonts, DOCX tables, and scanned PDFs supported.",
        )
        if uploaded_resumes:
            if st.button(
                f"Scan & Screen {len(uploaded_resumes)} Uploaded File(s)",
                type="primary",
                key="hr_process_bulk_btn",
                use_container_width=True,
            ):
                added_cnt = 0
                for uf in uploaded_resumes:
                    parsed = cached_scan_uploaded_file(uf.getvalue(), uf.name)
                    if not parsed.get("is_valid"):
                        st.error(parsed.get("error") or f"Failed to parse {uf.name}")
                        continue
                    add_application(
                        job_id=active_job["job_id"],
                        resume_data=parsed,
                        candidate_name=parsed.get("candidate_name"),
                        candidate_email=parsed.get("email") or "",
                        source="HR Direct Upload",
                        status="Under HR Review",
                    )
                    added_cnt += 1
                if added_cnt > 0:
                    st.success(f"Scanned and added {added_cnt} resume(s) to {active_job['job_title']}.")
                    st.rerun()

    # Source & Pipeline Filters
    f1, f2, f3, f4, f5 = st.columns([1.4, 1.2, 1.1, 1.1, 1.2])
    with f1:
        pool_scope = st.selectbox(
            "Candidate Pool",
            [f"Applicants for {active_job['job_title']}", "All Resumes Across Roles"],
            key="hr_pool_scope",
        )
    with f2:
        source_filter = st.selectbox(
            "Filter Source",
            ["All Sources", "Received from Candidate Portal", "Uploaded Directly by HR"],
            key="hr_source_filter",
        )
    with f3:
        status_filter = st.selectbox(
            "Filter Status",
            [
                "All Statuses",
                "Submitted",
                "Under HR Review",
                "Shortlisted for Manager",
                "On Hold",
                "Not Selected",
                "Final Panel Scheduled",
                "Offer Approved",
            ],
            key="hr_status_filter",
        )
    with f4:
        sort_by = st.selectbox(
            "Sort By",
            ["Overall Score (High to Low)", "Skill Coverage %", "Experience (Years)"],
            key="hr_sort_select",
        )
    with f5:
        search_q = st.text_input(
            "Search Candidate or Skill",
            placeholder="Name or skill...",
            key="hr_search_query",
        )

    candidate_pool = (
        get_all_applications(job_id=active_job["job_id"])
        if pool_scope.startswith("Applicants for")
        else get_all_applications(job_id=None)
    )

    scored_rows: List[Dict[str, Any]] = []
    for app in candidate_pool:
        src_val = app.get("source", "HR Direct Upload")
        is_cand_src = "candidate" in src_val.lower()
        if source_filter == "Received from Candidate Portal" and not is_cand_src:
            continue
        if source_filter == "Uploaded Directly by HR" and is_cand_src:
            continue
        if status_filter != "All Statuses" and app.get("status") != status_filter:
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
        res = score_candidate_for_job(
            resume_proxy,
            active_job,
            weight_skill=w_skill,
            weight_semantic=w_sem,
            weight_experience=w_exp,
        )
        res["app"] = app

        if search_q.strip():
            q = search_q.strip().lower()
            haystack = " ".join([
                res["candidate_name"],
                app.get("filename", ""),
                " ".join(res["all_detected_skills"]),
                " ".join(res["matched_required_skills"]),
            ]).lower()
            if q not in haystack:
                continue

        scored_rows.append(res)

    if sort_by == "Skill Coverage %":
        scored_rows.sort(key=lambda r: (r["skill_match_score"], r["overall_score"]), reverse=True)
    elif sort_by == "Experience (Years)":
        scored_rows.sort(key=lambda r: (r["years_experience"], r["overall_score"]), reverse=True)
    else:
        scored_rows.sort(key=lambda r: (r["overall_score"], r["skill_match_score"]), reverse=True)

    st.markdown("---")
    if not scored_rows:
        st.info(
            "0 resumes found for this view. Candidates applying from the Candidate Portal or files uploaded "
            "above will appear here immediately."
        )
        return

    table_records = []
    for idx, r in enumerate(scored_rows, start=1):
        app = r["app"]
        src_label = (
            "Candidate Portal"
            if "candidate" in (app.get("source") or "").lower()
            else "HR Direct Upload"
        )
        table_records.append({
            "Rank": idx,
            "Candidate": r["candidate_name"],
            "Source": src_label,
            "Status": app.get("status", "Submitted"),
            "Match Score %": r["overall_score"],
            "TF-IDF Context %": r["semantic_score"],
            "Skill Coverage %": r["skill_match_score"],
            "Exp (Yrs)": r["years_experience"],
            "Matched Skills": ", ".join(r["matched_required_skills"]),
            "Missing Skills": ", ".join(r["missing_required_skills"]) or "None",
            "Recommendation": r["recommendation"],
        })

    df_board = pd.DataFrame(table_records)

    hdr_l, hdr_r = st.columns([3, 1.3])
    with hdr_l:
        st.subheader(f"Ranked Candidate Leaderboard ({len(scored_rows)})")
    with hdr_r:
        csv_buf = io.StringIO()
        df_board.to_csv(csv_buf, index=False)
        st.download_button(
            "Export Screening Report (CSV)",
            data=csv_buf.getvalue().encode("utf-8"),
            file_name=f"HireSense_HR_{active_job['job_id']}_Report.csv",
            mime="text/csv",
            key="hr_download_csv_btn",
            use_container_width=True,
        )

    st.dataframe(
        df_board,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Match Score %": st.column_config.ProgressColumn("Match Score %", min_value=0, max_value=100, format="%.1f%%"),
            "TF-IDF Context %": st.column_config.NumberColumn("TF-IDF Context %", format="%.1f%%"),
            "Skill Coverage %": st.column_config.NumberColumn("Skill Coverage %", format="%.1f%%"),
        },
    )

    st.markdown("### Candidate Screening Details & Decisions")
    for idx, r in enumerate(scored_rows, start=1):
        app = r["app"]
        app_id = app["app_id"]
        current_status = app.get("status", "Submitted")
        job_ctx_id = active_job["job_id"]

        st.markdown(
            f"""
            <div class="exec-card">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.6rem;">
                    <div>
                        <div style="font-size:1.08rem;font-weight:700;color:#F8FAFC;">
                            #{idx} {html.escape(r['candidate_name'])}
                            <span style="font-size:0.8rem;font-weight:500;color:#94A3B8;">
                                ({html.escape(app.get('filename', 'resume'))})
                            </span>
                        </div>
                        <div style="font-size:0.79rem;color:#94A3B8;margin-top:0.25rem;display:flex;align-items:center;gap:0.5rem;flex-wrap:wrap;">
                            {source_tag_html(app.get('source', 'HR Direct Upload'))}
                            <span>Experience: ~{r['years_experience']:.1f} yrs</span>
                            <span>| Education: {html.escape(r['education_level'])}</span>
                            <span>| Parser: {html.escape(r.get('extraction_method', 'Parsed'))}</span>
                        </div>
                    </div>
                    <div style="display:flex;align-items:center;gap:0.65rem;">
                        <span style="font-size:1.15rem;font-weight:800;color:#60A5FA;">{r['overall_score']:.1f}%</span>
                        {status_tag_html(current_status)}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2, b3 = st.columns(3)
        with b1:
            st.markdown(score_bar_html(r["overall_score"], "Overall Match Score"), unsafe_allow_html=True)
        with b2:
            st.markdown(score_bar_html(r["skill_match_score"], "Skill Coverage"), unsafe_allow_html=True)
        with b3:
            st.markdown(score_bar_html(r["semantic_score"], "TF-IDF Context Relevance"), unsafe_allow_html=True)

        with st.expander(f"Inspect Skill Breakdown, Resume Text & Actions — {r['candidate_name']}", expanded=(idx == 1)):
            g1, g2 = st.columns(2)
            with g1:
                st.markdown("**Matched Skills**")
                st.markdown(skill_pills_html(r["matched_required_skills"], "matched"), unsafe_allow_html=True)
                if r["matched_preferred_skills"]:
                    st.markdown("**Matched Preferred Skills**")
                    st.markdown(skill_pills_html(r["matched_preferred_skills"], "preferred"), unsafe_allow_html=True)
            with g2:
                st.markdown("**Missing Skills**")
                st.markdown(skill_pills_html(r["missing_required_skills"], "missing", "Zero skill gaps"), unsafe_allow_html=True)
                st.caption(f"Executive Summary: {r['executive_summary']}")

            with st.expander("Full Extracted Resume Text Preview", expanded=False):
                st.text_area(
                    "Extracted Text",
                    value=app.get("resume_text", ""),
                    height=180,
                    key=f"hr_raw_txt_{app_id}_{job_ctx_id}",
                )

            if app.get("manager_notes"):
                st.info(f"Hiring Manager Feedback: {app['manager_notes']}")

            note_val = st.text_input(
                "HR Screening Note",
                value=app.get("hr_notes", ""),
                key=f"hr_note_{app_id}_{job_ctx_id}",
                placeholder="Add recruiter screening rationale for Hiring Manager...",
            )

            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                if st.button(
                    "Shortlist for Manager",
                    type="primary",
                    key=f"hr_btn_shortlist_{app_id}_{job_ctx_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Shortlisted for Manager", hr_notes=note_val)
                    st.success(f"{r['candidate_name']} shortlisted for Hiring Manager review.")
                    st.rerun()
            with ac2:
                if st.button(
                    "Place on Hold",
                    key=f"hr_btn_hold_{app_id}_{job_ctx_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "On Hold", hr_notes=note_val)
                    st.warning(f"{r['candidate_name']} placed on hold.")
                    st.rerun()
            with ac3:
                if st.button(
                    "Reject",
                    key=f"hr_btn_reject_{app_id}_{job_ctx_id}",
                    use_container_width=True,
                ):
                    update_application_decision(app_id, "Not Selected", hr_notes=note_val)
                    st.error(f"{r['candidate_name']} marked Not Selected.")
                    st.rerun()
