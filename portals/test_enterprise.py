"""Integration & Scanner Tests for HireSense AI Enterprise Platform."""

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
    get_all_applications,
    get_all_jobs,
    register_user,
    reset_store_to_demo,
    update_application_decision,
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
        self.assertIn("Programming", scored["category_scores"])

        readiness = compute_resume_readiness(resume_data, job)
        self.assertGreaterEqual(readiness["completeness_score"], 70.0)
        self.assertIsNotNone(readiness["role_preview"])


class TestStorageAndAuthWorkflow(unittest.TestCase):
    def setUp(self):
        reset_store_to_demo()

    def tearDown(self):
        reset_store_to_demo()

    def test_seed_data_and_demo_auth(self):
        jobs = get_all_jobs()
        apps = get_all_applications()
        self.assertEqual(len(jobs), 3)
        self.assertEqual(len(apps), 4)

        for email, role in [
            ("candidate@hiresense.ai", "candidate"),
            ("hr@hiresense.ai", "hr"),
            ("manager@hiresense.ai", "manager"),
        ]:
            ok, _, user = authenticate_user(email, "Demo@123", expected_role=role)
            self.assertTrue(ok)
            self.assertEqual(user["role"], role)

        ok_bad, _, _ = authenticate_user("candidate@hiresense.ai", "Demo@123", expected_role="hr")
        self.assertFalse(ok_bad)

    def test_register_job_upsert_and_pipeline_status_flow(self):
        ok, _, new_user = register_user("Test Applicant", "test.app@example.com", "Secret123", "candidate")
        self.assertTrue(ok)
        self.assertEqual(new_user["role"], "candidate")

        custom_job = upsert_job({
            "job_title": "Data Platform Architect",
            "required_skills": ["Python", "Spark", "PostgreSQL"],
            "company_needs": "Unify batch and streaming data warehouse.",
        })
        self.assertEqual(custom_job["job_title"], "Data Platform Architect")

        app = add_application(
            job_id=custom_job["job_id"],
            resume_data={"candidate_name": "Test Applicant", "filename": "test.pdf", "text": "Python Spark PostgreSQL"},
            candidate_email="test.app@example.com",
        )
        self.assertEqual(app["status"], "Submitted")

        updated_hr = update_application_decision(app["app_id"], "Shortlisted for Manager", hr_notes="Strong stack fit")
        self.assertEqual(updated_hr["status"], "Shortlisted for Manager")

        updated_mgr = update_application_decision(app["app_id"], "Offer Approved", manager_notes="Extend offer")
        self.assertEqual(updated_mgr["status"], "Offer Approved")
        self.assertEqual(updated_mgr["manager_notes"], "Extend offer")


if __name__ == "__main__":
    unittest.main()
