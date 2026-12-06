"""Persistent JSON Storage & Workflow State Manager for HireSense AI.

Starts completely empty (0 users, 0 jobs, 0 applications) on initial startup or reset.
All state transitions across Candidate, HR Recruiter, and Hiring Manager portals
persist cleanly to data/store.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STORE_PATH = DATA_DIR / "store.json"

_FILE_LOCK = threading.Lock()
_PASSWORD_SALT = "HireSenseAI_Enterprise_v4_Salt"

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
    """Returns salted SHA-256 digest for credential validation."""
    salted = f"{_PASSWORD_SALT}:{password}".encode("utf-8")
    return hashlib.sha256(salted).hexdigest()


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _build_empty_store() -> Dict[str, Any]:
    """Initializes a clean zero-data workspace with zero pre-loaded samples."""
    return {
        "schema_version": 4,
        "users": {},
        "jobs": [],
        "applications": [],
    }


def _save_store_unlocked(store: Dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = STORE_PATH.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(store, fh, indent=2, ensure_ascii=False)
    os.replace(tmp_path, STORE_PATH)


def load_store() -> Dict[str, Any]:
    """Loads persistent store from disk, creating an empty schema v4 store if missing."""
    with _FILE_LOCK:
        if not STORE_PATH.exists():
            empty = _build_empty_store()
            _save_store_unlocked(empty)
            return empty
        try:
            with open(STORE_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if (
                not isinstance(data, dict)
                or data.get("schema_version") != 4
                or "jobs" not in data
                or "applications" not in data
                or "users" not in data
            ):
                empty = _build_empty_store()
                _save_store_unlocked(empty)
                return empty
            return data
        except Exception:
            empty = _build_empty_store()
            _save_store_unlocked(empty)
            return empty


def save_store(store: Dict[str, Any]) -> None:
    with _FILE_LOCK:
        _save_store_unlocked(store)


def reset_store_to_empty() -> Dict[str, Any]:
    """Resets users, jobs, and applications to an empty zero-data state."""
    empty = _build_empty_store()
    save_store(empty)
    return empty


def clear_workspace_records() -> Dict[str, Any]:
    """Clears all jobs and applications back to zero while preserving user accounts."""
    store = load_store()
    store["jobs"] = []
    store["applications"] = []
    save_store(store)
    return store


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
        return False, "No account found for this email. Switch to Register Account to create one.", None

    if user.get("password_hash") != hash_password(password):
        return False, "Invalid password. Please verify and try again.", None

    if expected_role and user.get("role") != expected_role:
        return (
            False,
            f"This email is registered under the '{user.get('role', '').upper()}' role. "
            f"Sign in on the matching portal screen.",
            None,
        )

    return True, "Authentication successful.", user


def register_user(
    full_name: str,
    email: str,
    password: str,
    role: str,
    title: str = "",
    company: str = "",
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Registers a new persistent account for Candidate, HR, or Hiring Manager."""
    clean_name = (full_name or "").strip()
    clean_email = (email or "").strip().lower()
    clean_company = (company or "").strip()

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
        return False, "An account with this email already exists. Please sign in.", None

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
        "company": clean_company or "Independent",
        "created_at": _now_str(),
    }
    store.setdefault("users", {})[clean_email] = new_user
    save_store(store)
    return True, "Account registered successfully.", new_user


def update_user_profile(
    current_email: str,
    full_name: str,
    title: str,
    company: str,
    new_email: str,
    new_password: Optional[str] = None,
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Updates logged-in user's profile, company details, email, and optional password."""
    old_key = (current_email or "").strip().lower()
    clean_name = (full_name or "").strip()
    clean_new_email = (new_email or "").strip().lower()
    clean_title = (title or "").strip()
    clean_company = (company or "").strip()

    if len(clean_name) < 2:
        return False, "Display name must be at least 2 characters.", None
    if "@" not in clean_new_email or "." not in clean_new_email.split("@")[-1]:
        return False, "Enter a valid email address.", None
    if new_password and len(new_password) < 6:
        return False, "New password must be at least 6 characters.", None

    store = load_store()
    users = store.get("users", {})
    existing_user = users.get(old_key)
    if not existing_user:
        return False, "Active user record not found.", None

    if clean_new_email != old_key and clean_new_email in users:
        return False, "That email address is already used by another account.", None

    updated = dict(existing_user)
    updated["full_name"] = clean_name
    updated["title"] = clean_title or existing_user.get("title", "")
    updated["company"] = clean_company or existing_user.get("company", "Independent")
    updated["email"] = clean_new_email
    if new_password:
        updated["password_hash"] = hash_password(new_password)

    if clean_new_email != old_key:
        del users[old_key]
        users[clean_new_email] = updated
        # Keep any candidate applications linked if login email changed
        for app in store.get("applications", []):
            if (app.get("candidate_email") or "").lower() == old_key:
                app["candidate_email"] = clean_new_email
    else:
        users[old_key] = updated

    save_store(store)
    return True, "Profile and company details updated.", updated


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
    """Persists a candidate resume submission or direct HR upload into shared storage."""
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
                "source": source,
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
