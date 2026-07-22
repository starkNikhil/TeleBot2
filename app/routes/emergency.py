from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.emergency_service import handle_emergency
from app.services.ambulance_service import call_ambulance
from app.database.db import db
from app.database.models import EmergencyRequest


emergency_bp = Blueprint("emergency", __name__, url_prefix="/emergency")


@emergency_bp.route("/hospital", methods=["POST"])
@jwt_required()
def emergency_hospital():
    data = request.json
    return handle_emergency(
        patient_id=get_jwt_identity(), lat=data["lat"], lng=data["lng"]
    )


from app.services.ambulance_service import assign_ambulance

@emergency_bp.route("/ambulance", methods=["POST"])
@jwt_required()
def emergency_ambulance():
    data = request.json
    return assign_ambulance(
        emergency_id=data["emergency_id"],
        lat=data["lat"],
        lng=data["lng"]
    )

@emergency_bp.route("/status/<int:emergency_id>", methods=["PUT"])
@jwt_required()
def update_status(emergency_id):
    data = request.json
    new_status = data.get("status")

    ALLOWED_STATUSES = {
        "created",
        "hospital_assigned",
        "ambulance_dispatched",
        "patient_picked",
        "completed",
        "cancelled"
    }

    if new_status not in ALLOWED_STATUSES:
        return {"error": "Invalid status"}, 400

    emergency = EmergencyRequest.query.get(emergency_id)
    if not emergency:
        return {"error": "Emergency not found"}, 404

    emergency.status = new_status
    db.session.commit()

    return {"status": "updated"}

