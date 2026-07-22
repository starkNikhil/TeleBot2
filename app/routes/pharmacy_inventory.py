from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database.db import db
from app.database.models import PharmacyInventory, PharmacyProfile

inventory_bp = Blueprint(
    "pharmacy_inventory",
    __name__,
    url_prefix="/pharmacies/inventory"
)


# ➕ Add / Update medicine inventory (Pharmacy only)
@inventory_bp.route("/add", methods=["POST"])
@jwt_required()
def add_inventory():
    pharmacy_id = get_jwt_identity()
    data = request.json

    medicine_name = data.get("medicine_name")
    quantity = data.get("quantity")

    if not medicine_name or quantity is None:
        return {"error": "medicine_name and quantity required"}, 400

    pharmacy = PharmacyProfile.query.filter_by(
        user_id=pharmacy_id,
        is_active=True
    ).first()

    if not pharmacy:
        return {"error": "Pharmacy profile not found"}, 404

    inventory = PharmacyInventory.query.filter_by(
        pharmacy_id=pharmacy_id,
        medicine_name=medicine_name
    ).first()

    if inventory:
        inventory.quantity += quantity
    else:
        inventory = PharmacyInventory(
            pharmacy_id=pharmacy_id,
            medicine_name=medicine_name,
            quantity=quantity,
            is_active=True
        )
        db.session.add(inventory)

    db.session.commit()

    return {
        "message": "Inventory updated",
        "medicine_name": medicine_name,
        "quantity": inventory.quantity
    }, 201
