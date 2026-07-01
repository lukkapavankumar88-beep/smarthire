"""
Recruiter blueprint.
Handles: dashboard, job CRUD, applicant management, resume download.
"""

import os
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, session, current_app, send_from_directory, abort)
from models.models import db, User, Recruiter, Job, Application, Candidate, Resume
from utils.helpers import role_required, status_badge
from config import Config

recruiter_bp = Blueprint('recruiter', __name__, url_prefix='/recruiter')


def _get_recruiter():
    user = User.query.get(session['user_id'])
    return user.recruiter_profile if user else None


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
@recruiter_bp.route('/dashboard')
@role_required('recruiter')
def dashboard():
    recruiter = _get_recruiter()
    jobs = Job.query.filter_by(recruiter_id=recruiter.id).all()

    total_applicants  = sum(j.application_count() for j in jobs)
    active_jobs       = sum(1 for j in jobs if j.is_active)
    shortlisted_count = (
        Application.query
        .join(Job)
        .filter(Job.recruiter_id == recruiter.id, Application.status == 'shortlisted')
        .count()
    )

    stats = {
        'total_jobs':        len(jobs),
        'active_jobs':       active_jobs,
        'total_applicants':  total_applicants,
        'shortlisted':       shortlisted_count,
    }

    recent_applications = (
        Application.query
        .join(Job)
        .filter(Job.recruiter_id == recruiter.id)
        .order_by(Application.applied_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        'recruiter/dashboard.html',
        recruiter=recruiter,
        jobs=jobs[:5],
        stats=stats,
        recent_applications=recent_applications,
        status_badge=status_badge,
    )


# ------------------------------------------------------------------
# Profile
# ------------------------------------------------------------------
@recruiter_bp.route('/profile', methods=['GET', 'POST'])
@role_required('recruiter')
def profile():
    recruiter = _get_recruiter()
    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        recruiter.full_name           = request.form.get('full_name', '').strip()
        recruiter.company_name        = request.form.get('company_name', '').strip()
        recruiter.company_website     = request.form.get('company_website', '').strip()
        recruiter.phone               = request.form.get('phone', '').strip()
        recruiter.location            = request.form.get('location', '').strip()
        recruiter.company_description = request.form.get('company_description', '').strip()

        new_email = request.form.get('email', '').strip().lower()
        if new_email and new_email != user.email:
            if User.query.filter_by(email=new_email).first():
                flash('That email is already in use.', 'danger')
                return render_template('recruiter/profile.html', recruiter=recruiter, user=user)
            user.email = new_email
            session['email'] = new_email

        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('recruiter.profile'))

    return render_template('recruiter/profile.html', recruiter=recruiter, user=user)


