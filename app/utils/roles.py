from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from flask import jsonify

def role_required(allowed_roles):
    """Restrict access to users with specific roles."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user_role = claims.get("role")
            if user_role not in allowed_roles:
                return jsonify({
                    "error": f"Access denied. Required role: {allowed_roles}, your role: {user_role}"
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
