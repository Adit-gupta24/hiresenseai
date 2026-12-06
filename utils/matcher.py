"""Self-Contained NLP Preprocessing, Synonym-Aware Skill Matching, Hybrid Scoring & Readiness Engine."""

from __future__ import annotations

import math
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CURRENT_YEAR = 2026

STOPWORDS: Set[str] = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any",
    "are", "aren't", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can't", "cannot", "could", "couldn't", "did",
    "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each",
    "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have",
    "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", "here's",
    "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll",
    "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself",
    "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not",
    "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll",
    "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's",
    "the", "their", "theirs", "them", "themselves", "then", "there", "there's",
    "these", "they", "they'd", "they'll", "they're", "they've", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we",
    "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when",
    "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why",
    "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're",
    "you've", "your", "yours", "yourself", "yourselves",
    "candidate", "curriculum", "vitae", "resume", "page", "phone", "email",
    "responsible", "experienced", "experience", "duties", "etc", "years",
}

TECH_TOKEN_REPLACEMENTS = {
    r"(?i)(?:\b|(?<=\s))c\+\+(?=[,\s\.;:\)]|$)": " cplusplus ",
    r"(?i)(?:\b|(?<=\s))c\#(?=[,\s\.;:\)]|$)": " csharp ",
    r"(?i)(?:\b|(?<=\s))\.net(?=[,\s\.;:\)]|$)": " dotnet ",
    r"(?i)\bnode\.js\b": " nodejs ",
    r"(?i)\bnext\.js\b": " nextjs ",
    r"(?i)\bvue\.js\b": " vuejs ",
    r"(?i)\breact\.js\b": " react ",
    r"(?i)\bci[\/\\]cd\b": " cicd ",
    r"(?i)\btcp\/ip\b": " tcpip ",
}

