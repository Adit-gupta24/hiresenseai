"""Enterprise Seed Datasets & In-Memory Sample PDF Builder for HireSense AI."""

from __future__ import annotations

from typing import Any, Dict, List


JOB_PRESETS: Dict[str, Dict[str, Any]] = {
    "Senior AI / Machine Learning Engineer": {
        "job_title": "Senior AI / Machine Learning Engineer",
        "department": "Applied AI & Intelligent Systems",
        "location": "Hybrid / Remote",
        "threshold": 60.0,
        "target_experience_years": 5.0,
        "target_education": "Bachelor",
        "company_needs": "Scale LLM inference microservices, lower NLP pipeline latency, and formalize MLOps model deployment.",
        "required_skills": "Python, Machine Learning, Scikit-Learn, PyTorch, SQL, Docker, Git",
        "preferred_skills": "NLP, Transformers, FastAPI, AWS, Kubernetes",
        "description_text": """Job Title: Senior AI / Machine Learning Engineer
Department: Applied AI & Intelligent Systems
Location: Hybrid / Remote

Role Overview:
We are seeking a Senior AI / Machine Learning Engineer to design, train, and deploy scalable ML models and NLP systems into production environments. You will partner with product engineering and data architecture teams to deliver low-latency APIs and reliable inference pipelines.

Key Responsibilities:
- Architect and optimize machine learning and deep learning models using Python, Scikit-Learn, and PyTorch.
- Build production NLP pipelines utilizing Transformers, embeddings, and retrieval architectures.
- Query and structure analytical datasets using SQL and PostgreSQL.
- Containerize services with Docker and manage resilient deployments on AWS and Kubernetes.
- Maintain disciplined version control, automated testing, and CI/CD pipelines via Git.

Required Qualifications:
- Strong proficiency in Python and core ML ecosystems (NumPy, Pandas, Scikit-Learn, PyTorch).
- Production experience with SQL databases, Docker containers, and Git workflows.
- Proven ability to write modular, testable engineering code.

Preferred Skills:
- Natural Language Processing (NLP), Hugging Face Transformers, FastAPI, AWS, and Kubernetes.""",
    },
    "Full Stack Python Developer": {
        "job_title": "Full Stack Python Developer",
        "department": "Product Engineering",
        "location": "Hybrid",
        "threshold": 60.0,
        "target_experience_years": 3.0,
        "target_education": "Bachelor",
        "company_needs": "Deliver responsive SaaS customer portals backed by resilient FastAPI and PostgreSQL microservices.",
        "required_skills": "Python, Django, FastAPI, React, PostgreSQL, Docker, Git",
        "preferred_skills": "TypeScript, Redis, AWS, CI/CD, Next.js",
        "description_text": """Job Title: Full Stack Python Developer
Department: Product Engineering
Location: Hybrid

Role Overview:
We are hiring a Full Stack Python Developer to ship end-to-end product features spanning modern React frontends and high-throughput Python APIs.

Key Responsibilities:
- Build scalable REST APIs and backend services using Python, FastAPI, and Django.
- Implement responsive frontend applications using React, JavaScript, TypeScript, and modern CSS.
- Design relational schemas and tune queries in PostgreSQL.
- Package and deploy applications via Docker and automated Git CI/CD workflows.

Required Qualifications:
- Proficiency with Python web frameworks (FastAPI or Django) and React.
- Solid relational database engineering in PostgreSQL and SQL.
- Hands-on experience with Docker containerization and Git.""",
    },
    "Cloud & DevOps Engineer": {
        "job_title": "Cloud & DevOps Engineer",
        "department": "Infrastructure & Platform Reliability",
        "location": "Remote",
        "threshold": 60.0,
        "target_experience_years": 4.0,
        "target_education": "Bachelor",
        "company_needs": "Standardize multi-region EKS clusters with Terraform IaC and zero-downtime deployment automation.",
        "required_skills": "AWS, Kubernetes, Docker, Terraform, CI/CD, Linux, Git",
        "preferred_skills": "Python, Bash/Shell, Microservices",
        "description_text": """Job Title: Cloud & DevOps Engineer
Department: Infrastructure & Platform Reliability
Location: Remote

Role Overview:
We are seeking a Cloud & DevOps Engineer to automate infrastructure provisioning, Kubernetes orchestration, and release pipelines across AWS environments.

Key Responsibilities:
- Author reusable Infrastructure-as-Code modules using Terraform for AWS (EC2, S3, EKS, VPC).
- Manage production Kubernetes clusters, container registries, and Docker deployments.
- Architect reliable CI/CD automation pipelines and Linux observability tooling.
- Automate operational runbooks in Python and Bash/Shell.""",
    },
    "Data Analyst / BI Specialist": {
        "job_title": "Data Analyst / BI Specialist",
        "department": "Enterprise Analytics",
        "location": "Remote",
        "threshold": 60.0,
        "target_experience_years": 3.0,
        "target_education": "Bachelor",
        "company_needs": "Transform operational telemetry into executive KPI dashboards and reproducible SQL models.",
        "required_skills": "SQL, Python, Pandas, Data Analysis, Data Visualization, Tableau",
        "preferred_skills": "Power BI, R, PostgreSQL, BigQuery",
        "description_text": """Job Title: Data Analyst / BI Specialist
Department: Enterprise Analytics
Location: Remote

Role Overview:
We are seeking a Data Analyst to build reliable SQL reporting pipelines, perform exploratory analysis in Python and Pandas, and craft executive BI dashboards in Tableau or Power BI.""",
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
Seeking a Backend Software Engineer to design low-latency REST APIs, distributed caches, and PostgreSQL data models.""",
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
Seeking a Frontend Engineer to translate design systems into clean, responsive React, TypeScript, and Next.js web applications.""",
    },
}


