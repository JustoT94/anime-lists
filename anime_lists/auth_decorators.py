from functools import wraps
from flask import request, jsonify, g, current_app
import jwt
from jwt import InvalidTokenError

def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"code": "TOKEN_REQUIRED", "message": "Token is required"}), 401

        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "code": "INVALID_AUTH_HEADER",
                "message": "Authorization header must be in the format: Bearer <token>"
            }), 401

        token = parts[1]

        try:
            jwt_secret = current_app.config.get("JWT_SECRET")
            payload = jwt.decode(token, jwt_secret, algorithms=["HS256"])

            g.current_user_id = int(payload["sub"])
        except jwt.ExpiredSignatureError:
            return jsonify({
                "code": "TOKEN_EXPIRED",
                "message": "Token has expired"
            }), 401
        except (InvalidTokenError, KeyError, ValueError):
            return jsonify({"code": "INVALID_TOKEN", "message": "Invalid token"}), 401

        return fn(*args, **kwargs)
    return wrapper