DEFAULT_SKILLS_TAXONOMY: Dict[str, Dict[str, str]] = {
    "Programming Languages": {
        "Python": r"\bpython(?:3)?\b",
        "Java": r"\bjava\b(?!script)",
        "JavaScript": r"\b(?:javascript|js|ecmascript|es6)\b",
        "TypeScript": r"\b(?:typescript|ts)\b",
        "C++": r"\b(?:c\+\+|cplusplus|cpp)\b",
        "C#": r"\b(?:c\#|csharp)\b",
        "C": r"\b(?<!\w)c(?!\w|[+#])\b",
        "Go": r"\b(?:golang|go)\b(?!\s+(?:to|for|with))",
        "Rust": r"\brust\b",
        "Ruby": r"\bruby\b",
        "PHP": r"\bphp\b",
        "Swift": r"\bswift\b",
        "Kotlin": r"\bkotlin\b",
        "SQL": r"\bsql\b",
        "R": r"\b(?<!\w)r(?!\w|[+&])\b",
        "Scala": r"\bscala\b",
        "Bash/Shell": r"\b(?:bash|shell\s*scripting|zsh|powershell)\b",
    },
    "Web & Backend Frameworks": {
        "React": r"\b(?:react|react\.?js|reactjs)\b",
        "Angular": r"\bangular(?:\.?js)?\b",
        "Vue.js": r"\b(?:vue|vue\.?js|vuejs)\b",
        "Next.js": r"\bnext\.?js\b",
        "Node.js": r"\bnode(?:\.?js|js)?\b",
        "Express": r"\bexpress(?:\.?js)?\b",
        "Django": r"\bdjango\b",
        "FastAPI": r"\bfastapi\b",
        "Flask": r"\bflask\b",
        "Spring Boot": r"\bspring\s*boot\b",
        "ASP.NET": r"\b(?:asp\.?net|\.net(?:\s*core)?)\b",
        "GraphQL": r"\bgraphql\b",
        "REST API": r"\b(?:rest|restful|rest\s*apis?|web\s*apis?)\b",
        "HTML/CSS": r"\b(?:html|html5|css|css3|sass|tailwind|bootstrap)\b",
    },
    "Data Science & AI/ML": {
        "Machine Learning": r"\b(?:machine\s*learning|ml|statistical\s*learning|predictive\s*modeling)\b",
        "Deep Learning": r"\b(?:deep\s*learning|dl|neural\s*networks?|cnn|rnn)\b",
        "NLP": r"\b(?:nlp|natural\s+language\s+processing|text\s*processing|text\s*mining)\b",
        "Computer Vision": r"\b(?:computer\s*vision|cv|image\s*processing)\b",
        "Scikit-Learn": r"\b(?:scikit[\s-]*learn|sklearn)\b",
        "TensorFlow": r"\b(?:tensorflow|tf)\b",
        "PyTorch": r"\b(?:pytorch|torch)\b",
        "Keras": r"\bkeras\b",
        "Pandas": r"\bpandas\b",
        "NumPy": r"\bnumpy\b",
        "OpenCV": r"\bopencv\b",
        "Large Language Models (LLMs)": r"\b(?:llms?|large\s+language\s+models?)\b",
        "Generative AI": r"\b(?:generative\s*ai|genai)\b",
        "Transformers": r"\b(?:transformers?|hugging\s*face|bert|gpt)\b",
        "Retrieval-Augmented Generation (RAG)": r"\b(?:rag|retrieval[\s-]augmented\s+generation)\b",
        "XGBoost": r"\bxgboost\b",
        "Data Analysis": r"\b(?:data\s+analysis|data\s+analytics|eda|exploratory\s+data\s+analysis)\b",
        "Data Visualization": r"\b(?:data\s+visualization|power\s*bi|tableau|matplotlib|seaborn|dashboarding)\b",
    },
    "Databases & Storage": {
        "PostgreSQL": r"\b(?:postgresql|postgres)\b",
        "MySQL": r"\bmysql\b",
        "MongoDB": r"\bmongodb\b",
        "Redis": r"\bredis\b",
        "SQLite": r"\bsqlite\b",
        "Elasticsearch": r"\belasticsearch\b",
        "Snowflake": r"\bsnowflake\b",
        "BigQuery": r"\bbigquery\b",
    },
    "Cloud & DevOps": {
        "AWS": r"\b(?:aws|amazon\s+web\s+services|ec2|s3|eks)\b",
        "Azure": r"\b(?:azure|microsoft\s+azure)\b",
        "Google Cloud (GCP)": r"\b(?:gcp|google\s+cloud(?:\s+platform)?)\b",
        "Docker": r"\b(?:docker|containerization|containers?)\b",
        "Kubernetes": r"\b(?:kubernetes|k8s|container\s*orchestration)\b",
        "Terraform": r"\b(?:terraform|iac|infrastructure\s+as\s+code)\b",
        "CI/CD": r"\b(?:ci[\/\\]cd|continuous\s+integration|github\s*actions|gitlab\s*ci|jenkins)\b",
        "Linux": r"\b(?:linux|ubuntu|centos|debian|unix)\b",
        "Git": r"\b(?:git|github|gitlab|version\s*control)\b",
    },
    "Methodologies & Architecture": {
        "Agile/Scrum": r"\b(?:agile|scrum|kanban|sprints)\b",
        "System Design": r"\b(?:system\s+design|software\s+architecture|scalability)\b",
        "Microservices": r"\b(?:microservices?|distributed\s+systems?)\b",
        "Unit Testing": r"\b(?:unit\s+testing|pytest|unittest|tdd|automated\s+testing)\b",
    },
}

