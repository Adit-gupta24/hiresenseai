"""Core NLP Preprocessing, Scoring & PDF Heuristic Tests for HireSense AI."""

import unittest
import pymupdf as fitz

from utils.matcher import (
    clean_text_for_nlp,
    compute_calibrated_semantic_similarity,
    extract_experience_and_education,
    extract_skills_from_text,
    parse_skill_string,
    score_candidate_for_job,
)
from utils.pdf_scanner import (
    extract_candidate_name_heuristic,
    extract_resume_document,
    sanitize_filename_to_name,
)
from utils.seed_data import JOB_PRESETS


class TestMatcherCore(unittest.TestCase):
    def test_clean_text_removes_pii_and_stopwords(self):
        text = "Candidate Alice profile at https://github.com/dev email dev@example.com with 5 years experience."
        cleaned = clean_text_for_nlp(text, remove_stopwords=True)
        self.assertNotIn("https", cleaned)
        self.assertNotIn("example", cleaned)
        self.assertNotIn("candidate", cleaned)
        self.assertIn("alice", cleaned)

    def test_clean_text_preserves_tech_tokens(self):
        text = "Skilled in C++, C#, .NET, Node.js, and CI/CD."
        cleaned = clean_text_for_nlp(text)
        self.assertIn("cplusplus", cleaned)
        self.assertIn("csharp", cleaned)
        self.assertIn("dotnet", cleaned)
        self.assertIn("nodejs", cleaned)
        self.assertIn("cicd", cleaned)

    def test_parse_skill_string_and_extraction(self):
        parsed = parse_skill_string("Python, Machine Learning; Docker\nKubernetes, python")
        self.assertEqual(parsed, ["Python", "Machine Learning", "Docker", "Kubernetes"])

        extracted = extract_skills_from_text("Specializes in Python, Scikit-Learn, PostgreSQL, and AWS.")
        self.assertIn("Python", extracted["all_skills"])
        self.assertIn("Scikit-Learn", extracted["all_skills"])
        self.assertIn("PostgreSQL", extracted["all_skills"])
        self.assertIn("AWS", extracted["all_skills"])

    def test_semantic_similarity_bounds(self):
        same = "Senior Python engineer building scalable machine learning microservices with Docker and SQL."
        self.assertGreaterEqual(compute_calibrated_semantic_similarity(same, same)["semantic_score"], 95.0)

        a = "Pastry chef baking French croissants and sourdough bread."
        b = "Kubernetes infrastructure engineer administering Linux kernels and BGP routing."
        self.assertLess(compute_calibrated_semantic_similarity(a, b)["semantic_score"], 15.0)

    def test_experience_and_education_fit(self):
        text = "Dr. Alice Smith\nPh.D. in Computer Science\nOver 6 years of experience in AI systems."
        res = extract_experience_and_education(text, target_years=5.0, target_edu="Bachelor")
        self.assertGreaterEqual(res["years_detected"], 5.0)
        self.assertEqual(res["edu_label"], "Ph.D. / Doctorate")
        self.assertEqual(res["experience_fit_score"], 100.0)

    def test_score_candidate_strong_vs_low_match(self):
        job = {
            "job_title": "Backend Engineer",
            "description_text": "Python, FastAPI, PostgreSQL, Docker backend microservices.",
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
            "preferred_skills": ["Redis"],
            "target_experience_years": 3.0,
            "threshold": 60.0,
        }
        strong = score_candidate_for_job(
            {"candidate_name": "Strong Dev", "text": "4 years Python FastAPI PostgreSQL Docker Redis backend microservices."},
            job,
        )
        weak = score_candidate_for_job(
            {"candidate_name": "Other Dev", "text": "1 year graphic design, Photoshop, and typography."},
            job,
        )
        self.assertGreater(strong["overall_score"], 80.0)
        self.assertLess(weak["overall_score"], 35.0)

    def test_job_presets_and_pdf_heuristics(self):
        self.assertIn("Senior AI / Machine Learning Engineer", JOB_PRESETS)
        self.assertEqual(sanitize_filename_to_name("John_Doe_Resume_2025.pdf"), "John Doe")
        self.assertEqual(extract_candidate_name_heuristic("Jane Doe\nEngineer\njane@example.com", "Fallback"), "Jane Doe")

        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "John Doe\nBackend Engineer\njohn.doe@example.com\nPython Docker FastAPI")
        pdf_bytes = doc.tobytes()
        doc.close()

        res = extract_resume_document(pdf_bytes, filename="John_Doe_Resume.pdf")
        self.assertTrue(res["is_valid"])
        self.assertEqual(res["candidate_name"], "John Doe")
        self.assertIn("Python", res["text"])


if __name__ == "__main__":
    unittest.main()
