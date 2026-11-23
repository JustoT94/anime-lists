from flask import Blueprint, jsonify, current_app, request, g
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
from extensions import db
from .models import User
from .auth_decorators import token_required
import jwt

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    cfg = current_app.config
    return jsonify(
        {
            "message": "Anime Lists API is running!",
            "env": cfg.get("ENV"),
            "db_uri": cfg.get("SQLALCHEMY_DATABASE_URI"),
            "jwt_secret_length": len(cfg.get("JWT_SECRET", "")),
        }
    )

@main_bp.route("/health")
def health_check():
    return jsonify({"status": "ok"}), 200

@main_bp.route("/register", methods=["POST"])
def register_user():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email:
        return jsonify({
            "code": "EMAIL_REQUIRED", 
            "message": "Email is required"
            }), 400
    if not password:
        return jsonify({
            "code": "PASSWORD_REQUIRED", 
            "message": "Password is required"
            }), 400
    if len(password) < 8:
        return jsonify({
            "code": "PASSWORD_TOO_SHORT", 
            "message": "Password must be at least 8 characters long"
            }), 400
        
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({
            "code": "EMAIL_ALREADY_IN_USE", 
            "message": "Email already exists"
            }), 409
        
    hashed_password = generate_password_hash(password, method="pbkdf2:sha256")
    new_user = User(email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        "id": new_user.id,
        "email": new_user.email,
        "created_at": new_user.created_at.isoformat() if new_user.created_at else None
    }), 201

@main_bp.route("/login", methods=["POST"])
def login_user():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email:
        return jsonify({
            "code": "EMAIL_REQUIRED",
            "message": "Email is required"
        }), 400
    if not password:
        return jsonify({
            "code": "PASSWORD_REQUIRED",
            "message": "Password is required"
        }), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "code": "INVALID_CREDENTIALS",
            "message": "Invalid email or password"
        }), 401

    jwt_secret = current_app.config.get("JWT_SECRET")

    # Expire in 60 seconds for testing
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=60)

    payload = {
        "sub": str(user.id),
        "role": getattr(user, "role", "user"),
        "exp": int(expires_at.timestamp()),
    }

    token = jwt.encode(payload, jwt_secret, algorithm="HS256")

    return jsonify({
        "id": user.id,
        "email": user.email,
        "token": token,
        "message": "Login successful"
    }), 200

@main_bp.route("/protected-test", methods=["GET"])
@token_required
def protected_test():
    return jsonify({
        "message": "This is a protected endpoint!",
        "user_id": g.current_user_id
    }), 200

@main_bp.route("/profile", methods=["GET"])
@token_required
def get_profile():
    user = User.query.get(g.current_user_id)
    if not user:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User not found"
        }), 404

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }), 200

@main_bp.route("/profile", methods=["PATCH"])
@token_required
def update_profile():
    user = User.query.get(g.current_user_id)
    if not user:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User not found"
        }), 404

    data = request.get_json() or {}
    allowed_fields = {"email"}
    updates = {key: data[key] for key in allowed_fields if key in data}

    if not updates:
        return jsonify({
            "code": "NO_UPDATABLE_FIELDS",
            "message": "Provide at least one allowed field to update (email)"
        }), 400

    if "email" in updates:
        new_email = updates["email"]
        if not isinstance(new_email, str) or not new_email.strip():
            return jsonify({
                "code": "INVALID_EMAIL",
                "message": "Email must be a non-empty string"
            }), 400

        new_email = new_email.strip()
        existing_user = User.query.filter(
            User.email == new_email,
            User.id != user.id
        ).first()
        if existing_user:
            return jsonify({
                "code": "EMAIL_ALREADY_IN_USE",
                "message": "Email already exists"
            }), 409

        user.email = new_email

    db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }), 200

@main_bp.route("/admin/ping", methods=["GET"])
@token_required
def admin_ping():
    user = User.query.get(g.current_user_id)
    if not user:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User not found"
        }), 404

    if getattr(user, "role", "user") != "admin":
        return jsonify({
            "code": "FORBIDDEN",
            "message": "Admin access required"
        }), 403

    return jsonify({"message": "admin access ok"}), 200