SKILL_ALIASES: Dict[str, List[str]] = {
    "python": ["python", "python3", "python 3", "py"],
    "pytorch": ["pytorch", "torch", "deep learning", "neural networks", "dl"],
    "tensorflow": ["tensorflow", "tf", "keras", "deep learning", "neural networks"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn", "machine learning", "ml"],
    "machine learning": ["machine learning", "ml", "statistical learning", "predictive modeling"],
    "deep learning": ["deep learning", "dl", "neural network", "neural networks", "cnn", "rnn", "pytorch", "tensorflow"],
    "nlp": ["nlp", "natural language processing", "text processing", "text mining", "transformers", "hugging face"],
    "transformers": ["transformers", "transformer", "hugging face", "bert", "gpt", "llm", "large language models"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite", "rdbms", "t-sql", "pl/sql"],
    "postgresql": ["postgresql", "postgres", "pg", "sql", "relational db"],
    "mysql": ["mysql", "sql"],
    "mongodb": ["mongodb", "nosql", "document store"],
    "redis": ["redis", "caching", "in-memory cache"],
    "docker": ["docker", "container", "containers", "containerization"],
    "kubernetes": ["kubernetes", "k8s", "container orchestration", "helm"],
    "aws": ["aws", "amazon web services", "ec2", "s3", "lambda", "eks"],
    "azure": ["azure", "microsoft azure"],
    "google cloud (gcp)": ["gcp", "google cloud", "google cloud platform", "bigquery"],
    "git": ["git", "github", "gitlab", "version control", "bitbucket"],
    "ci/cd": ["ci/cd", "ci-cd", "cicd", "continuous integration", "github actions", "gitlab ci", "jenkins"],
    "fastapi": ["fastapi", "rest api", "python api"],
    "flask": ["flask", "python web", "rest api"],
    "django": ["django", "django rest framework", "drf"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs", "node", "express"],
    "typescript": ["typescript", "ts"],
    "javascript": ["javascript", "js", "ecmascript", "es6"],
    "data analysis": ["data analysis", "data analytics", "eda", "exploratory data analysis"],
    "data visualization": ["data visualization", "tableau", "power bi", "powerbi", "matplotlib", "seaborn"],
    "tableau": ["tableau", "data visualization"],
    "power bi": ["power bi", "powerbi", "data visualization"],
    "pandas": ["pandas", "dataframe"],
    "numpy": ["numpy"],
    "linux": ["linux", "ubuntu", "debian", "centos", "bash", "unix"],
    "rest api": ["rest api", "restful", "restful api", "restful apis", "rest apis", "web apis", "fastapi"],
    "microservices": ["microservices", "microservice", "distributed systems"],
    "system design": ["system design", "software architecture", "scalability"],
    "agile/scrum": ["agile", "scrum", "kanban"],
    "unit testing": ["unit testing", "pytest", "unittest", "tdd", "automated testing"],
    "c++": ["c++", "cplusplus", "cpp"],
    "c#": ["c#", "csharp", "dotnet", ".net"],
    "html/css": ["html", "html5", "css", "css3", "tailwind", "tailwind css", "bootstrap", "sass"],
    "terraform": ["terraform", "iac", "infrastructure as code"],
}

ABBREVIATION_EXPANSIONS: Dict[str, str] = {
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "ai": "Machine Learning",
    "js": "JavaScript",
    "ts": "TypeScript",
    "postgres": "PostgreSQL",
    "pg": "PostgreSQL",
    "k8s": "Kubernetes",
    "tf": "TensorFlow",
    "sklearn": "Scikit-Learn",
    "nlp": "NLP",
    "cv": "Computer Vision",
    "genai": "Generative AI",
    "llm": "Large Language Models (LLMs)",
    "llms": "Large Language Models (LLMs)",
    "rag": "Retrieval-Augmented Generation (RAG)",
    "gcp": "Google Cloud (GCP)",
    "aws": "AWS",
    "cicd": "CI/CD",
    "ci/cd": "CI/CD",
    "drf": "Django",
    "bi": "Data Visualization",
    "powerbi": "Data Visualization",
    "reactjs": "React",
    "nodejs": "Node.js",
    "nextjs": "Next.js",
    "vuejs": "Vue.js",
    "cpp": "C++",
    "csharp": "C#",
    "dotnet": "ASP.NET",
}


def _build_flat_patterns() -> Dict[str, re.Pattern]:
    patterns: Dict[str, re.Pattern] = {}
    for _, skills in DEFAULT_SKILLS_TAXONOMY.items():
        for canon, pat in skills.items():
            patterns[canon] = re.compile(pat, re.IGNORECASE)
    return patterns


_FLAT_PATTERNS = _build_flat_patterns()


def clean_text_for_nlp(text: str, remove_stopwords: bool = True) -> str:
    """Cleans text for TF-IDF comparison while removing PII and preserving technical tokens."""
    if not text:
        return ""
    cleaned = text.lower()
    cleaned = re.sub(r"https?://\S+|www\.\S+", " ", cleaned)
    cleaned = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b", " ", cleaned)
    cleaned = re.sub(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", " ", cleaned)
    cleaned = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\uf0b7\*\-—–|]", " ", cleaned)
    for pattern, replacement in TECH_TOKEN_REPLACEMENTS.items():
        cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    words = cleaned.split()
    if remove_stopwords:
        words = [w for w in words if w not in STOPWORDS and len(w) > 1]
    return " ".join(words)


def parse_skill_string(skill_text: str) -> List[str]:
    """Parses comma, semicolon, or newline separated skills into deduplicated list."""
    if not skill_text or not skill_text.strip():
        return []
    raw_tokens = re.split(r"[,;\n\r]+", skill_text)
    cleaned_skills: List[str] = []
    seen: Set[str] = set()
    for token in raw_tokens:
        clean_token = token.strip()
        if clean_token and clean_token.lower() not in seen:
            cleaned_skills.append(clean_token)
            seen.add(clean_token.lower())
    return cleaned_skills


def extract_skills_from_text(text: str) -> Dict[str, Any]:
    """Extracts canonical skills grouped by category from text."""
    if not text:
        return {"all_skills": [], "by_category": {}, "total_count": 0}
    all_matched: Set[str] = set()
    by_category: Dict[str, List[str]] = {}
    for category, skills in DEFAULT_SKILLS_TAXONOMY.items():
        cat_matches: List[str] = []
        for canonical, pattern_str in skills.items():
            if re.search(pattern_str, text, re.IGNORECASE):
                cat_matches.append(canonical)
                all_matched.add(canonical)
        if cat_matches:
            by_category[category] = cat_matches
    return {
        "all_skills": sorted(list(all_matched)),
        "by_category": by_category,
        "total_count": len(all_matched),
    }


def _direct_skill_match(candidate_text: str, lower_text: str, skill: str) -> bool:
    skill_lower = skill.lower()
    pattern = _FLAT_PATTERNS.get(skill)
    if pattern is None:
        for canon, pat in _FLAT_PATTERNS.items():
            if canon.lower() == skill_lower:
                pattern = pat
                break
    if pattern is not None and pattern.search(candidate_text):
        return True

    if any(sep in skill for sep in ["/", "&", "+", " or ", ","]):
        for part in re.split(r"[/&+,]|\bor\b", skill):
            p_clean = part.strip()
            if len(p_clean) >= 2:
                sub_pat = _FLAT_PATTERNS.get(p_clean)
                if sub_pat and sub_pat.search(candidate_text):
                    return True
                if re.search(rf"\b{re.escape(p_clean.lower())}\b", lower_text):
                    return True

    aliases = SKILL_ALIASES.get(skill_lower)
    if not aliases:
        for alias_key, alias_list in SKILL_ALIASES.items():
            if alias_key in skill_lower or skill_lower in alias_key:
                aliases = alias_list
                break
    if aliases:
        for alias in aliases:
            if re.search(rf"\b{re.escape(alias)}(?:s)?\b", lower_text):
                return True

    if re.search(rf"\b{re.escape(skill_lower)}(?:s)?\b", lower_text):
        return True
    return False


def smart_match_target_skills(
    candidate_text: str,
    target_skills: List[str],
) -> Tuple[List[str], List[str]]:
    """Bidirectional synonym-aware skill matching preserving HR's original tag names."""
    if not target_skills:
        return [], []
    if not candidate_text:
        return [], [s.strip() for s in target_skills if s.strip()]

    matched: List[str] = []
    missing: List[str] = []
    lower_text = candidate_text.lower()

    for raw_skill in target_skills:
        skill = raw_skill.strip()
        if not skill:
            continue

        if _direct_skill_match(candidate_text, lower_text, skill):
            matched.append(skill)
            continue

        expanded = ABBREVIATION_EXPANSIONS.get(skill.lower())
        if expanded and _direct_skill_match(candidate_text, lower_text, expanded):
            matched.append(skill)
            continue

        matched_via_group = False
        skill_lower = skill.lower()
        for canon_key, alias_list in SKILL_ALIASES.items():
            group_terms = {canon_key.lower()} | {a.lower() for a in alias_list}
            if skill_lower in group_terms:
                for term in group_terms:
                    if re.search(rf"\b{re.escape(term)}(?:s)?\b", lower_text):
                        matched_via_group = True
                        break
            if matched_via_group:
                break

        if matched_via_group:
            matched.append(skill)
        else:
            missing.append(skill)

    return matched, missing


def compute_calibrated_semantic_similarity(resume_text: str, jd_text: str) -> Dict[str, Any]:
    """Computes calibrated semantic similarity with empirical logistic normalization."""
    clean_resume = clean_text_for_nlp(resume_text, remove_stopwords=True)
    clean_jd = clean_text_for_nlp(jd_text, remove_stopwords=True)

    if not clean_resume.strip() or not clean_jd.strip():
        return {"semantic_score": 0.0, "raw_similarity": 0.0, "engine": "Empty Input"}

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        tfidf_matrix = vectorizer.fit_transform([clean_resume, clean_jd])
        raw_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])

        calibrated_sim = 1.0 / (1.0 + math.exp(-18.0 * (raw_sim - 0.13))) * 100.0
        jd_words = {w for w in clean_jd.split() if len(w) >= 3}
        res_words = {w for w in clean_resume.split() if len(w) >= 3}
        coverage_pct = (len(jd_words & res_words) / max(1, len(jd_words))) * 100.0

        final_score = round(max(0.0, min(100.0, 0.75 * calibrated_sim + 0.25 * coverage_pct)), 1)
        return {
            "semantic_score": final_score,
            "raw_similarity": round(raw_sim, 3),
            "engine": "Calibrated TF-IDF + Token Coverage",
        }
    except Exception:
        return {"semantic_score": 0.0, "raw_similarity": 0.0, "engine": "Fallback"}


def extract_experience_and_education(
    resume_text: str,
    target_years: float = 4.0,
    target_edu: str = "Bachelor",
) -> Dict[str, Any]:
    """Extracts candidate tenure and degree level against job criteria."""
    if not resume_text:
        return {
            "years_detected": 0.0,
            "edu_label": "Not Detected",
            "experience_fit_score": 50.0,
        }

    exp_years = 0.0
    explicit_matches = re.findall(
        r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp|specializing|building|crafting|expertise)?",
        resume_text,
        re.I,
    )
    if explicit_matches:
        valid_nums = [float(m) for m in explicit_matches if 0.5 <= float(m) <= 40.0]
        if valid_nums:
            exp_years = max(valid_nums)

    date_ranges = re.findall(
        r"\b(20\d\d|19\d\d)\s*(?:[-–]|to)\s*(present|current|now|20\d\d|19\d\d)\b",
        resume_text,
        re.I,
    )
    span_years = 0.0
    for start_str, end_str in date_ranges:
        start_yr = int(start_str)
        end_yr = CURRENT_YEAR if end_str.lower() in ("present", "current", "now") else int(end_str)
        if 0 < (end_yr - start_yr) <= 30:
            span_years += end_yr - start_yr

    final_years = max(exp_years, min(span_years, 25.0))
    if final_years == 0.0:
        if re.search(r"\b(lead|principal|architect|staff|director)\b", resume_text, re.I):
            final_years = 6.0
        elif re.search(r"\bsenior\b", resume_text, re.I):
            final_years = 5.0
        elif re.search(r"\bjunior|entry\b", resume_text, re.I):
            final_years = 1.5
        else:
            final_years = 3.0

    edu_level, edu_label = "Bachelor", "Bachelor's Degree"
    if re.search(r"\b(ph\.?d|doctorate|doctor of philosophy)\b", resume_text, re.I):
        edu_level, edu_label = "Doctorate", "Ph.D. / Doctorate"
    elif re.search(r"\b(master[\'s]*|m\.?s\b|m\.?tech|m\.?sc|mba)\b", resume_text, re.I):
        edu_level, edu_label = "Master", "Master's Degree"
    elif re.search(r"\b(bachelor[\'s]*|b\.?s\b|b\.?tech|b\.?e\b|b\.?sc)\b", resume_text, re.I):
        edu_level, edu_label = "Bachelor", "Bachelor's Degree"
    elif re.search(r"\b(associate|diploma)\b", resume_text, re.I):
        edu_level, edu_label = "Associate", "Associate / Diploma"

    target_y = max(1.0, float(target_years))
    if final_years >= target_y:
        exp_score = 100.0
    elif final_years >= target_y - 1.0:
        exp_score = 85.0
    elif final_years >= target_y - 2.0:
        exp_score = 70.0
    else:
        exp_score = max(35.0, (final_years / target_y) * 100.0)

    edu_hierarchy = {"Doctorate": 3, "Master": 2, "Bachelor": 1, "Associate": 0, "Any": 0}
    edu_score = 100.0 if edu_hierarchy.get(edu_level, 1) >= edu_hierarchy.get(target_edu, 1) else 80.0

    return {
        "years_detected": round(final_years, 1),
        "edu_label": edu_label,
        "experience_fit_score": round(0.70 * exp_score + 0.30 * edu_score, 1),
    }


