"""Integration, Storage, Profile Editing & Scanner Tests for HireSense AI."""

import io
import unittest
import docx
import pymupdf as fitz

from utils.matcher import (
    compute_resume_readiness,
    score_candidate_for_job,
    smart_match_target_skills,
)
from utils.pdf_scanner import extract_resume_document, normalize_extracted_text
from utils.storage import (
    add_application,
    authenticate_user,
    clear_workspace_records,
    get_all_applications,
    get_all_jobs,
    register_user,
    reset_store_to_empty,
    update_application_decision,
    update_user_profile,
    upsert_job,
)


class TestUniversalPDFScanner(unittest.TestCase):
    def test_unicode_and_ligature_normalization(self):
        raw = "Pro\ufb01cient in \ufb02ask, \U0001D40F\U0001D432\U0001D42D\U0001D421\U0001D428\U0001D427 \u2022 SQL\u2014Postgres"
        norm = normalize_extracted_text(raw)
        self.assertIn("Proficient", norm)
        self.assertIn("flask", norm)
        self.assertIn("Python", norm)
        self.assertIn("SQL-Postgres", norm)

    def test_fitz_multicolumn_pdf_extraction(self):
        doc = fitz.open()
        page = doc.new_page(width=612, height=792)
        page.insert_text((50, 50), "Jordan Vance - Senior ML Engineer\njordan@example.com", fontsize=12)
        page.insert_text((50, 120), "SKILLS\nPython, PyTorch\nML, Docker, Postgres", fontsize=10)
        page.insert_text((320, 120), "EXPERIENCE\nSynthetix AI (2020 - Present)\n6 years building NLP microservices.", fontsize=10)
        pdf_bytes = doc.tobytes()
        doc.close()

        res = extract_resume_document(pdf_bytes, filename="Jordan_Vance.pdf")
        self.assertTrue(res["is_valid"])
        self.assertIn("PyMuPDF", res["extraction_method"])
        self.assertIn("PyTorch", res["text"])
        self.assertIn("Synthetix AI", res["text"])
        self.assertEqual(res["email"], "jordan@example.com")

    def test_docx_paragraphs_and_tables(self):
        d = docx.Document()
        d.add_paragraph("Elena Martinez")
        d.add_paragraph("elena.m@example.com | +1 555 222 3344")
        tbl = d.add_table(rows=1, cols=2)
        tbl.rows[0].cells[0].text = "Technical Stack: JS, React, TypeScript"
        tbl.rows[0].cells[1].text = "Cloud: AWS, Docker, Kubernetes"
        buf = io.BytesIO()
        d.save(buf)

        res = extract_resume_document(buf.getvalue(), filename="Elena_Martinez.docx")
        self.assertTrue(res["is_valid"])
        self.assertEqual(res["file_type"], "DOCX")
        self.assertIn("React", res["text"])
        self.assertIn("Kubernetes", res["text"])

    def test_txt_resume_extraction(self):
        txt = b"Sam Lee\nsam@example.com\nSenior Backend Engineer with 5 years in Python, FastAPI, PostgreSQL."
        res = extract_resume_document(txt, filename="Sam_Lee.txt")
        self.assertTrue(res["is_valid"])
        self.assertEqual(res["file_type"], "TXT")
        self.assertIn("FastAPI", res["text"])

    def test_empty_pdf_fails_gracefully_without_crash(self):
        doc = fitz.open()
        doc.new_page()
        empty_bytes = doc.tobytes()
        doc.close()

        res = extract_resume_document(empty_bytes, filename="Blank_Scan.pdf")
        self.assertFalse(res["is_valid"])
        self.assertTrue(res["is_scanned_or_empty"])
        self.assertIsNotNone(res["error"])


