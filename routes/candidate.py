"""
Candidate blueprint.
Handles: dashboard, profile edit, resume upload, job application, status tracking.
"""

import os
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, session, current_app, send_from_directory)
from models.models import db, User, Candidate, Resume, Job, Application
from utils.helpers import role_required, allowed_file, save_resume, status_badge
from utils.resume_parser import parse_resume
from utils.match_score import compute_match, score_label

candidate_bp = Blueprint('candidate', __name__, url_prefix='/candidate')


def _get_candidate():
    """Helper: return the Candidate profile for the logged-in user."""
    user = User.query.get(session['user_id'])
    return user.candidate_profile if user else None


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
@candidate_bp.route('/dashboard')
@role_required('candidate')
def dashboard():
    candidate = _get_candidate()
    apps = Application.query.filter_by(candidate_id=candidate.id).all()

    stats = {
        'total':       len(apps),
        'pending':     sum(1 for a in apps if a.status == 'pending'),
        'reviewed':    sum(1 for a in apps if a.status == 'reviewed'),
        'shortlisted': sum(1 for a in apps if a.status == 'shortlisted'),
        'rejected':    sum(1 for a in apps if a.status == 'rejected'),
    }

    recent_apps = (
        Application.query.filter_by(candidate_id=candidate.id)
        .order_by(Application.applied_at.desc())
        .limit(5)
        .all()
    )

    primary_resume = Resume.query.filter_by(
        candidate_id=candidate.id, is_primary=True
    ).first()

    return render_template(
        'candidate/dashboard.html',
        candidate=candidate,
        stats=stats,
        recent_apps=recent_apps,
        primary_resume=primary_resume,
        status_badge=status_badge,
    )


# ------------------------------------------------------------------
# Profile
# ------------------------------------------------------------------
@candidate_bp.route('/profile', methods=['GET', 'POST'])
@role_required('candidate')
def profile():
    candidate = _get_candidate()
    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        candidate.full_name        = request.form.get('full_name', '').strip()
        candidate.phone            = request.form.get('phone', '').strip()
        candidate.location         = request.form.get('location', '').strip()
        candidate.bio              = request.form.get('bio', '').strip()
        candidate.skills           = request.form.get('skills', '').strip()
        candidate.experience_years = int(request.form.get('experience_years', 0) or 0)
        candidate.education        = request.form.get('education', '').strip()
        candidate.linkedin         = request.form.get('linkedin', '').strip()
        candidate.github           = request.form.get('github', '').strip()

        # Allow email update
        new_email = request.form.get('email', '').strip().lower()
        if new_email and new_email != user.email:
            if User.query.filter_by(email=new_email).first():
                flash('That email is already used by another account.', 'danger')
                return render_template('candidate/profile.html', candidate=candidate, user=user)
            user.email = new_email
            session['email'] = new_email

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('candidate.profile'))

    return render_template('candidate/profile.html', candidate=candidate, user=user)


# ------------------------------------------------------------------
# Resume management
# ------------------------------------------------------------------
@candidate_bp.route('/resume/upload', methods=['GET', 'POST'])
@role_required('candidate')
def upload_resume():
    candidate = _get_candidate()

    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('No file selected.', 'danger')
            return redirect(request.url)

        file = request.files['resume']
        if file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash('Only PDF files are allowed.', 'danger')
            return redirect(request.url)

        # Save file
        upload_folder = current_app.config['UPLOAD_FOLDER']
        unique_name, original_name = save_resume(file, upload_folder)

        # Parse the PDF
        filepath = os.path.join(upload_folder, unique_name)
        parsed   = parse_resume(filepath)

        # If this is the first resume, make it primary
        is_first = Resume.query.filter_by(candidate_id=candidate.id).count() == 0

        resume = Resume(
            candidate_id=candidate.id,
            filename=unique_name,
            original_name=original_name,
            extracted_name=parsed['name'],
            extracted_email=parsed['email'],
            extracted_phone=parsed['phone'],
            extracted_skills=', '.join(parsed['skills']),
            is_primary=is_first,
        )
        db.session.add(resume)
        db.session.commit()

        flash('Resume uploaded and parsed successfully!', 'success')
        return redirect(url_for('candidate.view_resume', resume_id=resume.id))

    resumes = Resume.query.filter_by(candidate_id=candidate.id).order_by(Resume.uploaded_at.desc()).all()
    return render_template('candidate/upload_resume.html', candidate=candidate, resumes=resumes)