def compute_category_breakdown(
    resume_text: str,
    job_required_skills: List[str],
    job_preferred_skills: List[str],
) -> Dict[str, float]:
    """Computes normalized 0-100 category scores for side-by-side comparison charts."""
    extracted = extract_skills_from_text(resume_text)
    by_cat = extracted.get("by_category", {})
    axes = {
        "Programming": "Programming Languages",
        "AI / ML & Data": "Data Science & AI/ML",
        "Web & APIs": "Web & Backend Frameworks",
        "Cloud & DevOps": "Cloud & DevOps",
        "Databases": "Databases & Storage",
        "Architecture": "Methodologies & Architecture",
    }
    target_set = {s.lower() for s in (job_required_skills + job_preferred_skills)}
    cat_scores: Dict[str, float] = {}
    for axis_label, tax_cat in axes.items():
        cat_skills = DEFAULT_SKILLS_TAXONOMY.get(tax_cat, {})
        found_in_cat = by_cat.get(tax_cat, [])
        relevant_in_jd = [s for s in cat_skills if s.lower() in target_set]
        if relevant_in_jd:
            matched_rel, _ = smart_match_target_skills(resume_text, relevant_in_jd)
            score = (len(matched_rel) / max(1, len(relevant_in_jd))) * 100.0
        else:
            score = min(len(found_in_cat) / 3.0, 1.0) * 100.0
        cat_scores[axis_label] = round(min(100.0, max(0.0, score)), 1)
    return cat_scores


