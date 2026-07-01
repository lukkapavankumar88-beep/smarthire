"""
General helper utilities for SmartHire.
"""

import os
import uuid
from functools import wraps
from flask import session, redirect, url_for, flash, abort
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    """Check if the uploaded file has a PDF extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_resume(file, upload_folder):
    """
    Save an uploaded resume PDF to the upload folder with a unique filename.
    Returns (unique_filename, original_filename) tuple.
    """
    original_name = secure_filename(file.filename)
    ext = original_name.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_folder, unique_name)
    file.save(filepath)
    return unique_name, original_name


def role_required(*roles):
    """
    Decorator that restricts access to users whose role is in the given list.
    Redirects to login if not authenticated; returns 403 if wrong role.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if session.get('role') not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def status_badge(status):
    """Return Bootstrap badge colour class for an application status."""
    mapping = {
        'pending':     'secondary',
        'reviewed':    'info',
        'shortlisted': 'success',
        'rejected':    'danger',
    }
    return mapping.get(status, 'secondary')


def paginate_query(query, page, per_page):
    """Return a Flask-SQLAlchemy pagination object."""
    return query.paginate(page=page, per_page=per_page, error_out=False)
