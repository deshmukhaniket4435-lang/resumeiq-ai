"""Authentication and User Profile REST API routes."""
import re
from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.models import User, Resume, ResumeAnalysis
from app.utils.auth_decorators import create_access_token, token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_CHECK = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if not EMAIL_CHECK.match(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = User(
        full_name=full_name,
        email=email,
        role="user",  # Always enforce standard user role on self-registration
        phone=(data.get("phone") or "").strip() or None,
        location=(data.get("location") or "").strip() or None,
        education_level=(data.get("education_level") or "").strip() or None,
        experience_years=float(data.get("experience_years") or 0.0),
        target_role=(data.get("target_role") or "").strip() or None,
        bio=(data.get("bio") or "").strip() or None,
    )
    user.interests = data.get("interests") or []
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    token = create_access_token(user)
    return jsonify({
        "message": "Registration successful.",
        "token": token,
        "user": user.to_dict(),
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401
    if not user.is_active:
        return jsonify({"error": "Your account has been deactivated. Contact administrator."}), 403

    token = create_access_token(user)
    return jsonify({
        "message": "Login successful.",
        "token": token,
        "user": user.to_dict(),
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@token_required
def logout():
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_me():
    user = g.current_user
    resumes_count = Resume.query.filter_by(user_id=user.id).count()
    analyses_count = ResumeAnalysis.query.filter_by(user_id=user.id).count()
    return jsonify({
        "user": user.to_dict(),
        "stats": {
            "resumes_count": resumes_count,
            "analyses_count": analyses_count,
        },
    }), 200


@auth_bp.route("/profile", methods=["PUT"])
@token_required
def update_profile():
    user = g.current_user
    data = request.get_json(silent=True) or {}

    if "full_name" in data:
        name = (data["full_name"] or "").strip()
        if len(name) < 2:
            return jsonify({"error": "Full name must be at least 2 characters."}), 400
        user.full_name = name

    if "phone" in data:
        user.phone = (data["phone"] or "").strip() or None
    if "location" in data:
        user.location = (data["location"] or "").strip() or None
    if "education_level" in data:
        user.education_level = (data["education_level"] or "").strip() or None
    if "experience_years" in data:
        try:
            exp = float(data["experience_years"])
            user.experience_years = max(0.0, min(exp, 50.0))
        except (ValueError, TypeError):
            return jsonify({"error": "Experience years must be a valid number."}), 400
    if "target_role" in data:
        user.target_role = (data["target_role"] or "").strip() or None
    if "interests" in data and isinstance(data["interests"], list):
        user.interests = [str(i).strip() for i in data["interests"] if str(i).strip()]
    if "bio" in data:
        user.bio = (data["bio"] or "").strip() or None

    # Optional password change
    if data.get("new_password"):
        current_pw = data.get("current_password") or ""
        new_pw = data.get("new_password") or ""
        if not user.check_password(current_pw):
            return jsonify({"error": "Current password is incorrect."}), 400
        if len(new_pw) < 6:
            return jsonify({"error": "New password must be at least 6 characters long."}), 400
        user.set_password(new_pw)

    db.session.commit()
    return jsonify({
        "message": "Profile updated successfully.",
        "user": user.to_dict(),
    }), 200
