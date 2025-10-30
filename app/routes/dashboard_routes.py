from flask import Blueprint, request, jsonify
from app.models.equipment import Equipment
from app.schemas.equipment_schema import EquipmentSchema
from flask_jwt_extended import jwt_required

dashboard_bp = Blueprint("dashboard", __name__)
equipment_schema = EquipmentSchema()
equipment_list_schema = EquipmentSchema(many=True)


# ------------------- LIST ALL AVAILABLE EQUIPMENT -------------------
@dashboard_bp.route("/equipment", methods=["GET"])
@jwt_required(optional=True)
def list_available_equipment():
    """Return all equipment with quantity_available > 0"""
    available_items = Equipment.query.filter(Equipment.quantity_available > 0).all()
    return jsonify(equipment_list_schema.dump(available_items)), 200


# ------------------- SEARCH / FILTER EQUIPMENT -------------------
@dashboard_bp.route("/equipment/search", methods=["GET"])
@jwt_required(optional=True)
def search_equipment():
    """Search by category, availability, or partial name match"""
    category = request.args.get("category")
    available_only = request.args.get("available", "false").lower() == "true"
    name_query = request.args.get("name")

    query = Equipment.query

    if category:
        query = query.filter(Equipment.category.ilike(f"%{category}%"))
    if name_query:
        query = query.filter(Equipment.name.ilike(f"%{name_query}%"))
    if available_only:
        query = query.filter(Equipment.quantity_available > 0)

    results = query.all()
    return jsonify(equipment_list_schema.dump(results)), 200
