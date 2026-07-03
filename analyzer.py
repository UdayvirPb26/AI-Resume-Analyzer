import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None


SKILL_KEYWORDS = {
    "Programming": [
        "python", "java", "c", "c++", "javascript", "typescript", "sql",
        "html", "css", "php", "kotlin", "swift"
    ],
    "Web Development": [
        "flask", "django", "fastapi", "react", "node", "express",
        "rest api", "rest apis", "api", "bootstrap", "tailwind"
    ],
    "Database": [
        "mysql", "sqlite", "postgresql", "mongodb", "sqlalchemy",
        "database", "dbms"
    ],
    "AI / ML": [
        "machine learning", "deep learning", "nlp", "computer vision",
        "pytorch", "tensorflow", "keras", "scikit-learn", "sklearn",
        "hugging face", "transformers", "opencv", "numpy", "pandas",
        "matplotlib", "yolov8", "bert", "bart"
    ],
    "Tools": [
        "git", "github", "vs code", "vscode", "pycharm", "postman",
        "terminal", "linux", "docker"
    ],
    "Core CS": [
        "data structures", "algorithms", "operating systems",
        "computer networks", "oop", "object oriented", "dbms"
    ]
}

IMPORTANT_SECTIONS = {
    "summary": ["summary", "profile", "objective"],
    "education": ["education", "degree", "college", "university"],
    "skills": ["skills", "technical skills", "technologies"],
    "projects": ["projects", "project"],
    "experience": ["experience", "training", "internship", "trainee"],
    "contact": ["email", "phone", "linkedin", "github"]
}

ACTION_VERBS = [
    "developed", "built", "implemented", "designed", "created", "integrated",
    "optimized", "managed", "deployed", "analyzed", "improved", "automated",
    "trained", "tested", "processed", "configured"
]


def extract_text_from_pdf(file_path: Path) -> str:
    if PdfReader is None:
        raise RuntimeError("PyPDF2 is not installed. Run: pip install -r requirements.txt")

    reader = PdfReader(str(file_path))
    extracted_text = []
    for page in reader.pages:
        text = page.extract_text() or ""
        extracted_text.append(text)
    return "\n".join(extracted_text).strip()


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def find_skills(text: str) -> Dict[str, List[str]]:
    lower = text.lower()
    found = {}

    for category, skills in SKILL_KEYWORDS.items():
        matched = []
        for skill in skills:
            pattern = r"\b" + re.escape(skill.lower()) + r"\b"
            if re.search(pattern, lower):
                matched.append(skill)
        found[category] = sorted(set(matched))

    return found


def flatten_skills(skill_map: Dict[str, List[str]]) -> Set[str]:
    all_skills = set()
    for values in skill_map.values():
        all_skills.update(skill.lower() for skill in values)
    return all_skills


def check_sections(text: str) -> Dict[str, bool]:
    lower = text.lower()
    result = {}

    for section_name, keywords in IMPORTANT_SECTIONS.items():
        result[section_name] = any(keyword in lower for keyword in keywords)

    return result


def extract_keywords_from_job_description(job_description: str) -> Set[str]:
    if not job_description:
        return set()

    lower = job_description.lower()
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]{1,}", lower)

    stop_words = {
        "and", "or", "the", "with", "for", "from", "this", "that", "you",
        "your", "our", "are", "will", "have", "has", "to", "in", "on",
        "of", "a", "an", "is", "as", "be", "by", "we", "at", "it"
    }

    word_counts = Counter(word for word in words if word not in stop_words and len(word) > 2)
    common_words = {word for word, _ in word_counts.most_common(25)}

    skill_words = set()
    all_known_skills = [skill for skills in SKILL_KEYWORDS.values() for skill in skills]
    for skill in all_known_skills:
        if skill.lower() in lower:
            skill_words.add(skill.lower())

    return common_words.union(skill_words)


def keyword_match_score(resume_text: str, job_description: str) -> Dict:
    if not job_description:
        return {
            "score": None,
            "matched_keywords": [],
            "missing_keywords": [],
        }

    jd_keywords = extract_keywords_from_job_description(job_description)
    lower_resume = resume_text.lower()

    matched = sorted([kw for kw in jd_keywords if kw in lower_resume])
    missing = sorted([kw for kw in jd_keywords if kw not in lower_resume])

    score = int((len(matched) / max(len(jd_keywords), 1)) * 100)

    return {
        "score": score,
        "matched_keywords": matched[:30],
        "missing_keywords": missing[:30],
    }


def calculate_ats_score(
    text: str,
    found_skills: Dict[str, List[str]],
    sections: Dict[str, bool],
    jd_match: Dict
) -> int:
    score = 0

    # Section coverage: 30 points
    section_points = sum(1 for exists in sections.values() if exists)
    score += int((section_points / len(sections)) * 30)

    # Skill coverage: 25 points
    total_found_skills = len(flatten_skills(found_skills))
    score += min(25, total_found_skills * 2)

    # Action verbs: 15 points
    lower = text.lower()
    action_count = sum(1 for verb in ACTION_VERBS if verb in lower)
    score += min(15, action_count * 3)

    # Length and detail: 10 points
    word_count = len(text.split())
    if 250 <= word_count <= 900:
        score += 10
    elif 150 <= word_count < 250 or 900 < word_count <= 1200:
        score += 6
    elif word_count >= 100:
        score += 3

    # Job description match: 20 points
    if jd_match["score"] is not None:
        score += int(jd_match["score"] * 0.20)
    else:
        score += 12

    return min(100, score)