SAMPLE_CANDIDATES: List[Dict[str, Any]] = [
    {
        "filename": "Aris_Thorne_AI_Engineer_Resume.pdf",
        "candidate_name": "Dr. Aris Thorne",
        "email": "aris.thorne.ai@example.com",
        "phone": "+1 (555) 234-5678",
        "linkedin": "https://linkedin.com/in/aris-thorne",
        "github": "https://github.com/aristhorne",
        "page_count": 2,
        "text": """Dr. Aris Thorne
Senior Machine Learning & NLP Specialist
Email: aris.thorne.ai@example.com | Phone: +1 (555) 234-5678
LinkedIn: linkedin.com/in/aris-thorne | GitHub: github.com/aristhorne
Location: Boston, MA

PROFESSIONAL SUMMARY
Machine Learning Engineer with 6+ years of experience building scalable AI systems, NLP pipelines, and deep learning architectures. Proven track record taking models from research prototypes to high-scale production using Python, Scikit-Learn, PyTorch, Docker, and AWS.

CORE TECHNICAL SKILLS
- Programming & Core: Python, SQL, C++, Bash
- ML & AI: Machine Learning, Deep Learning, NLP, Scikit-Learn, PyTorch, TensorFlow, Transformers, Hugging Face, LLMs, RAG
- Data & Databases: Pandas, NumPy, PostgreSQL, MongoDB, Redis
- Cloud & DevOps: Docker, Kubernetes, AWS, Git, CI/CD, Linux
- Frameworks & APIs: FastAPI, Flask, REST API, Microservices

WORK EXPERIENCE
Lead AI Research Engineer | Synthetix AI Labs (2021 - Present)
- Architected enterprise NLP question-answering systems leveraging Transformers and PyTorch, improving retrieval precision by 34%.
- Trained custom classification and regression algorithms using Scikit-Learn and Pandas across large production datasets.
- Deployed real-time inference microservices packaged in Docker containers and managed on AWS EKS with Kubernetes.
- Mentored engineers, enforced Git workflow standards, and maintained automated pytest coverage.

Machine Learning Developer | DataVerve Technologies (2018 - 2021)
- Developed predictive analytics models using Scikit-Learn, XGBoost, and SQL queries.
- Implemented REST API inference endpoints with FastAPI.

EDUCATION
Ph.D. in Computer Science (Artificial Intelligence) | MIT (2018)
B.S. in Computer Science | Carnegie Mellon University (2014)""",
    },
    {
        "filename": "Priya_Sharma_FullStack_Python_Resume.pdf",
        "candidate_name": "Priya Sharma",
        "email": "priya.sharma@example.com",
        "phone": "+1 (555) 876-5432",
        "linkedin": "https://linkedin.com/in/priyasharma-dev",
        "github": "https://github.com/priyasharma",
        "page_count": 2,
        "text": """Priya Sharma
Senior Full Stack & Python Backend Developer
Email: priya.sharma@example.com | Phone: +1 (555) 876-5432
LinkedIn: linkedin.com/in/priyasharma-dev | GitHub: github.com/priyasharma
Location: Austin, TX

PROFESSIONAL SUMMARY
Senior Software Developer with 5+ years of experience specializing in Python, Django, FastAPI, and PostgreSQL. Skilled at designing resilient REST APIs, microservices, and interactive web applications with foundational Machine Learning and Docker containerization experience.

TECHNICAL SKILLS
- Languages: Python, JavaScript, TypeScript, SQL, HTML, CSS
- Backend & Frameworks: FastAPI, Django, Flask, React, Node.js, REST API, GraphQL
- Databases: PostgreSQL, MySQL, Redis, SQLite
- Cloud & Tools: Docker, Git, GitHub Actions, AWS, Linux, Agile/Scrum
- AI & Data: Pandas, NumPy, Machine Learning, Scikit-Learn

WORK EXPERIENCE
Senior Backend Engineer | CloudScale Systems (2021 - Present)
- Designed and maintained high-throughput Python microservices using FastAPI and PostgreSQL handling 2M+ daily requests.
- Integrated Docker and CI/CD pipelines through Git for automated deployment to AWS ECS.
- Built internal Scikit-Learn anomaly detection classifiers for system telemetry.

Full Stack Developer | Nexa Solutions (2019 - 2021)
- Built database schemas and optimized complex SQL queries across PostgreSQL clusters.
- Developed customer dashboards with Django and React.

EDUCATION
B.S. in Information Technology | University of Texas at Austin (2019)""",
    },
    {
        "filename": "Elena_Rostova_Cloud_DevOps_Resume.pdf",
        "candidate_name": "Elena Rostova",
        "email": "elena.rostova@example.com",
        "phone": "+1 (555) 432-1098",
        "linkedin": "https://linkedin.com/in/elena-rostova",
        "github": "https://github.com/erostova",
        "page_count": 2,
        "text": """Elena Rostova
Senior Cloud & DevOps Engineer
Email: elena.rostova@example.com | Phone: +1 (555) 432-1098
LinkedIn: linkedin.com/in/elena-rostova | GitHub: github.com/erostova
Location: Seattle, WA

PROFESSIONAL SUMMARY
Cloud and Infrastructure Engineer with 7 years of expertise in AWS, Kubernetes, Docker, Terraform, and CI/CD automation. Experienced in Python scripting, Linux infrastructure hardening, and SQL observability pipelines.

TECHNICAL EXPERTISE
- Cloud Platforms: AWS (EKS, EC2, S3, IAM, CloudWatch), Azure, Google Cloud (GCP)
- Containers & Orchestration: Docker, Kubernetes, Helm
- Infrastructure as Code: Terraform, Ansible
- CI/CD & Version Control: Git, GitHub Actions, Jenkins, GitLab CI
- Scripting & Storage: Python, Bash/Shell, SQL, Linux Administration

EXPERIENCE
Lead DevOps Engineer | Nimbus Cloud Systems (2020 - Present)
- Automated deployment of containerized microservices using Kubernetes, Docker, and Terraform on AWS.
- Configured Git CI/CD pipelines reducing deployment lead time by 45%.
- Authored Python and Bash automation scripts for health checks and database backups.

Site Reliability Engineer | Apex Digital (2017 - 2020)
- Administered production Linux clusters, Docker workloads, and Grafana observability.

EDUCATION
B.S. in Systems Engineering | University of Washington (2017)""",
    },
    {
        "filename": "Alex_Rivera_FullStack_Resume.pdf",
        "candidate_name": "Alex Rivera",
        "email": "candidate@hiresense.ai",
        "phone": "+1 (555) 901-2345",
        "linkedin": "https://linkedin.com/in/alex-rivera-eng",
        "github": "https://github.com/alexrivera",
        "page_count": 1,
        "text": """Alex Rivera
Full Stack Software Engineer
Email: candidate@hiresense.ai | Phone: +1 (555) 901-2345
LinkedIn: linkedin.com/in/alex-rivera-eng | GitHub: github.com/alexrivera
Location: San Francisco, CA

PROFESSIONAL SUMMARY
Full Stack Software Engineer with 4 years of experience delivering responsive web applications and scalable backend services using Python, FastAPI, React, TypeScript, and PostgreSQL.

TECHNICAL SKILLS
- Languages: Python, JavaScript, TypeScript, SQL, HTML, CSS
- Frameworks: React, Next.js, FastAPI, Django, REST API
- Databases & Cloud: PostgreSQL, Redis, Docker, Git, AWS
- Testing & Process: Unit Testing, pytest, Agile/Scrum

WORK EXPERIENCE
Full Stack Engineer | PixelCraft Interactive (2022 - Present)
- Built interactive SaaS analytics dashboards using React, TypeScript, and Next.js backed by FastAPI REST endpoints.
- Managed relational models and query indexing in PostgreSQL.
- Containerized development and staging environments with Docker and GitHub Actions.

Software Developer | Horizon Labs (2020 - 2022)
- Developed internal workflow tools using Django, Python, and PostgreSQL.
- Implemented automated pytest test suites and peer code reviews.

EDUCATION
B.S. in Software Engineering | San Jose State University (2020)""",
    },
]