@candidate_bp.route('/resume/<int:resume_id>')
@role_required('candidate')
def view_resume(resume_id):
    candidate = _get_candidate()
    resume = Resume.query.filter_by(id=resume_id, candidate_id=candidate.id).first_or_404()
    return render_template('candidate/view_resume.html', resume=resume)


@candidate_bp.route('/resume/<int:resume_id>/set-primary')
@role_required('candidate')
def set_primary_resume(resume_id):
    candidate = _get_candidate()
    # Unset all
    Resume.query.filter_by(candidate_id=candidate.id).update({'is_primary': False})
    # Set new primary
    resume = Resume.query.filter_by(id=resume_id, candidate_id=candidate.id).first_or_404()
    resume.is_primary = True
    db.session.commit()
    flash('Primary resume updated.', 'success')
    return redirect(url_for('candidate.upload_resume'))


@candidate_bp.route('/resume/<int:resume_id>/delete', methods=['POST'])
@role_required('candidate')
def delete_resume(resume_id):
    candidate = _get_candidate()
    resume = Resume.query.filter_by(id=resume_id, candidate_id=candidate.id).first_or_404()

    # Remove file from disk
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], resume.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    db.session.delete(resume)
    db.session.commit()
    flash('Resume deleted.', 'info')
    return redirect(url_for('candidate.upload_resume'))


# ------------------------------------------------------------------
# Job Applications
# ------------------------------------------------------------------
@candidate_bp.route('/apply/<int:job_id>', methods=['GET', 'POST'])
@role_required('candidate')
def apply_job(job_id):
    candidate = _get_candidate()
    job = Job.query.filter_by(id=job_id, is_active=True).first_or_404()

    # Prevent duplicate applications
    existing = Application.query.filter_by(job_id=job_id, candidate_id=candidate.id).first()
    if existing:
        flash('You have already applied for this job.', 'warning')
        return redirect(url_for('candidate.my_applications'))

    resumes = Resume.query.filter_by(candidate_id=candidate.id).order_by(Resume.uploaded_at.desc()).all()

    if request.method == 'POST':
        resume_id    = request.form.get('resume_id', type=int)
        cover_letter = request.form.get('cover_letter', '').strip()

        selected_resume = None
        resume_text     = candidate.skills or ''

        if resume_id:
            selected_resume = Resume.query.filter_by(id=resume_id, candidate_id=candidate.id).first()
            if selected_resume:
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], selected_resume.filename)
                if os.path.exists(filepath):
                    from utils.resume_parser import extract_text_from_pdf
                    resume_text = extract_text_from_pdf(filepath)

        # Compute match score
        job_skills = job.skills_list()
        match_data = compute_match(resume_text, job_skills, candidate.skills_list())

        application = Application(
            job_id=job_id,
            candidate_id=candidate.id,
            resume_id=resume_id,
            cover_letter=cover_letter,
            match_score=match_data['score'],
            matching_skills=', '.join(match_data['matching_skills']),
            missing_skills=', '.join(match_data['missing_skills']),
        )
        db.session.add(application)
        db.session.commit()

        flash(f'Application submitted! Your match score is {match_data["score"]}%.', 'success')
        return redirect(url_for('candidate.my_applications'))

    # Pre-compute a quick score for display on the apply page
    job_skills  = job.skills_list()
    quick_match = compute_match(candidate.skills or '', job_skills, candidate.skills_list())
    label, colour = score_label(quick_match['score'])

    return render_template(
        'candidate/apply_job.html',
        job=job,
        candidate=candidate,
        resumes=resumes,
        quick_match=quick_match,
        label=label,
        colour=colour,
    )


@candidate_bp.route('/applications')
@role_required('candidate')
def my_applications():
    candidate = _get_candidate()
    page = request.args.get('page', 1, type=int)
    pagination = (
        Application.query
        .filter_by(candidate_id=candidate.id)
        .order_by(Application.applied_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    return render_template(
        'candidate/my_applications.html',
        pagination=pagination,
        status_badge=status_badge,
    )


@candidate_bp.route('/applications/<int:app_id>')
@role_required('candidate')
def application_detail(app_id):
    candidate = _get_candidate()
    application = Application.query.filter_by(id=app_id, candidate_id=candidate.id).first_or_404()
    label, colour = score_label(application.match_score)
    return render_template(
        'candidate/application_detail.html',
        application=application,
        label=label,
        colour=colour,
        status_badge=status_badge,
    )
