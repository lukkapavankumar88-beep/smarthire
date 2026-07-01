"""
Main (public) blueprint.
Handles: home page, public job listings, job detail view.
"""

from flask import Blueprint, render_template, request, session
from models.models import Job, Recruiter
from config import Config

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    # Latest 6 active jobs for the landing page
    featured_jobs = (
        Job.query.filter_by(is_active=True)
        .order_by(Job.created_at.desc())
        .limit(6)
        .all()
    )
    total_jobs        = Job.query.filter_by(is_active=True).count()
    total_companies   = Recruiter.query.count()
    return render_template(
        'main/index.html',
        featured_jobs=featured_jobs,
        total_jobs=total_jobs,
        total_companies=total_companies,
    )


@main_bp.route('/jobs')
def jobs():
    page      = request.args.get('page', 1, type=int)
    search    = request.args.get('search', '').strip()
    location  = request.args.get('location', '').strip()
    job_type  = request.args.get('job_type', '').strip()

    query = Job.query.filter_by(is_active=True)

    if search:
        like = f'%{search}%'
        query = query.filter(
            Job.title.ilike(like) |
            Job.company.ilike(like) |
            Job.skills_required.ilike(like) |
            Job.description.ilike(like)
        )

    if location:
        query = query.filter(Job.location.ilike(f'%{location}%'))

    if job_type:
        query = query.filter_by(job_type=job_type)

    pagination = query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=Config.JOBS_PER_PAGE, error_out=False
    )

    return render_template(
        'main/jobs.html',
        jobs=pagination.items,
        pagination=pagination,
        search=search,
        location=location,
        job_type=job_type,
    )


@main_bp.route('/jobs/<int:job_id>')
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)

    # Check if the current candidate already applied
    already_applied = False
    if session.get('role') == 'candidate':
        from models.models import Application, Candidate, User
        user = User.query.get(session['user_id'])
        if user and user.candidate_profile:
            already_applied = Application.query.filter_by(
                job_id=job_id,
                candidate_id=user.candidate_profile.id
            ).first() is not None

    return render_template('main/job_detail.html', job=job, already_applied=already_applied)
