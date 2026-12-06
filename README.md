# HireSense AI — Automated Resume Screening & Talent Workflow Platform

Enterprise Streamlit application featuring three dedicated role-based portals (**Candidate / Employee**, **HR Recruiter**, **Hiring Manager**), a universal multi-layer PDF/DOCX/TXT/OCR scanner, custom job requirement builder, profile/company account management, and synonym-aware hybrid candidate scoring.

---

## Architecture

```
.
├── app.py                     # Main Streamlit router & CSS injection
├── auth.py                    # Role gateway, Sign In / Register screens & Profile editor
├── portals/
│   ├── candidate.py           # Candidate / Employee portal (browse, ATS readiness, apply, status)
│   ├── hr.py                  # HR Recruiter portal (job builder, source tracking, screening, CSV export)
│   └── manager.py             # Hiring Manager portal (shortlist summary, interview questions, decisions)
├── utils/
│   ├── pdf_scanner.py         # PyMuPDF + pdfplumber + pypdf + Tesseract OCR + DOCX/TXT scanner
│   ├── matcher.py             # NLP preprocessing, synonym skill matcher, calibrated hybrid scorer
│   ├── storage.py             # Persistent local JSON database (data/store.json), zero-data start
│   ├── seed_data.py           # Optional HR requisition templates
│   └── ui_helpers.py          # Shared KPI grids, status tags, source tags, inline SVGs & caching
├── assets/
│   └── style.css              # Executive dark-slate design system (#090D16 / #111827 / #3B82F6)
├── data/
│   └── store.json             # Auto-initialized empty local store (starts at 0 jobs & 0 resumes)
├── tests/
│   ├── test_enterprise.py     # Scanner, auth, profile edit & workflow tests
│   └── test_matcher_core.py   # NLP normalization, skill matching & scoring tests
├── packages.txt               # System-level tesseract-ocr dependency for Streamlit Community Cloud
├── requirements.txt           # Python dependencies
└── .streamlit/config.toml     # Executive dark theme & client/server settings
```

---

## Role Workflows

1. **Candidate / Employee Portal**
   - Register or sign in with custom name, email, role/title, company, and password.
   - Browse published requisitions, upload `.pdf`, `.docx`, or `.txt` resumes for ATS readiness analysis, and submit applications directly to HR.
   - Track application status (`Submitted`, `Under HR Review`, `Shortlisted for Manager`, `Final Panel Scheduled`, `Offer Approved`, `Not Selected`).

2. **HR Recruiter Portal**
   - Build or customize job requisitions with custom required/preferred skills, experience targets, and thresholds.
   - View resumes received from the Candidate Portal alongside direct HR uploads with source counters and filtering.
   - Screen, rank, shortlist/hold/reject candidates, and export CSV reports.

3. **Hiring Manager Portal**
   - Review HR-shortlisted candidates in a clean summary table and candidate list showing Match Score, Matched Skills, Missing Skills, and suggested interview questions.
   - Record final decisions (`Approve`, `Schedule Interview`, `Reject`) synced across HR and Candidate views.

---

## Local Setup & Testing

```powershell
pip install -r requirements.txt
python -m pytest --cache-clear -v tests/
python -m streamlit run app.py
```