def create_pdf_bytes(content: str) -> bytes:
    """Generates a valid PDF 1.4 byte stream in memory from plain text."""
    lines = content.splitlines()
    stream_lines = ["BT", "/F1 10 Tf", "50 750 Td", "14 TL"]
    for line in lines:
        if not line.strip():
            stream_lines.append("T*")
            continue
        clean = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream_lines.append(f"({clean}) Tj")
        stream_lines.append("T*")
    stream_lines.append("ET")

    text_stream = "\n".join(stream_lines).encode("latin-1", "replace")
    stream_len = len(text_stream)

    p1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    p2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    p3 = b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
    p4 = f"4 0 obj\n<< /Length {stream_len} >>\nstream\n".encode("latin-1") + text_stream + b"\nendstream\nendobj\n"
    p5 = b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"

    header = b"%PDF-1.4\n"
    o1 = len(header)
    o2 = o1 + len(p1)
    o3 = o2 + len(p2)
    o4 = o3 + len(p3)
    o5 = o4 + len(p4)
    xref_offset = o5 + len(p5)

    xref_table = f"""xref
0 6
0000000000 65535 f 
{o1:010d} 00000 n 
{o2:010d} 00000 n 
{o3:010d} 00000 n 
{o4:010d} 00000 n 
{o5:010d} 00000 n 
trailer
<<
  /Size 6
  /Root 1 0 R
>>
startxref
{xref_offset}
%%EOF
""".encode("latin-1")

    return header + p1 + p2 + p3 + p4 + p5 + xref_table