def generate_interview_questions(
    candidate_name: str,
    job_title: str,
    matched_required: List[str],
    missing_required: List[str],
    years_exp: float,
) -> List[str]:
    """Generates structured interview focus areas targeting skill gaps and verification."""
    questions: List[str] = []
    if missing_required:
        top_missing = ", ".join(missing_required[:3])
        questions.append(
            f"Skill Gap Verification ({top_missing}): Probe adjacent tooling experience and onboarding "
            f"readiness where {top_missing} did not appear explicitly."
        )
    if matched_required:
        core_pair = ", ".join(matched_required[:2])
        questions.append(
            f"Architecture Depth ({core_pair}): Request a production system walkthrough demonstrating "
            f"scalability, failure recovery, and design trade-offs with {core_pair}."
        )
    if years_exp >= 5.0:
        questions.append(
            f"Technical Leadership (~{years_exp:.1f} yrs): Assess cross-functional ownership, mentoring, "
            f"and high-priority incident delivery aligned to {job_title}."
        )
    else:
        questions.append(
            f"Execution & Ramp Velocity (~{years_exp:.1f} yrs): Evaluate testing standards, debugging methodology, "
            f"and autonomous execution speed for {candidate_name}."
        )
    return questions


def build_executive_summary(
    candidate_name: str,
    job_title: str,
    overall_score: float,
    skill_score: float,
    semantic_score: float,
    years_exp: float,
    edu_label: str,
    matched_required: List[str],
    missing_required: List[str],
) -> str:
    """Builds concise executive summary for HR and Hiring Managers."""
    strengths = ", ".join(matched_required[:4]) if matched_required else "adjacent technical domains"
    gaps = (
        f"Key skill gaps to probe: {', '.join(missing_required[:3])}."
        if missing_required
        else "Covers 100% of mandatory role competencies."
    )
    tier = (
        "high-alignment finalist"
        if overall_score >= 78
        else "solid contender"
        if overall_score >= 60
        else "partial match"
    )
    return (
        f"{candidate_name} profiles as a {tier} for {job_title} at {overall_score:.1f}% overall match "
        f"(Skills {skill_score:.1f}%, Context {semantic_score:.1f}%). Brings ~{years_exp:.1f} years "
        f"experience and {edu_label}, with verified strengths in {strengths}. {gaps}"
    )


