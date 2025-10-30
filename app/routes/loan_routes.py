from flask import Blueprint, request, jsonify
from app import db
from app.models.loan import Loan
from app.models.equipment import Equipment
from app.schemas.loan_schema import LoanSchema
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import UTC, datetime, timedelta
from sqlalchemy.orm import joinedload

loan_bp = Blueprint("loan", __name__)
loan_schema = LoanSchema()
loan_list_schema = LoanSchema(many=True)


# ------------------- REQUEST A LOAN -------------------
@loan_bp.route("/", methods=["POST"])
@jwt_required()
def request_loan():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not all(k in data for k in ("equipment_id", "quantity")):
        return jsonify({"error": "equipment_id and quantity are required"}), 400

    equipment = Equipment.query.get_or_404(data["equipment_id"])

    if equipment.quantity_available < data["quantity"]:
        return jsonify({"error": "Not enough equipment available"}), 400

    new_loan = Loan(
        equipment_id=equipment.id,
        user_id=user_id,
        quantity=data["quantity"],
        due_date=datetime.now(UTC) + timedelta(days=7)
    )

    db.session.add(new_loan)
    db.session.commit()

    return jsonify({
        "message": "Loan request created successfully",
        "loan": loan_schema.dump(new_loan)
    }), 201


# ------------------- APPROVE / REJECT LOAN -------------------
@loan_bp.route("/<int:id>/approve", methods=["PUT"])
@jwt_required()
def approve_loan(id):
    claims = get_jwt()
    role = claims.get("role")

    if role not in ["teacher", "admin"]:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    action = data.get("action", "approve").lower()

    loan = Loan.query.get_or_404(id)
    equipment = Equipment.query.get(loan.equipment_id)

    # Prevent invalid transitions
    if loan.status not in ["requested"]:
        return jsonify({"error": f"Cannot {action} a loan in '{loan.status}' state"}), 400

    if action == "approve":
        if equipment.quantity_available < loan.quantity:
            return jsonify({"error": "Insufficient quantity"}), 400
        loan.status = "approved"
        loan.approve_date = datetime.now(UTC)
        equipment.quantity_available -= loan.quantity

    elif action == "reject":
        loan.status = "rejected"
    else:
        return jsonify({"error": "Invalid action. Use 'approve' or 'reject'."}), 400

    db.session.commit()
    return jsonify({"message": f"Loan {action}d successfully"}), 200


# ------------------- RETURN LOAN -------------------
@loan_bp.route("/<int:id>/return", methods=["PUT"])
@jwt_required()
def return_loan(id):
    user_id = int(get_jwt_identity())

    loan = Loan.query.get_or_404(id)
    equipment = Equipment.query.get(loan.equipment_id)

    # Only borrower can return
    if loan.user_id != user_id:
        return jsonify({"error": "You can only return your own loans"}), 403

    # Only approved loans can be returned
    if loan.status != "approved":
        return jsonify({"error": f"Cannot return a loan in '{loan.status}' state"}), 400

    # Update statuses and quantities
    loan.status = "returned"
    loan.return_date = datetime.now(UTC)
    equipment.quantity_available += loan.quantity

    # Optional: mark overdue loans
    if loan.due_date and loan.due_date < datetime.now(UTC):
        loan.notes = (loan.notes or "") + " Returned late."

    db.session.commit()
    return jsonify({"message": "Equipment returned successfully"}), 200



# ------------------- VIEW LOANS -------------------
@loan_bp.route("/", methods=["GET"])
@jwt_required()
def view_loans():
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get("role")

    # Auto-flag overdue loans before returning results
    now = datetime.now(UTC)
    overdue_loans = Loan.query.filter(
        Loan.due_date < now, Loan.status == "approved"
    ).all()
    for l in overdue_loans:
        l.status = "overdue"
    if overdue_loans:
        db.session.commit()

    # Role-based filtering (✅ with eager-loading)
    if role == "admin":
        loans = (
            Loan.query.options(joinedload(Loan.user), joinedload(Loan.equipment))
            .order_by(Loan.request_date.desc())
            .all()
        )
    elif role == "teacher":
        loans = (
            Loan.query.options(joinedload(Loan.user), joinedload(Loan.equipment))
            .filter(Loan.status.in_(["requested", "approved", "overdue"]))
            .order_by(Loan.request_date.desc())
            .all()
        )
    else:
        loans = (
            Loan.query.options(joinedload(Loan.user), joinedload(Loan.equipment))
            .filter_by(user_id=user_id)
            .order_by(Loan.request_date.desc())
            .all()
        )

    return jsonify(loan_list_schema.dump(loans)), 200