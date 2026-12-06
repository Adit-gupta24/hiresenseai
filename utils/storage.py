"""Persistent JSON Storage & Workflow State Manager for HireSense AI."""

from __future__ import annotations

import hashlib
import json
import os
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from utils.seed_data import JOB_PRESETS, SAMPLE_CANDIDATES


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STORE_PATH = DATA_DIR / "store.json"

_FILE_LOCK = threading.Lock()
_PASSWORD_SALT = "HireSenseAI_Enterprise_v3_Salt"

VALID_STATUSES = [
    "Submitted",
    "Under HR Review",
    "Shortlisted for Manager",
    "On Hold",
    "Not Selected",
    "Final Panel Scheduled",
    "Offer Approved",
]

MANAGER_VISIBLE_STATUSES = {
    "Shortlisted for Manager",
    "Final Panel Scheduled",
    "Offer Approved",
}


def hash_password(password: str) -> str:
    """Returns salted SHA-256 digest for local credential validation."""
    salted = f"{_PASSWORD_SALT}:{password}".encode("utf-8")
    return hashlib.sha256(salted).hexdigest()


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _build_seed_data() -> Dict[str, Any]:
    """Creates realistic enterprise jobs, users, and pre-screened sample candidates on first boot."""
    demo_users: Dict[str, Dict[str, Any]] = {
        "candidate@hiresense.ai": {
            "user_id": "usr_cand_01",
            "full_name": "Alex Rivera",
            "email": "candidate@hiresense.ai",
            "password_hash": hash_password("Demo@123"),
            "role": "candidate",
            "title": "Full Stack Software Engineer",
            "created_at": _now_str(),
        },
        "hr@hiresense.ai": {
            "user_id": "usr_hr_01",
            "full_name": "Sarah Jenkins",
            "email": "hr@hiresense.ai",
            "password_hash": hash_password("Demo@123"),
            "role": "hr",
            "title": "Lead Technical Recruiter",
            "created_at": _now_str(),
        },
        "manager@hiresense.ai": {
            "user_id": "usr_mgr_01",
            "full_name": "David Chen",
            "email": "manager@hiresense.ai",
            "password_hash": hash_password("Demo@123"),
            "role": "manager",
            "title": "VP of Engineering",
            "created_at": _now_str(),
        },
    }

    ai_p = JOB_PRESETS["Senior AI / Machine Learning Engineer"]
    fs_p = JOB_PRESETS["Full Stack Python Developer"]
    devops_p = JOB_PRESETS["Cloud & DevOps Engineer"]

    seed_jobs: List[Dict[str, Any]] = [
        {
            "job_id": "job_ai_ml_001",
            "job_title": ai_p["job_title"],
            "department": ai_p["department"],
            "location": ai_p["location"],
            "employment_type": "Full-Time",
            "company_needs": ai_p["company_needs"],
            "description_text": ai_p["description_text"],
            "required_skills": [s.strip() for s in ai_p["required_skills"].split(",") if s.strip()],
            "preferred_skills": [s.strip() for s in ai_p["preferred_skills"].split(",") if s.strip()],
            "target_experience_years": ai_p["target_experience_years"],
            "target_education": ai_p["target_education"],
            "threshold": ai_p["threshold"],
            "is_active": True,
            "created_at": _now_str(),
        },
        {
            "job_id": "job_fullstack_002",
            "job_title": fs_p["job_title"],
            "department": fs_p["department"],
            "location": fs_p["location"],
            "employment_type": "Full-Time",
            "company_needs": fs_p["company_needs"],
            "description_text": fs_p["description_text"],
            "required_skills": [s.strip() for s in fs_p["required_skills"].split(",") if s.strip()],
            "preferred_skills": [s.strip() for s in fs_p["preferred_skills"].split(",") if s.strip()],
            "target_experience_years": fs_p["target_experience_years"],
            "target_education": fs_p["target_education"],
            "threshold": fs_p["threshold"],
            "is_active": True,
            "created_at": _now_str(),
        },
        {
            "job_id": "job_devops_003",
            "job_title": devops_p["job_title"],
            "department": devops_p["department"],
            "location": devops_p["location"],
            "employment_type": "Full-Time",
            "company_needs": devops_p["company_needs"],
            "description_text": devops_p["description_text"],
            "required_skills": [s.strip() for s in devops_p["required_skills"].split(",") if s.strip()],
            "preferred_skills": [s.strip() for s in devops_p["preferred_skills"].split(",") if s.strip()],
            "target_experience_years": devops_p["target_experience_years"],
            "target_education": devops_p["target_education"],
            "threshold": devops_p["threshold"],
            "is_active": True,
            "created_at": _now_str(),
        },
    ]

    aris, priya, elena, alex = SAMPLE_CANDIDATES
    seed_apps: List[Dict[str, Any]] = [
        {
            "app_id": "app_sample_001",
            "job_id": "job_ai_ml_001",
            "candidate_name": aris["candidate_name"],
            "candidate_email": aris["email"],
            "filename": aris["filename"],
            "file_type": "PDF",
            "extraction_method": "PyMuPDF Layout-Aware",
            "resume_text": aris["text"],
            "email": aris["email"],
            "phone": aris["phone"],
            "linkedin": aris["linkedin"],
            "github": aris["github"],
            "page_count": aris["page_count"],
            "source": "HR Screening Pool",
            "status": "Shortlisted for Manager",
            "hr_notes": "Ph.D. research depth paired with production PyTorch and Kubernetes microservice deployment.",
            "manager_notes": "",
            "submitted_at": _now_str(),
            "updated_at": _now_str(),
        },
        {
            "app_id": "app_sample_002",
            "job_id": "job_ai_ml_001",
            "candidate_name": priya["candidate_name"],
            "candidate_email": priya["email"],
            "filename": priya["filename"],
            "file_type": "PDF",
            "extraction_method": "PyMuPDF Layout-Aware",
            "resume_text": priya["text"],
            "email": priya["email"],
            "phone": priya["phone"],
            "linkedin": priya["linkedin"],
            "github": priya["github"],
            "page_count": priya["page_count"],
            "source": "HR Screening Pool",
            "status": "Shortlisted for Manager",
            "hr_notes": "Strong Python, FastAPI, Docker, and SQL delivery; validate deep learning framework depth in panel.",
            "manager_notes": "",
            "submitted_at": _now_str(),
            "updated_at": _now_str(),
        },
        {
            "app_id": "app_sample_003",
            "job_id": "job_devops_003",
            "candidate_name": elena["candidate_name"],
            "candidate_email": elena["email"],
            "filename": elena["filename"],
            "file_type": "PDF",
            "extraction_method": "PyMuPDF Layout-Aware",
            "resume_text": elena["text"],
            "email": elena["email"],
            "phone": elena["phone"],
            "linkedin": elena["linkedin"],
            "github": elena["github"],
            "page_count": elena["page_count"],
            "source": "HR Screening Pool",
            "status": "Offer Approved",
            "hr_notes": "7+ years AWS, Kubernetes, and Terraform alignment.",
            "manager_notes": "Approved for Staff Cloud Engineer offer following architecture review panel.",
            "submitted_at": _now_str(),
            "updated_at": _now_str(),
        },
        {
            "app_id": "app_sample_004",
            "job_id": "job_fullstack_002",
            "candidate_name": alex["candidate_name"],
            "candidate_email": alex["email"],
            "filename": alex["filename"],
            "file_type": "PDF",
            "extraction_method": "PyMuPDF Layout-Aware",
            "resume_text": alex["text"],
            "email": alex["email"],
            "phone": alex["phone"],
            "linkedin": alex["linkedin"],
            "github": alex["github"],
            "page_count": alex["page_count"],
            "source": "Candidate Portal",
            "status": "Under HR Review",
            "hr_notes": "Strong Python/FastAPI/React/PostgreSQL alignment; scheduled for recruiter screen.",
            "manager_notes": "",
            "submitted_at": _now_str(),
            "updated_at": _now_str(),
        },
    ]

    return {
        "schema_version": 3,
        "users": demo_users,
        "jobs": seed_jobs,
        "applications": seed_apps,
    }


