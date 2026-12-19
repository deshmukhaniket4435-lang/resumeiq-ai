"""Flask Application Factory."""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from app.config import Config
from app.extensions import db


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable SQLite foreign key constraints on every connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_app(config_class=Config, seed: bool = True) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["DB_DIR"], exist_ok=True)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=False,
    )

    db.init_app(app)

    from app.routes.auth import auth_bp
    from app.routes.resumes import resumes_bp
    from app.routes.jobs import jobs_bp
    from app.routes.courses import courses_bp
    from app.routes.placement import placement_bp
    from app.routes.tpo import tpo_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(resumes_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(placement_bp)
    app.register_blueprint(tpo_bp)
    app.register_blueprint(admin_bp)

    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok", "service": "ResumeIQ API"}), 200

    @app.errorhandler(413)
    def file_too_large(_err):
        max_mb = app.config.get("MAX_UPLOAD_SIZE_MB", 5)
        return jsonify({"error": f"Uploaded file exceeds the {max_mb} MB size limit."}), 413

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Requested API endpoint was not found."}), 404

    with app.app_context():
        from app import models as _models  # noqa: F401
        db.create_all()
        _ensure_sqlite_columns()
        if seed:
            from app.services.seed_data import seed_database
            seed_database(app)

    return app


def _ensure_sqlite_columns():
    """Safely add newly introduced columns when upgrading an existing SQLite database."""
    if db.engine.dialect.name != "sqlite":
        return
    migrations = [
        ("jobs", "source", "ALTER TABLE jobs ADD COLUMN source VARCHAR(50) NOT NULL DEFAULT 'sample'"),
        ("job_recommendations", "education_match_score", "ALTER TABLE job_recommendations ADD COLUMN education_match_score FLOAT NOT NULL DEFAULT 0.6"),
        ("job_recommendations", "experience_match_score", "ALTER TABLE job_recommendations ADD COLUMN experience_match_score FLOAT NOT NULL DEFAULT 0.8"),
    ]
    with db.engine.begin() as conn:
        for table, col, ddl in migrations:
            existing = {row[1] for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()}
            if existing and col not in existing:
                conn.execute(text(ddl))
