"""
Admin blueprint.
Handles: dashboard, user management, job management, statistics.
"""

from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, session, jsonify)
from models.models import db, User, Candidate, Recruiter, Job, Application
from utils.helpers import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
@admin_bp.route('/dashboard')
@role_required('admin')
def dashboard():
    stats = {
        'total_users':        User.query.count(),
        'total_candidates':   Candidate.query.count(),
        'total_recruiters':   Recruiter.query.count(),
        'total_jobs':         Job.query.count(),
        'active_jobs':        Job.query.filter_by(is_active=True).count(),
        'total_applications': Application.query.count(),
        'shortlisted':        Application.query.filter_by(status='shortlisted').count(),
        'rejected':           Application.query.filter_by(status='rejected').count(),
    }

    # Monthly application counts for the chart (last 6 months)
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta

    monthly_data = []
    for i in range(5, -1, -1):
        d = datetime.utcnow() - timedelta(days=30 * i)
        count = Application.query.filter(
            extract('month', Application.applied_at) == d.month,
            extract('year',  Application.applied_at) == d.year,
        ).count()
        monthly_data.append({'month': d.strftime('%b %Y'), 'count': count})

    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_jobs  = Job.query.order_by(Job.created_at.desc()).limit(5).all()

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        monthly_data=monthly_data,
        recent_users=recent_users,
        recent_jobs=recent_jobs,
    )


# ------------------------------------------------------------------
# User management
# ------------------------------------------------------------------
@admin_bp.route('/users')
@role_required('admin')
def manage_users():
    role_filter = request.args.get('role', '')
    search      = request.args.get('search', '').strip()
    page        = request.args.get('page', 1, type=int)

    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        query = query.filter(
            User.username.ilike(f'%{search}%') |
            User.email.ilike(f'%{search}%')
        )

    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template(
        'admin/users.html',
        pagination=pagination,
        role_filter=role_filter,
        search=search,
    )


@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@role_required('admin')
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot deactivate an admin account.', 'danger')
    else:
        user.is_active = not user.is_active
        db.session.commit()
        state = 'activated' if user.is_active else 'deactivated'
        flash(f'User {user.username} has been {state}.', 'info')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@role_required('admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete an admin account.', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted.', 'info')
    return redirect(url_for('admin.manage_users'))


# ------------------------------------------------------------------
# Job management
# ------------------------------------------------------------------
@admin_bp.route('/jobs')
@role_required('admin')
def manage_jobs():
    search = request.args.get('search', '').strip()
    page   = request.args.get('page', 1, type=int)

    query = Job.query
    if search:
        query = query.filter(
            Job.title.ilike(f'%{search}%') |
            Job.company.ilike(f'%{search}%')
        )

    pagination = query.order_by(Job.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/jobs.html', pagination=pagination, search=search)


@admin_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@role_required('admin')
def delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.', 'info')
    return redirect(url_for('admin.manage_jobs'))


@admin_bp.route('/jobs/<int:job_id>/toggle', methods=['POST'])
@role_required('admin')
def toggle_job(job_id):
    job = Job.query.get_or_404(job_id)
    job.is_active = not job.is_active
    db.session.commit()
    flash(f'Job {"activated" if job.is_active else "deactivated"}.', 'info')
    return redirect(url_for('admin.manage_jobs'))


# ------------------------------------------------------------------
# Statistics (AJAX endpoint for Chart.js)
# ------------------------------------------------------------------
@admin_bp.route('/stats/json')
@role_required('admin')
def stats_json():
    from sqlalchemy import func

    # Application status breakdown
    status_data = db.session.query(
        Application.status, func.count(Application.id)
    ).group_by(Application.status).all()

    # Job type breakdown
    job_type_data = db.session.query(
        Job.job_type, func.count(Job.id)
    ).group_by(Job.job_type).all()

    return jsonify({
        'application_status': {s: c for s, c in status_data},
        'job_types':          {t: c for t, c in job_type_data},
    })
