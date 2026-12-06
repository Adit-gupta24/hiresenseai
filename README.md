# HireSense AI — Enterprise Talent Intelligence & Resume Screening Platform

Enterprise-ready Streamlit application featuring three dedicated role-based authentication portals (**Candidate / Employee**, **HR Recruiter**, **Hiring Manager**), a universal multi-layer PDF/DOCX/TXT/OCR extraction pipeline, custom company job requirement builder, and synonym-aware hybrid candidate scoring.

---

## Architecture

```
.
├── app.py                     # Main Streamlit router & CSS injection
├── auth.py                    # 3-portal authentication gateway & dedicated login screens
├── portals/
│   ├── candidate.py           # Candidate / Employee portal (browse, readiness check, apply, track)
│   ├── hr.py                  # HR Recruiter portal (custom job builder, screening leaderboard, CSV export)
│   └── manager.py             # Hiring Manager portal (shortlist charts, gap interview guide, approvals)
├── utils/
│   ├── pdf_scanner.py         # Multi-layer PyMuPDF + pdfplumber + pypdf + Tesseract OCR + DOCX/TXT scanner
│   ├── matcher.py             # NLP preprocessing, synonym skill matcher, calibrated hybrid scorer
│   ├── storage.py             # Persistent local JSON database (data/store.json) & auth workflow
│   ├── seed_data.py           # Enterprise requisition templates & pre-screened sample candidates
│   └── ui_helpers.py          # Shared KPI grids, status tags, skill pills, inline SVGs & caching
├── assets/
│   └── style.css              # Executive dark-slate design system (#090D16 / #111827 / #3B82F6)
├── data/
│   └── store.json             # Auto-initialized local persistent store on first run
├── tests/
│   ├── test_enterprise.py     # Scanner, workflow & auth integration tests
│   └── test_matcher_core.py   # NLP normalization, skill matching & scoring tests
├── packages.txt               # System-level tesseract-ocr dependency for Streamlit Community Cloud
├── requirements.txt           # Python dependencies
└── .streamlit/config.toml     # Executive dark theme & minimal toolbar configuration
```

---

## Role-Based Portals & Evaluator Demo Credentials

1. **Candidate / Employee Portal (`candidate@hiresense.ai` / `Demo@123`)**
   - Browse live company requisitions synced from HR.
   - Upload `.pdf`, `.docx`, or `.txt` resumes for instant ATS readiness scoring and skill-gap tips.
   - Submit applications and monitor real-time status updates (`Submitted`, `Under HR Review`, `Shortlisted for Manager`, `Final Panel Scheduled`, `Offer Approved`, `Not Selected`).

2. **HR Recruiter Portal (`hr@hiresense.ai` / `Demo@123`)**
   - Build or customize job requisitions with custom required skills, preferred skills, company needs, experience targets, and thresholds.
   - Screen bulk or single uploaded resumes alongside Candidate Portal applications.
   - Filter and sort the ranked candidate leaderboard, inspect extracted text, apply status decisions (`Shortlist for Manager`, `Place on Hold`, `Reject`), and export CSV screening reports.

3. **Hiring Manager Portal (`manager@hiresense.ai` / `Demo@123`)**
   - Review HR-shortlisted finalists with executive pipeline KPIs.
   - Compare candidates side-by-side using interactive Plotly domain radar and scoring-pillar charts.
   - Review auto-generated interview focus questions targeting skill gaps and record final hiring decisions (`Approve for Hire`, `Schedule Final Panel`, `Return to HR`) with feedback synced back to HR and Candidates.

---

## Local Setup & Verification

```powershell
pip install -r requirements.txt
python -m pytest -v
python -m streamlit run app.py
```

---

## Streamlit Community Cloud Deployment

1. Push the repository to GitHub.
2. Create a new app on [share.streamlit.io](https://share.streamlit.io).
3. Select `app.py` as the main file path.
4. `requirements.txt` installs Python packages and `packages.txt` configures `tesseract-ocr` for scanned PDF fallback.