def generate_suggestions(
    text: str,
    found_skills: Dict[str, List[str]],
    sections: Dict[str, bool],
    jd_match: Dict,
    job_role: str
) -> List[str]:
    suggestions = []

    missing_sections = [name.title() for name, exists in sections.items() if not exists]
    if missing_sections:
        suggestions.append(
            "Add or clearly label these sections: " + ", ".join(missing_sections) + "."
        )

    total_skills = len(flatten_skills(found_skills))
    if total_skills < 8:
        suggestions.append(
            "Add more technical keywords in the Skills section, especially tools, frameworks, databases, and AI/ML libraries."
        )

    lower = text.lower()
    if not any(verb in lower for verb in ACTION_VERBS):
        suggestions.append(
            "Start project and experience bullets with action verbs like Developed, Built, Implemented, Integrated, or Optimized."
        )

    if not re.search(r"\d+%|\d+\+|\d+ users|\d+ videos|\d+ projects", lower):
        suggestions.append(
            "Add measurable impact wherever possible, such as accuracy, response time, number of users, number of projects, or percentage improvement."
        )

    if jd_match["score"] is not None and jd_match["missing_keywords"]:
        suggestions.append(
            "Add relevant missing job keywords if you honestly know them: "
            + ", ".join(jd_match["missing_keywords"][:8]) + "."
        )

    if job_role:
        suggestions.append(
            f"Customize the resume summary and project bullets toward the target role: {job_role}."
        )

    if len(text.split()) < 250:
        suggestions.append(
            "The resume content looks short. Add more detail to projects, experience, and technical skills."
        )

    if len(text.split()) > 1000:
        suggestions.append(
            "The resume may be too long. Keep the strongest projects and remove repeated or weak points."
        )

    if not suggestions:
        suggestions.append(
            "Your resume has a good structure. Focus on adding stronger metrics and matching keywords from each job description."
        )

    return suggestions[:8]


def generate_strengths(found_skills: Dict[str, List[str]], sections: Dict[str, bool]) -> List[str]:
    strengths = []

    if sections.get("projects"):
        strengths.append("Project section is present, which helps demonstrate practical implementation skills.")

    if sections.get("skills"):
        strengths.append("Technical skills section is present and improves ATS keyword visibility.")

    if found_skills.get("AI / ML"):
        strengths.append("AI/ML related skills were detected, which supports AI-focused job applications.")

    if found_skills.get("Web Development"):
        strengths.append("Web development skills were detected, showing ability to build usable applications.")

    if found_skills.get("Tools"):
        strengths.append("Development tools such as Git/GitHub/IDE tools were detected.")

    if not strengths:
        strengths.append("The resume contains analyzable content and can be improved with clearer section headings and technical keywords.")

    return strengths


def analyze_resume(resume_text: str, job_role: str = "", job_description: str = "") -> Dict:
    text = clean_text(resume_text)
    found_skills = find_skills(text)
    sections = check_sections(text)
    jd_match = keyword_match_score(text, job_description)
    ats_score = calculate_ats_score(text, found_skills, sections, jd_match)

    word_count = len(text.split())
    suggestions = generate_suggestions(text, found_skills, sections, jd_match, job_role)
    strengths = generate_strengths(found_skills, sections)

    missing_sections = [name.title() for name, exists in sections.items() if not exists]

    return {
        "ats_score": ats_score,
        "word_count": word_count,
        "detected_skills": found_skills,
        "sections_found": sections,
        "missing_sections": missing_sections,
        "job_match": jd_match,
        "strengths": strengths,
        "suggestions": suggestions,
        "quick_summary": build_quick_summary(ats_score, word_count, found_skills, missing_sections, job_role),
    }


def build_quick_summary(
    ats_score: int,
    word_count: int,
    found_skills: Dict[str, List[str]],
    missing_sections: List[str],
    job_role: str
) -> str:
    all_skills = sorted(flatten_skills(found_skills))
    top_skills = ", ".join(all_skills[:8]) if all_skills else "limited technical keywords"

    role_text = f" for the {job_role} role" if job_role else ""

    if ats_score >= 80:
        quality = "strong"
    elif ats_score >= 60:
        quality = "decent"
    else:
        quality = "needs improvement"

    missing_text = (
        " Missing sections include " + ", ".join(missing_sections) + "."
        if missing_sections else
        " Major resume sections are mostly present."
    )

    return (
        f"This resume has a {quality} ATS readiness score of {ats_score}/100{role_text}. "
        f"It contains around {word_count} words and highlights skills such as {top_skills}. "
        f"{missing_text}"
    )
