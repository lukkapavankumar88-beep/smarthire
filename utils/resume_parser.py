"""
Resume parsing utilities.
Extracts name, email, phone, and skills from uploaded PDF resumes.
Uses pdfplumber for text extraction with PyPDF2 as fallback.
"""

import re
import os
import pdfplumber
import PyPDF2


# Common tech/professional skills keyword list
SKILLS_KEYWORDS = [
    # Programming languages
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'php', 'swift',
    'kotlin', 'go', 'rust', 'scala', 'r', 'matlab', 'perl',
    # Web
    'html', 'css', 'react', 'angular', 'vue', 'node.js', 'nodejs', 'django', 'flask',
    'express', 'fastapi', 'spring', 'laravel', 'bootstrap', 'tailwind', 'jquery',
    # Databases
    'mysql', 'postgresql', 'sqlite', 'mongodb', 'redis', 'elasticsearch', 'oracle',
    'sql', 'nosql', 'dynamodb', 'firebase',
    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab',
    'ci/cd', 'terraform', 'ansible', 'linux', 'nginx', 'apache',
    # Data & AI
    'machine learning', 'deep learning', 'data science', 'pandas', 'numpy', 'tensorflow',
    'pytorch', 'scikit-learn', 'keras', 'nlp', 'computer vision', 'power bi', 'tableau',
    # Mobile
    'android', 'ios', 'react native', 'flutter', 'xamarin',
    # Other
    'rest api', 'graphql', 'microservices', 'agile', 'scrum', 'jira', 'excel',
    'selenium', 'junit', 'pytest', 'postman',
]


def extract_text_from_pdf(filepath):
    """Extract all text from a PDF file using pdfplumber, fallback to PyPDF2."""
    text = ''
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + '\n'
    except Exception:
        # Fallback to PyPDF2
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'
        except Exception:
            text = ''
    return text


def extract_email(text):
    """Extract the first email address found in the text."""
    pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else ''


def extract_phone(text):
    """Extract the first phone number found in the text."""
    patterns = [
        r'\+?[\d\s\-().]{10,15}',        # International / general
        r'\b\d{10}\b',                     # 10-digit
        r'\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b',  # 123-456-7890
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            phone = re.sub(r'[^\d+]', '', match.group(0))
            if len(phone) >= 10:
                return match.group(0).strip()
    return ''


def extract_name(text):
    """
    Attempt to extract the candidate's name from the first few lines.
    Heuristic: the first non-blank line that looks like a proper name.
    """
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:5]:
        # Skip lines that look like labels, emails, or phone numbers
        if '@' in line or re.search(r'\d{5,}', line):
            continue
        if re.search(r'(resume|curriculum|vitae|cv|profile|objective)', line, re.IGNORECASE):
            continue
        # A name is typically 2-4 words, all starting with a capital letter
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
            return line
    return ''


def extract_skills(text):
    """Extract skills from text by matching against the known skills list."""
    text_lower = text.lower()
    found = []
    for skill in SKILLS_KEYWORDS:
        # Use word boundaries for single-word skills, direct match for multi-word
        if ' ' in skill:
            if skill in text_lower:
                found.append(skill.title())
        else:
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                found.append(skill.upper() if len(skill) <= 4 else skill.title())
    return list(dict.fromkeys(found))  # deduplicate while preserving order


def parse_resume(filepath):
    """
    Full pipeline: extract text then extract all fields.
    Returns a dict with name, email, phone, skills, and raw_text.
    """
    text = extract_text_from_pdf(filepath)
    name = extract_name(text)
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text)

    return {
        'name': name,
        'email': email,
        'phone': phone,
        'skills': skills,
        'raw_text': text,
    }
