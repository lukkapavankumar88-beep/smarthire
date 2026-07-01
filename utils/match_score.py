"""
Resume-to-Job match score calculator.
Uses keyword matching against the job's required skills list.
Returns a match percentage, matching skills, and missing skills.
"""

import re


def normalize(text):
    """Lowercase and strip punctuation for comparison."""
    return re.sub(r'[^a-z0-9\s]', '', text.lower())


def compute_match(resume_text, job_skills_list, resume_skills_list=None):
    """
    Compare resume content against a job's required skills.

    Parameters
    ----------
    resume_text : str
        Raw text extracted from the resume PDF.
    job_skills_list : list[str]
        Skills extracted from the job posting (comma-split).
    resume_skills_list : list[str] or None
        Pre-extracted skills from the resume (if available).

    Returns
    -------
    dict with keys:
        score          : float  (0-100)
        matching_skills: list[str]
        missing_skills : list[str]
    """
    if not job_skills_list:
        return {'score': 0.0, 'matching_skills': [], 'missing_skills': []}

    resume_text_norm = normalize(resume_text)

    # Build a combined set of candidate skills from pre-extracted + raw text scan
    candidate_skill_tokens = set()
    if resume_skills_list:
        for s in resume_skills_list:
            candidate_skill_tokens.add(normalize(s))

    matching = []
    missing = []

    for skill in job_skills_list:
        skill_norm = normalize(skill)
        # Match if skill appears as a word/phrase in the resume text
        pattern = r'\b' + re.escape(skill_norm) + r'\b'
        if re.search(pattern, resume_text_norm) or skill_norm in candidate_skill_tokens:
            matching.append(skill.strip())
        else:
            missing.append(skill.strip())

    total = len(job_skills_list)
    score = round((len(matching) / total) * 100, 1) if total > 0 else 0.0

    return {
        'score': score,
        'matching_skills': matching,
        'missing_skills': missing,
    }


def score_label(score):
    """Return a human-readable label for a match score."""
    if score >= 80:
        return ('Excellent Match', 'success')
    elif score >= 60:
        return ('Good Match', 'info')
    elif score >= 40:
        return ('Fair Match', 'warning')
    else:
        return ('Low Match', 'danger')