def score_candidate_for_job(
    resume_data: Dict[str, Any],
    job_dict: Dict[str, Any],
    weight_skill: float = 0.50,
    weight_semantic: float = 0.40,
    weight_experience: float = 0.10,
) -> Dict[str, Any]:
    """Performs complete candidate evaluation against custom company job requirements."""
    job_title = job_dict.get("job_title", "Target Role")
    jd_text = job_dict.get("description_text", "") or job_dict.get("company_needs", "")
    req_raw = job_dict.get("required_skills", [])
    pref_raw = job_dict.get("preferred_skills", [])

    required_skills = req_raw if isinstance(req_raw, list) else parse_skill_string(str(req_raw))
    preferred_skills = pref_raw if isinstance(pref_raw, list) else parse_skill_string(str(pref_raw))
    if not required_skills and jd_text:
        required_skills = extract_skills_from_text(jd_text)["all_skills"]

    threshold = float(job_dict.get("threshold", 60.0))
    target_years = float(job_dict.get("target_experience_years", 3.0))
    target_edu = str(job_dict.get("target_education", "Bachelor"))

    resume_text = resume_data.get("text", "")
    sem_res = compute_calibrated_semantic_similarity(resume_text, jd_text)
    semantic_score = sem_res["semantic_score"]

    matched_req, missing_req = smart_match_target_skills(resume_text, required_skills)
    matched_pref, missing_pref = smart_match_target_skills(resume_text, preferred_skills)

    if required_skills and preferred_skills:
        skill_score = round(
            (0.80 * (len(matched_req) / len(required_skills)) + 0.20 * (len(matched_pref) / len(preferred_skills))) * 100.0,
            1,
        )
    elif required_skills:
        skill_score = round((len(matched_req) / len(required_skills)) * 100.0, 1)
    elif preferred_skills:
        skill_score = round((len(matched_pref) / len(preferred_skills)) * 100.0, 1)
    else:
        skill_score = semantic_score

    exp_info = extract_experience_and_education(resume_text, target_years=target_years, target_edu=target_edu)
    exp_score = exp_info["experience_fit_score"]

    total_w = max(0.01, weight_skill + weight_semantic + weight_experience)
    overall_score = round(
        ((weight_skill / total_w) * skill_score)
        + ((weight_semantic / total_w) * semantic_score)
        + ((weight_experience / total_w) * exp_score),
        1,
    )
    overall_score = max(0.0, min(100.0, overall_score))

    if overall_score >= threshold:
        recommendation = "Strong Match"
    elif overall_score >= max(40.0, threshold - 15.0):
        recommendation = "Potential Match"
    else:
        recommendation = "Low Match"

    all_extracted = extract_skills_from_text(resume_text)
    cat_breakdown = compute_category_breakdown(resume_text, required_skills, preferred_skills)
    candidate_name = resume_data.get("candidate_name", "Candidate")

    return {
        "job_id": job_dict.get("job_id"),
        "job_title": job_title,
        "candidate_name": candidate_name,
        "filename": resume_data.get("filename", "resume.pdf"),
        "overall_score": overall_score,
        "skill_match_score": skill_score,
        "semantic_score": semantic_score,
        "raw_similarity": sem_res["raw_similarity"],
        "experience_fit_score": exp_score,
        "years_experience": exp_info["years_detected"],
        "education_level": exp_info["edu_label"],
        "matched_required_skills": matched_req,
        "missing_required_skills": missing_req,
        "matched_preferred_skills": matched_pref,
        "missing_preferred_skills": missing_pref,
        "all_detected_skills": all_extracted["all_skills"],
        "skills_by_category": all_extracted["by_category"],
        "category_scores": cat_breakdown,
        "recommendation": recommendation,
        "interview_questions": generate_interview_questions(
            candidate_name, job_title, matched_req, missing_req, exp_info["years_detected"]
        ),
        "executive_summary": build_executive_summary(
            candidate_name,
            job_title,
            overall_score,
            skill_score,
            semantic_score,
            exp_info["years_detected"],
            exp_info["edu_label"],
            matched_req,
            missing_req,
        ),
        "extraction_method": resume_data.get("extraction_method", "Parsed"),
    }