class TestSmartMatcherAndReadiness(unittest.TestCase):
    def test_bidirectional_abbreviations(self):
        resume_txt = "Built production ML and DL pipelines with JS, TS dashboards and Postgres K8s clusters."
        targets = ["Machine Learning", "Deep Learning", "JavaScript", "TypeScript", "PostgreSQL", "Kubernetes", "Rust"]
        matched, missing = smart_match_target_skills(resume_txt, targets)
        for expected in ["Machine Learning", "Deep Learning", "JavaScript", "TypeScript", "PostgreSQL", "Kubernetes"]:
            self.assertIn(expected, matched)
        self.assertEqual(missing, ["Rust"])

    def test_custom_shorthand_requirements(self):
        resume_txt = "Expert in Machine Learning, JavaScript, and PostgreSQL databases."
        targets = ["ML", "JS", "Postgres"]
        matched, missing = smart_match_target_skills(resume_txt, targets)
        self.assertEqual(set(matched), {"ML", "JS", "Postgres"})
        self.assertEqual(missing, [])

    def test_score_candidate_for_job_and_readiness(self):
        job = {
            "job_id": "job_test",
            "job_title": "AI Engineer",
            "description_text": "Seeking AI Engineer with Python, ML, Docker, and Postgres experience.",
            "required_skills": ["Python", "ML", "Docker", "Postgres"],
            "preferred_skills": ["FastAPI"],
            "target_experience_years": 3.0,
            "target_education": "Bachelor",
            "threshold": 60.0,
        }
        resume_data = {
            "candidate_name": "Jordan Vance",
            "filename": "jordan.pdf",
            "email": "jordan@example.com",
            "phone": "555-123-4567",
            "linkedin": "linkedin.com/in/jordan",
            "github": "github.com/jordan",
            "text": (
                "Jordan Vance\nSenior AI Engineer\nExperience: 5+ years\n"
                "Education: B.S. in Computer Science\n"
                "Skills: Python, Machine Learning, Docker, PostgreSQL, FastAPI, Git, SQL.\n"
                "Designed and deployed scalable ML inference services and APIs in production."
            ),
        }
        scored = score_candidate_for_job(resume_data, job)
        self.assertGreaterEqual(scored["skill_match_score"], 95.0)
        self.assertGreaterEqual(scored["overall_score"], 75.0)
        self.assertTrue(len(scored["interview_questions"]) >= 2)

        readiness = compute_resume_readiness(resume_data, job)
        self.assertGreaterEqual(readiness["completeness_score"], 70.0)
        self.assertIsNotNone(readiness["role_preview"])


class TestEmptyStartAndEndToEndFlow(unittest.TestCase):
    def setUp(self):
        reset_store_to_empty()

    def tearDown(self):
        reset_store_to_empty()

    def test_starts_at_zero_data(self):
        self.assertEqual(get_all_jobs(), [])
        self.assertEqual(get_all_applications(), [])
        ok, _, _ = authenticate_user("candidate@hiresense.ai", "Demo@123")
        self.assertFalse(ok)

    def test_register_all_roles_profile_edit_and_workflow(self):
        # Register custom accounts for all 3 roles
        ok_c, _, _ = register_user("Maya Lin", "maya@acme.com", "Pass1234", "candidate", "AI Applicant", "Acme AI")
        ok_h, _, _ = register_user("Owen Brooks", "owen@acme.com", "Pass1234", "hr", "Lead Recruiter", "Acme AI")
        ok_m, _, m_user = register_user("Priya Nair", "priya@acme.com", "Pass1234", "manager", "VP Engineering", "Acme AI")
        self.assertTrue(ok_c and ok_h and ok_m)
        self.assertEqual(m_user["company"], "Acme AI")

        # Sign in as newly created Hiring Manager
        ok_login, _, mgr_logged = authenticate_user("priya@acme.com", "Pass1234", expected_role="manager")
        self.assertTrue(ok_login)
        self.assertEqual(mgr_logged["full_name"], "Priya Nair")

        # HR creates custom job
        job = upsert_job({
            "job_title": "Data Platform Architect",
            "required_skills": ["Python", "PostgreSQL"],
            "company_needs": "Build analytics pipelines.",
        })
        self.assertEqual(len(get_all_jobs()), 1)

        # Candidate submits resume
        app = add_application(
            job_id=job["job_id"],
            resume_data={"candidate_name": "Maya Lin", "filename": "maya.pdf", "text": "Python PostgreSQL 5 years"},
            candidate_email="maya@acme.com",
            source="Candidate Portal",
            status="Submitted",
        )
        self.assertEqual(app["source"], "Candidate Portal")

        # Update Candidate profile email and verify application link follows
        ok_upd, _, upd_user = update_user_profile(
            current_email="maya@acme.com",
            full_name="Maya Lin-Chen",
            title="Senior ML Applicant",
            company="NewCo",
            new_email="maya.chen@newco.com",
            new_password="NewPass99",
        )
        self.assertTrue(ok_upd)
        self.assertEqual(upd_user["company"], "NewCo")
        self.assertEqual(get_all_applications()[0]["candidate_email"], "maya.chen@newco.com")

        # Sign in with updated password
        ok_new_login, _, _ = authenticate_user("maya.chen@newco.com", "NewPass99", expected_role="candidate")
        self.assertTrue(ok_new_login)

        # HR shortlists -> Manager approves
        update_application_decision(app["app_id"], "Shortlisted for Manager", hr_notes="Strong SQL & Python")
        final_app = update_application_decision(app["app_id"], "Offer Approved", manager_notes="Approved")
        self.assertEqual(final_app["status"], "Offer Approved")

        # Clear workspace records back to 0 while keeping users
        clear_workspace_records()
        self.assertEqual(get_all_jobs(), [])
        self.assertEqual(get_all_applications(), [])
        ok_still, _, _ = authenticate_user("priya@acme.com", "Pass1234", expected_role="manager")
        self.assertTrue(ok_still)


if __name__ == "__main__":
    unittest.main()
