from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# ------------------------------------------------------------------
# User (base authentication table)
# ------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'recruiter', 'candidate'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    candidate_profile = db.relationship('Candidate', backref='user', uselist=False, cascade='all, delete-orphan')
    recruiter_profile = db.relationship('Recruiter', backref='user', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


# ------------------------------------------------------------------
# Candidate profile
# ------------------------------------------------------------------
class Candidate(db.Model):
    __tablename__ = 'candidates'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(120), nullable=False, default='')
    phone = db.Column(db.String(20), default='')
    location = db.Column(db.String(120), default='')
    bio = db.Column(db.Text, default='')
    skills = db.Column(db.Text, default='')          # comma-separated
    experience_years = db.Column(db.Integer, default=0)
    education = db.Column(db.String(200), default='')
    linkedin = db.Column(db.String(200), default='')
    github = db.Column(db.String(200), default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    resumes = db.relationship('Resume', backref='candidate', lazy='dynamic', cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='candidate', lazy='dynamic', cascade='all, delete-orphan')

    def skills_list(self):
        """Return skills as a Python list."""
        if self.skills:
            return [s.strip() for s in self.skills.split(',') if s.strip()]
        return []

    def __repr__(self):
        return f'<Candidate {self.full_name}>'


# ------------------------------------------------------------------
# Recruiter profile
# ------------------------------------------------------------------
class Recruiter(db.Model):
    __tablename__ = 'recruiters'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(120), nullable=False, default='')
    company_name = db.Column(db.String(120), default='')
    company_website = db.Column(db.String(200), default='')
    phone = db.Column(db.String(20), default='')
    location = db.Column(db.String(120), default='')
    company_description = db.Column(db.Text, default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    jobs = db.relationship('Job', backref='recruiter', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Recruiter {self.full_name}>'


# ------------------------------------------------------------------
# Job posting
# ------------------------------------------------------------------
class Job(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('recruiters.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), default='Remote')
    job_type = db.Column(db.String(50), default='Full-time')   # Full-time, Part-time, Contract, Internship
    experience_required = db.Column(db.String(50), default='0-1 years')
    salary_range = db.Column(db.String(100), default='Negotiable')
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text, default='')
    skills_required = db.Column(db.Text, default='')           # comma-separated
    is_active = db.Column(db.Boolean, default=True)
    deadline = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applications = db.relationship('Application', backref='job', lazy='dynamic', cascade='all, delete-orphan')

    def skills_list(self):
        if self.skills_required:
            return [s.strip() for s in self.skills_required.split(',') if s.strip()]
        return []

    def application_count(self):
        return self.applications.count()

    def __repr__(self):
        return f'<Job {self.title}>'


# ------------------------------------------------------------------
# Resume
# ------------------------------------------------------------------
class Resume(db.Model):
    __tablename__ = 'resumes'

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    extracted_name = db.Column(db.String(120), default='')
    extracted_email = db.Column(db.String(120), default='')
    extracted_phone = db.Column(db.String(50), default='')
    extracted_skills = db.Column(db.Text, default='')
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_primary = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Resume {self.original_name}>'


# ------------------------------------------------------------------
# Application
# ------------------------------------------------------------------
class Application(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=True)
    cover_letter = db.Column(db.Text, default='')
    status = db.Column(db.String(30), default='pending')    # pending, reviewed, shortlisted, rejected
    match_score = db.Column(db.Float, default=0.0)
    matching_skills = db.Column(db.Text, default='')        # comma-separated
    missing_skills = db.Column(db.Text, default='')         # comma-separated
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    recruiter_notes = db.Column(db.Text, default='')

    # Relationship to the resume used
    resume = db.relationship('Resume', backref='applications')

    def __repr__(self):
        return f'<Application job={self.job_id} candidate={self.candidate_id}>'