def _save_store_unlocked(store: Dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = STORE_PATH.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(store, fh, indent=2, ensure_ascii=False)
    os.replace(tmp_path, STORE_PATH)


def load_store() -> Dict[str, Any]:
    """Loads persistent store from disk, creating schema v3 seed data if missing or outdated."""
    with _FILE_LOCK:
        if not STORE_PATH.exists():
            seed = _build_seed_data()
            _save_store_unlocked(seed)
            return seed
        try:
            with open(STORE_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if (
                not isinstance(data, dict)
                or data.get("schema_version") != 3
                or "jobs" not in data
                or "applications" not in data
                or "users" not in data
            ):
                seed = _build_seed_data()
                _save_store_unlocked(seed)
                return seed
            return data
        except Exception:
            seed = _build_seed_data()
            _save_store_unlocked(seed)
            return seed


def save_store(store: Dict[str, Any]) -> None:
    with _FILE_LOCK:
        _save_store_unlocked(store)


def reset_store_to_demo() -> Dict[str, Any]:
    seed = _build_seed_data()
    save_store(seed)
    return seed


def authenticate_user(
    email: str,
    password: str,
    expected_role: Optional[str] = None,
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Validates account credentials and role portal access."""
    clean_email = (email or "").strip().lower()
    if not clean_email or not password:
        return False, "Please provide both email and password.", None

    store = load_store()
    user = store.get("users", {}).get(clean_email)
    if not user:
        return False, "Account not found. Use evaluator demo credentials or register an account.", None

    if user.get("password_hash") != hash_password(password):
        return False, "Invalid password. Please verify and try again.", None

    if expected_role and user.get("role") != expected_role:
        return (
            False,
            f"This account is assigned to the '{user.get('role', '').upper()}' portal. "
            f"Select the corresponding role screen to sign in.",
            None,
        )

    return True, "Authentication successful.", user


def register_user(
    full_name: str,
    email: str,
    password: str,
    role: str,
    title: str = "",
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Registers a new persistent account with field validation."""
    clean_name = (full_name or "").strip()
    clean_email = (email or "").strip().lower()

    if len(clean_name) < 2:
        return False, "Full name must be at least 2 characters.", None
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        return False, "Enter a valid email address.", None
    if len(password or "") < 6:
        return False, "Password must be at least 6 characters.", None
    if role not in ("candidate", "hr", "manager"):
        return False, "Invalid portal role specified.", None

    store = load_store()
    if clean_email in store.get("users", {}):
        return False, "An account with this email already exists. Sign in instead.", None

    default_titles = {
        "candidate": "Applicant",
        "hr": "Technical Recruiter",
        "manager": "Hiring Manager",
    }

    new_user = {
        "user_id": f"usr_{uuid.uuid4().hex[:8]}",
        "full_name": clean_name,
        "email": clean_email,
        "password_hash": hash_password(password),
        "role": role,
        "title": title.strip() or default_titles[role],
        "created_at": _now_str(),
    }
    store.setdefault("users", {})[clean_email] = new_user
    save_store(store)
    return True, "Account registered successfully.", new_user


def get_all_jobs(active_only: bool = False) -> List[Dict[str, Any]]:
    store = load_store()
    jobs = store.get("jobs", [])
    return [j for j in jobs if j.get("is_active", True)] if active_only else jobs


def get_job_by_id(job_id: str) -> Optional[Dict[str, Any]]:
    for job in get_all_jobs():
        if job.get("job_id") == job_id:
            return job
    return None


def upsert_job(job_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Creates or updates a custom company job requisition across all portals."""
    store = load_store()
    jobs = store.setdefault("jobs", [])
    job_id = job_payload.get("job_id") or f"job_{uuid.uuid4().hex[:8]}"
    now = _now_str()

    req = job_payload.get("required_skills", [])
    pref = job_payload.get("preferred_skills", [])
    clean_req = (
        [str(s).strip() for s in req if str(s).strip()]
        if isinstance(req, list)
        else [s.strip() for s in str(req).split(",") if s.strip()]
    )
    clean_pref = (
        [str(s).strip() for s in pref if str(s).strip()]
        if isinstance(pref, list)
        else [s.strip() for s in str(pref).split(",") if s.strip()]
    )

    record = {
        "job_id": job_id,
        "job_title": str(job_payload.get("job_title", "Untitled Role")).strip(),
        "department": str(job_payload.get("department", "Engineering")).strip(),
        "location": str(job_payload.get("location", "Hybrid / Remote")).strip(),
        "employment_type": str(job_payload.get("employment_type", "Full-Time")).strip(),
        "company_needs": str(job_payload.get("company_needs", "")).strip(),
        "description_text": str(job_payload.get("description_text", "")).strip(),
        "required_skills": clean_req,
        "preferred_skills": clean_pref,
        "target_experience_years": float(job_payload.get("target_experience_years", 3.0)),
        "target_education": str(job_payload.get("target_education", "Bachelor")),
        "threshold": float(job_payload.get("threshold", 60.0)),
        "is_active": bool(job_payload.get("is_active", True)),
        "created_at": job_payload.get("created_at") or now,
        "updated_at": now,
    }

    replaced = False
    for idx, existing in enumerate(jobs):
        if existing.get("job_id") == job_id:
            record["created_at"] = existing.get("created_at", now)
            jobs[idx] = record
            replaced = True
            break

    if not replaced:
        jobs.insert(0, record)

    save_store(store)
    return record


def delete_job(job_id: str) -> bool:
    store = load_store()
    jobs = store.get("jobs", [])
    new_jobs = [j for j in jobs if j.get("job_id") != job_id]
    if len(new_jobs) == len(jobs):
        return False
    store["jobs"] = new_jobs
    save_store(store)
    return True


def get_all_applications(job_id: Optional[str] = None) -> List[Dict[str, Any]]:
    store = load_store()
    apps = store.get("applications", [])
    return [a for a in apps if a.get("job_id") == job_id] if job_id else apps


def add_application(
    job_id: str,
    resume_data: Dict[str, Any],
    candidate_name: Optional[str] = None,
    candidate_email: Optional[str] = None,
    source: str = "Candidate Portal",
    status: str = "Submitted",
) -> Dict[str, Any]:
    """Persists a candidate resume submission or bulk HR upload."""
    store = load_store()
    apps = store.setdefault("applications", [])
    now = _now_str()

    final_name = (candidate_name or resume_data.get("candidate_name") or "Applicant").strip()
    final_email = (candidate_email or resume_data.get("email") or "").strip().lower()
    filename = resume_data.get("filename", "resume.pdf")

    for existing in apps:
        if existing.get("job_id") == job_id and existing.get("filename") == filename and (
            not final_email or existing.get("candidate_email", "").lower() == final_email
        ):
            existing.update({
                "candidate_name": final_name,
                "candidate_email": final_email or existing.get("candidate_email", ""),
                "resume_text": resume_data.get("text", ""),
                "extraction_method": resume_data.get("extraction_method", "Parsed"),
                "file_type": resume_data.get("file_type", "PDF"),
                "email": resume_data.get("email") or existing.get("email"),
                "phone": resume_data.get("phone") or existing.get("phone"),
                "linkedin": resume_data.get("linkedin") or existing.get("linkedin"),
                "github": resume_data.get("github") or existing.get("github"),
                "page_count": resume_data.get("page_count", 1),
                "updated_at": now,
            })
            save_store(store)
            return existing

    new_app = {
        "app_id": f"app_{uuid.uuid4().hex[:8]}",
        "job_id": job_id,
        "candidate_name": final_name,
        "candidate_email": final_email,
        "filename": filename,
        "file_type": resume_data.get("file_type", "PDF"),
        "extraction_method": resume_data.get("extraction_method", "Parsed"),
        "resume_text": resume_data.get("text", ""),
        "email": resume_data.get("email"),
        "phone": resume_data.get("phone"),
        "linkedin": resume_data.get("linkedin"),
        "github": resume_data.get("github"),
        "page_count": resume_data.get("page_count", 1),
        "source": source,
        "status": status,
        "hr_notes": "",
        "manager_notes": "",
        "submitted_at": now,
        "updated_at": now,
    }
    apps.insert(0, new_app)
    save_store(store)
    return new_app


def update_application_decision(
    app_id: str,
    new_status: str,
    hr_notes: Optional[str] = None,
    manager_notes: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Updates workflow decision status and remarks across portals."""
    store = load_store()
    for app in store.get("applications", []):
        if app.get("app_id") == app_id:
            app["status"] = new_status
            if hr_notes is not None:
                app["hr_notes"] = hr_notes.strip()
            if manager_notes is not None:
                app["manager_notes"] = manager_notes.strip()
            app["updated_at"] = _now_str()
            save_store(store)
            return app
    return None