# ------------------------------------------------------------------
# Job CRUD
# ------------------------------------------------------------------
@recruiter_bp.route('/jobs')
@role_required('recruiter')
def my_jobs():
    recruiter = _get_recruiter()
    page = request.args.get('page', 1, type=int)
    pagination = (
        Job.query.filter_by(recruiter_id=recruiter.id)
        .order_by(Job.created_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    return render_template('recruiter/my_jobs.html', pagination=pagination)


@recruiter_bp.route('/jobs/create', methods=['GET', 'POST'])
@role_required('recruiter')
def create_job():
    recruiter = _get_recruiter()

    if request.method == 'POST':
        title              = request.form.get('title', '').strip()
        location           = request.form.get('location', '').strip()
        job_type           = request.form.get('job_type', 'Full-time')
        experience_required= request.form.get('experience_required', '').strip()
        salary_range       = request.form.get('salary_range', '').strip()
        skills_required    = request.form.get('skills_required', '').strip()
        description        = request.form.get('description', '').strip()
        requirements       = request.form.get('requirements', '').strip()
        deadline_str       = request.form.get('deadline', '')

        if not title or not description:
            flash('Title and description are required.', 'danger')
            return render_template('recruiter/job_form.html', job=None, recruiter=recruiter)

        from datetime import datetime
        deadline = None
        if deadline_str:
            try:
                deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                pass

        job = Job(
            recruiter_id=recruiter.id,
            title=title,
            company=recruiter.company_name,
            location=location,
            job_type=job_type,
            experience_required=experience_required,
            salary_range=salary_range,
            skills_required=skills_required,
            description=description,
            requirements=requirements,
            deadline=deadline,
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('recruiter.my_jobs'))

    return render_template('recruiter/job_form.html', job=None, recruiter=recruiter)


@recruiter_bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@role_required('recruiter')
def edit_job(job_id):
    recruiter = _get_recruiter()
    job = Job.query.filter_by(id=job_id, recruiter_id=recruiter.id).first_or_404()

    if request.method == 'POST':
        job.title               = request.form.get('title', '').strip()
        job.location            = request.form.get('location', '').strip()
        job.job_type            = request.form.get('job_type', 'Full-time')
        job.experience_required = request.form.get('experience_required', '').strip()
        job.salary_range        = request.form.get('salary_range', '').strip()
        job.skills_required     = request.form.get('skills_required', '').strip()
        job.description         = request.form.get('description', '').strip()
        job.requirements        = request.form.get('requirements', '').strip()
        job.is_active           = 'is_active' in request.form

        deadline_str = request.form.get('deadline', '')
        if deadline_str:
            from datetime import datetime
            try:
                job.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                pass

        if not job.title or not job.description:
            flash('Title and description are required.', 'danger')
            return render_template('recruiter/job_form.html', job=job, recruiter=recruiter)

        db.session.commit()
        flash('Job updated!', 'success')
        return redirect(url_for('recruiter.my_jobs'))

    return render_template('recruiter/job_form.html', job=job, recruiter=recruiter)


@recruiter_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@role_required('recruiter')
def delete_job(job_id):
    recruiter = _get_recruiter()
    job = Job.query.filter_by(id=job_id, recruiter_id=recruiter.id).first_or_404()
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.', 'info')
    return redirect(url_for('recruiter.my_jobs'))


@recruiter_bp.route('/jobs/<int:job_id>/toggle', methods=['POST'])
@role_required('recruiter')
def toggle_job(job_id):
    recruiter = _get_recruiter()
    job = Job.query.filter_by(id=job_id, recruiter_id=recruiter.id).first_or_404()
    job.is_active = not job.is_active
    db.session.commit()
    status = 'activated' if job.is_active else 'deactivated'
    flash(f'Job {status}.', 'info')
    return redirect(url_for('recruiter.my_jobs'))


# ------------------------------------------------------------------
# Applicant management
# ------------------------------------------------------------------
@recruiter_bp.route('/jobs/<int:job_id>/applicants')
@role_required('recruiter')
def view_applicants(job_id):
    recruiter = _get_recruiter()
    job = Job.query.filter_by(id=job_id, recruiter_id=recruiter.id).first_or_404()

    status_filter = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)

    query = Application.query.filter_by(job_id=job_id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    pagination = (
        query.order_by(Application.match_score.desc())
        .paginate(page=page, per_page=Config.APPLICANTS_PER_PAGE, error_out=False)
    )

    return render_template(
        'recruiter/applicants.html',
        job=job,
        pagination=pagination,
        status_filter=status_filter,
        status_badge=status_badge,
    )


@recruiter_bp.route('/applications/<int:app_id>/update-status', methods=['POST'])
@role_required('recruiter')
def update_application_status(app_id):
    recruiter = _get_recruiter()
    application = Application.query.get_or_404(app_id)

    # Verify ownership
    if application.job.recruiter_id != recruiter.id:
        abort(403)

    new_status = request.form.get('status', '')
    notes      = request.form.get('recruiter_notes', '')

    if new_status in ('pending', 'reviewed', 'shortlisted', 'rejected'):
        application.status = new_status
        application.recruiter_notes = notes
        db.session.commit()
        flash(f'Application status updated to "{new_status}".', 'success')

    return redirect(url_for('recruiter.view_applicants', job_id=application.job_id))


@recruiter_bp.route('/applications/<int:app_id>/view')
@role_required('recruiter')
def view_application(app_id):
    recruiter = _get_recruiter()
    application = Application.query.get_or_404(app_id)

    if application.job.recruiter_id != recruiter.id:
        abort(403)

    from utils.match_score import score_label
    label, colour = score_label(application.match_score)

    return render_template(
        'recruiter/application_detail.html',
        application=application,
        label=label,
        colour=colour,
        status_badge=status_badge,
    )


# ------------------------------------------------------------------
# Resume download
# ------------------------------------------------------------------
@recruiter_bp.route('/resume/download/<int:resume_id>')
@role_required('recruiter')
def download_resume(resume_id):
    recruiter = _get_recruiter()
    resume = Resume.query.get_or_404(resume_id)

    # Verify that the recruiter has an application for this resume's candidate
    app = (
        Application.query
        .join(Job)
        .filter(
            Application.candidate_id == resume.candidate_id,
            Job.recruiter_id == recruiter.id,
        )
        .first()
    )
    if not app:
        abort(403)

    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(
        upload_folder,
        resume.filename,
        as_attachment=True,
        download_name=resume.original_name,
    )
