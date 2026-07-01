"""
SmartHire – Recruitment Management System
Main application entry point.

Run with: python app.py
"""

import os
from flask import Flask, render_template, session
from config import Config
from models.models import db


def create_app():
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure required folders exist
    os.makedirs(os.path.join(app.root_path, 'database'), exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # ------------------------------------------------------------
    # Register Blueprints
    # ------------------------------------------------------------
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.candidate import candidate_bp
    from routes.recruiter import recruiter_bp
    from routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(candidate_bp)
    app.register_blueprint(recruiter_bp)
    app.register_blueprint(admin_bp)

    # ------------------------------------------------------------
    # Error Handlers
    # ------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    # ------------------------------------------------------------
    # Context processor — make `session` available everywhere
    # (Flask already exposes `session` in Jinja, this is explicit
    #  for clarity and to keep template code simple)
    # ------------------------------------------------------------
    @app.context_processor
    def inject_session():
        return dict(session=session)

    # ------------------------------------------------------------
    # Database setup + sample data seeding
    # ------------------------------------------------------------
    with app.app_context():
        db.create_all()
        from utils.seed_data import seed_database
        seed_database()

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
