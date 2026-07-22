import razorpay
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database.db import db
from app.database.models import Appointment, Payment
from app.config import Config

client = razorpay.Client(
    auth=(
        Config.RAZORPAY_KEY_ID,
        Config.RAZORPAY_KEY_SECRET
    )
)

payment_bp = Blueprint("payments", __name__, url_prefix="/payments")


@payment_bp.route("/initiate", methods=["POST"])
@jwt_required()
def initiate_payment():
    data = request.json
    appointment_id = data.get("appointment_id")

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return {"error": "Appointment not found"}, 404

    # Prevent duplicate payment
    existing = Payment.query.filter_by(appointment_id=appointment_id).first()
    if existing:
        return {"error": "Payment already initiated"}, 400

    amount = 50000  # ₹500.00 → example, in paise

    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })

    payment = Payment(
        appointment_id=appointment_id,
        razorpay_order_id=order["id"],
        amount=amount,
        status="CREATED"
    )

    db.session.add(payment)
    db.session.commit()

    return {
        "razorpay_order_id": order["id"],
        "amount": amount,
        "currency": "INR"
    }, 201


@payment_bp.route("/success", methods=["POST"])
def payment_success():
    data = request.json

    if not data.get("razorpay_payment_id"):
        return {"error": "Invalid payment"}, 400

    payment = Payment.query.filter_by(
        razorpay_order_id=data["razorpay_order_id"]
    ).first()

    if not payment:
        return {"error": "Payment record not found"}, 404

    if payment.status == "SUCCESS":
        return {"error": "Payment already successful"}, 400

    if payment.status == "FAILED":
        return {"error": "Payment already failed"}, 400

    payment.razorpay_payment_id = data["razorpay_payment_id"]
    payment.status = "SUCCESS"

    db.session.commit()

    return {"message": "Payment successful"}, 200



@payment_bp.route("/failure", methods=["POST"])
def payment_failure():
    data = request.json

    payment = Payment.query.filter_by(
        razorpay_order_id=data["razorpay_order_id"]
    ).first()

    if not payment:
        return {"error": "Payment record not found"}, 404

    if payment.status == "SUCCESS":
        return {"error": "Payment already successful"}, 400

    if payment.status == "FAILED":
        return {"error": "Payment already failed"}, 400

    payment.status = "FAILED"
    db.session.commit()

    return {"message": "Payment failed"}, 200