def compute_resume_readiness(
    resume_data: Dict[str, Any],
    job_dict: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Evaluates Candidate ATS readiness, completeness checklist, and role fit preview."""
    text = resume_data.get("text", "")
    words = len(text.split())
    extracted = extract_skills_from_text(text)
    all_skills = extracted.get("all_skills", [])
    exp_info = extract_experience_and_education(text)

    checks = {
        "Email Address": bool(resume_data.get("email")),
        "Phone Number": bool(resume_data.get("phone")),
        "LinkedIn / GitHub Link": bool(resume_data.get("linkedin") or resume_data.get("github")),
        "Experience Section": bool(re.search(r"\b(experience|employment|work history|career)\b", text, re.I)),
        "Education Section": bool(re.search(r"\b(education|university|bachelor|master|ph\.?d|b\.?tech|b\.?s)\b", text, re.I)),
        "Technical Skill Density (5+)": len(all_skills) >= 5,
        "Sufficient Content (180+ words)": words >= 180,
    }
    completeness = round((sum(1 for ok in checks.values() if ok) / len(checks)) * 100.0, 1)

    tips: List[str] = []
    if not checks["Email Address"] or not checks["Phone Number"]:
        tips.append("Add a visible email address and phone number in the resume header.")
    if not checks["LinkedIn / GitHub Link"]:
        tips.append("Include a LinkedIn or GitHub profile URL for engineering portfolio verification.")
    if not checks["Experience Section"]:
        tips.append("Organize roles under a dedicated Experience heading with start and end years.")
    if not checks["Technical Skill Density (5+)"]:
        tips.append("List core languages, frameworks, and tools explicitly in a Skills summary block.")
    if not checks["Sufficient Content (180+ words)"]:
        tips.append("Expand role bullets with concrete architecture outcomes and technical tools used.")

    role_preview = score_candidate_for_job(resume_data, job_dict) if job_dict else None
    if role_preview and role_preview["missing_required_skills"]:
        tips.append(
            f"For {job_dict.get('job_title', 'this position')}, verify or highlight experience with: "
            f"{', '.join(role_preview['missing_required_skills'][:4])}."
        )

    grade = (
        "Interview Ready"
        if completeness >= 85.0
        else "Strong Profile"
        if completeness >= 60.0
        else "Needs Refinement"
    )

    return {
        "completeness_score": completeness,
        "readiness_grade": grade,
        "checks": checks,
        "word_count": words,
        "all_skills": all_skills,
        "years_experience": exp_info["years_detected"],
        "education_level": exp_info["edu_label"],
        "tips": tips,
        "role_preview": role_preview,
    }
