from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database.db import db
from app.database.models import Bill, Appointment
from datetime import datetime

billing_bp = Blueprint("billing", __name__, url_prefix="/billing")


@billing_bp.route("/generate", methods=["POST"])
@jwt_required()
def generate_bill():
    patient_id = get_jwt_identity()
    data = request.json

    service_type = data.get("service_type")  # "appointment"
    service_id = data.get("service_id")      # appointment_id

    if service_type != "appointment":
        return {"error": "Unsupported service type"}, 400

    appointment = Appointment.query.get(service_id)
    if not appointment:
        return {"error": "Appointment not found"}, 404

    # 🔒 Prevent duplicate billing
    existing = Bill.query.filter_by(
        service_type=service_type,
        service_id=service_id
    ).first()

    if existing:
        return {
            "error": "Bill already generated",
            "bill_id": existing.id
        }, 400

    # 💰 Amount calculation (example logic)
    subtotal = 50000        # ₹500.00 in paise
    tax_amount = int(subtotal * 0.18)  # 18% GST
    discount_amount = 0

    total_amount = subtotal + tax_amount - discount_amount

    bill = Bill(
        patient_id=patient_id,
        service_type=service_type,
        service_id=service_id,
        subtotal=subtotal,
        tax_amount=tax_amount,
        discount_amount=discount_amount,
        total_amount=total_amount,
        status="unpaid",
        created_at=datetime.utcnow()
    )

    db.session.add(bill)
    db.session.commit()

    return {
        "message": "Bill generated",
        "bill_id": bill.id,
        "total_amount": total_amount
    }, 201


@billing_bp.route("/my", methods=["GET"])
@jwt_required()
def get_my_bills():
    patient_id = get_jwt_identity()

    bills = Bill.query.filter_by(patient_id=patient_id).all()

    return {
        "bills": [
            {
                "bill_id": b.id,
                "service_type": b.service_type,
                "service_id": b.service_id,
                "subtotal": b.subtotal,
                "tax_amount": b.tax_amount,
                "discount_amount": b.discount_amount,
                "total_amount": b.total_amount,
                "status": b.status,
                "created_at": b.created_at.isoformat()
            }
            for b in bills
        ]
    }
