"""Optional Role Requisition Templates for HR Custom Job Builder."""

from __future__ import annotations

from typing import Any, Dict


JOB_PRESETS: Dict[str, Dict[str, Any]] = {
    "Senior AI / Machine Learning Engineer": {
        "job_title": "Senior AI / Machine Learning Engineer",
        "department": "Applied AI & Intelligent Systems",
        "location": "Hybrid / Remote",
        "threshold": 60.0,
        "target_experience_years": 5.0,
        "target_education": "Bachelor",
        "company_needs": "Design and deploy scalable ML models, NLP pipelines, and low-latency inference services.",
        "required_skills": "Python, Machine Learning, Scikit-Learn, PyTorch, SQL, Docker, Git",
        "preferred_skills": "NLP, Transformers, FastAPI, AWS, Kubernetes",
        "description_text": """Job Title: Senior AI / Machine Learning Engineer
Department: Applied AI & Intelligent Systems
Location: Hybrid / Remote

Role Overview:
Design, train, and deploy scalable machine learning models and NLP systems into production environments.

Key Responsibilities:
- Architect machine learning and deep learning pipelines using Python, Scikit-Learn, and PyTorch.
- Build production NLP workflows utilizing Transformers and embeddings.
- Query structured datasets using SQL and PostgreSQL.
- Containerize inference APIs with Docker on AWS and Kubernetes.""",
    },
    "Full Stack Python Developer": {
        "job_title": "Full Stack Python Developer",
        "department": "Product Engineering",
        "location": "Hybrid",
        "threshold": 60.0,
        "target_experience_years": 3.0,
        "target_education": "Bachelor",
        "company_needs": "Deliver responsive SaaS customer web applications backed by FastAPI and PostgreSQL services.",
        "required_skills": "Python, Django, FastAPI, React, PostgreSQL, Docker, Git",
        "preferred_skills": "TypeScript, Redis, AWS, CI/CD, Next.js",
        "description_text": """Job Title: Full Stack Python Developer
Department: Product Engineering
Location: Hybrid

Role Overview:
Build end-to-end features spanning modern React frontends and scalable Python backend services.

Key Responsibilities:
- Build REST APIs and backend services using Python, FastAPI, and Django.
- Implement responsive interfaces using React, JavaScript, and TypeScript.
- Design relational schemas and tune queries in PostgreSQL.""",
    },
    "Cloud & DevOps Engineer": {
        "job_title": "Cloud & DevOps Engineer",
        "department": "Infrastructure & Platform Reliability",
        "location": "Remote",
        "threshold": 60.0,
        "target_experience_years": 4.0,
        "target_education": "Bachelor",
        "company_needs": "Automate multi-region cloud infrastructure with Terraform IaC and zero-downtime CI/CD.",
        "required_skills": "AWS, Kubernetes, Docker, Terraform, CI/CD, Linux, Git",
        "preferred_skills": "Python, Bash/Shell, Microservices",
        "description_text": """Job Title: Cloud & DevOps Engineer
Department: Infrastructure & Platform Reliability
Location: Remote

Role Overview:
Automate infrastructure provisioning, Kubernetes orchestration, and release pipelines across AWS environments.""",
    },
    "Data Analyst / BI Specialist": {
        "job_title": "Data Analyst / BI Specialist",
        "department": "Enterprise Analytics",
        "location": "Remote",
        "threshold": 60.0,
        "target_experience_years": 3.0,
        "target_education": "Bachelor",
        "company_needs": "Transform operational data into KPI dashboards and reproducible SQL reporting models.",
        "required_skills": "SQL, Python, Pandas, Data Analysis, Data Visualization, Tableau",
        "preferred_skills": "Power BI, R, PostgreSQL, BigQuery",
        "description_text": """Job Title: Data Analyst / BI Specialist
Department: Enterprise Analytics
Location: Remote

Role Overview:
Build SQL reporting pipelines, perform exploratory analysis in Python and Pandas, and design BI dashboards.""",
    },
    "Backend Software Engineer": {
        "job_title": "Backend Software Engineer",
        "department": "Platform Engineering",
        "location": "Hybrid",
        "threshold": 60.0,
        "target_experience_years": 4.0,
        "target_education": "Bachelor",
        "company_needs": "Improve API throughput and database query latency across distributed microservices.",
        "required_skills": "Python, FastAPI, PostgreSQL, Docker, REST API, Git",
        "preferred_skills": "Redis, Microservices, Kubernetes, AWS, Unit Testing",
        "description_text": """Job Title: Backend Software Engineer
Department: Platform Engineering
Location: Hybrid

Role Overview:
Design low-latency REST APIs, distributed caches, and PostgreSQL data models.""",
    },
    "Frontend UI/UX Engineer": {
        "job_title": "Frontend UI/UX Engineer",
        "department": "Product Experience",
        "location": "Remote",
        "threshold": 60.0,
        "target_experience_years": 3.0,
        "target_education": "Bachelor",
        "company_needs": "Build accessible component systems and responsive product workflows in React and TypeScript.",
        "required_skills": "React, JavaScript, TypeScript, HTML/CSS, Next.js, Git",
        "preferred_skills": "GraphQL, REST API, Vue.js",
        "description_text": """Job Title: Frontend UI/UX Engineer
Department: Product Experience
Location: Remote

Role Overview:
Translate design systems into responsive React, TypeScript, and Next.js web applications.""",
    },
}
