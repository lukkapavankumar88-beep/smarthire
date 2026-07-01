"""
Authentication blueprint.
Handles: register (candidate/recruiter), login (all roles), logout.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from models.models import db, User, Candidate, Recruiter

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        username    = request.form.get('username', '').strip()
        email       = request.form.get('email', '').strip().lower()
        password    = request.form.get('password', '')
        confirm_pw  = request.form.get('confirm_password', '')
        role        = request.form.get('role', 'candidate')
        full_name   = request.form.get('full_name', '').strip()

        # --- Validation ---
        if not all([username, email, password, confirm_pw, full_name]):
            flash('All fields are required.', 'danger')
            return render_template('auth/register.html')

        if password != confirm_pw:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/register.html')

        if role not in ('candidate', 'recruiter'):
            flash('Invalid role selection.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken. Please choose another.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
            return render_template('auth/register.html')

        # --- Create user ---
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # get user.id

        if role == 'candidate':
            profile = Candidate(user_id=user.id, full_name=full_name)
            db.session.add(profile)
        else:
            company = request.form.get('company_name', '').strip()
            profile = Recruiter(user_id=user.id, full_name=full_name, company_name=company)
            db.session.add(profile)

        db.session.commit()
        flash('Account created! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return _redirect_dashboard(session['role'])

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Incorrect email or password.', 'danger')
            return render_template('auth/login.html')

        if not user.is_active:
            flash('Your account has been deactivated. Please contact admin.', 'warning')
            return render_template('auth/login.html')

        # Store session info
        session.permanent = True
        session['user_id']  = user.id
        session['username'] = user.username
        session['role']     = user.role
        session['email']    = user.email

        flash(f'Welcome back, {user.username}!', 'success')
        return _redirect_dashboard(user.role)

    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


def _redirect_dashboard(role):
    if role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif role == 'recruiter':
        return redirect(url_for('recruiter.dashboard'))
    else:
        return redirect(url_for('candidate.dashboard'))
