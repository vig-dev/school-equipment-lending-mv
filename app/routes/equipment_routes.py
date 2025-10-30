from flask import Blueprint, request, jsonify
from app import db
from app.models.equipment import Equipment
from app.schemas.equipment_schema import EquipmentSchema
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

equipment_bp = Blueprint("equipment", __name__)
equipment_schema = EquipmentSchema()
equipment_list_schema = EquipmentSchema(many=True)


# ------------------- CREATE -------------------
@equipment_bp.route("/", methods=["POST"])
@jwt_required()
def add_equipment():
    user_id = int(get_jwt_identity())  # current user ID
    claims = get_jwt()
    user_role = claims.get("role")

    # Only Admins and Teachers allowed to add
    if user_role not in ["admin", "teacher"]:
        return jsonify({"error": "Unauthorized. Only admins or teachers can add equipment."}), 403

    data = request.get_json()

    if not data or not all(k in data for k in ("name", "category", "quantity_total")):
        return jsonify({"error": "Missing required fields"}), 400

    new_item = Equipment(
        name=data["name"],
        category=data["category"],
        quantity_total=data["quantity_total"],
        quantity_available=data.get("quantity_available", data["quantity_total"]),
        condition_status=data.get("condition_status", "Good"),
        location=data.get("location"),
        added_by=user_id,
        photo_url=data.get("photo_url")
    )

    db.session.add(new_item)
    db.session.commit()

    return jsonify({
        "message": "Equipment added successfully",
        "equipment": equipment_schema.dump(new_item)
    }), 201


# ------------------- READ (All) -------------------
@equipment_bp.route("/", methods=["GET"])
@jwt_required(optional=True)
def get_all_equipment():
    equipment_list = Equipment.query.all()
    return jsonify(equipment_list_schema.dump(equipment_list)), 200


# ------------------- READ (Single) -------------------
@equipment_bp.route("/<int:id>", methods=["GET"])
@jwt_required(optional=True)
def get_equipment(id):
    item = Equipment.query.get_or_404(id)
    return jsonify(equipment_schema.dump(item)), 200


# ------------------- UPDATE -------------------
@equipment_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
def update_equipment(id):
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    user_role = claims.get("role")

    item = Equipment.query.get_or_404(id)
    data = request.get_json()

    # Restrict: only Admins and Teachers can update
    if user_role not in ["admin", "teacher"]:
        return jsonify({"error": "Unauthorized. Only admins or teachers can update equipment."}), 403

    for key, value in data.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.session.commit()
    return jsonify({
        "message": "Equipment updated successfully",
        "equipment": equipment_schema.dump(item)
    }), 200


# ------------------- DELETE -------------------
@equipment_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_equipment(id):
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    user_role = claims.get("role")

    item = Equipment.query.get_or_404(id)

    # Only Admins allowed to delete
    if user_role != "admin":
        return jsonify({"error": "Unauthorized. Only admins can delete equipment."}), 403

    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": f"Equipment '{item.name}' deleted successfully"}), 200
