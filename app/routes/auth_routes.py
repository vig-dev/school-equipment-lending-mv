from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from app.schemas.user_schema import UserSchema
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from datetime import timedelta
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint("auth", __name__)
user_schema = UserSchema()
users_schema = UserSchema(many=True)


# ---------------- REGISTER ----------------
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data or not all(k in data for k in ("name", "email", "password")):
        return jsonify({"error": "Name, email, and password are required"}), 400

    try:
        new_user = User(
            name=data["name"],
            email=data["email"],
            role=data.get("role", "student")
        )
        new_user.set_password(data["password"])

        db.session.add(new_user)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email already registered"}), 400

    return jsonify({
        "message": "User registered successfully",
        "user": user_schema.dump(new_user)
    }), 201


# ---------------- LOGIN ----------------
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data or not all(k in data for k in ("email", "password")):
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=data["email"]).first()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"name": user.name, "role": user.role},
        expires_delta=timedelta(hours=4)
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": user_schema.dump(user)
    }), 200


# ---------------- PROFILE (Protected Example) ----------------
@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return jsonify(user_schema.dump(user)), 200
