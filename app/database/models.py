from datetime import datetime
import enum
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    ForeignKey,
    
)


from .db import db

# ======================
# AUTH & USERS
# ======================


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SystemRole(enum.Enum):
    patient = "patient"
    doctor = "doctor"
    pharmacy = "pharmacy"
    admin = "admin"


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)


class UserRole(db.Model):
    __tablename__ = "user_roles"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), primary_key=True)


class OTP(db.Model):
    __tablename__ = "otp_codes"

    id = Column(Integer, primary_key=True)
    email = Column(String)
    code = Column(String)
    purpose = Column(String)  # verify | reset | login
    expires_at = Column(DateTime)
    resend_after = Column(DateTime)


# ======================
# PROFILES
# ======================


class DoctorProfile(db.Model):
    __tablename__ = "doctor_profiles"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    experience_years = db.Column(db.Integer, nullable=False)

    hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id"), nullable=True)

    hospital = db.relationship("Hospital", backref="doctors")


class PatientProfile(db.Model):
    __tablename__ = "patient_profiles"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    blood_group = db.Column(db.String(5))


class PharmacyProfile(db.Model):
    __tablename__ = "pharmacy_profiles"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    store_name = db.Column(db.String(150))
    license_number = db.Column(db.String(50))
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    home_delivery_available = db.Column(db.Boolean, default=False)
    self_pickup_available = db.Column(db.Boolean, default=True)

    is_active = db.Column(db.Boolean, default=True)


# ======================
# APPOINTMENTS
# ======================
class DoctorAvailability(db.Model):
    __tablename__ = "doctor_availability"

    id = db.Column(db.Integer, primary_key=True)

    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctor_profiles.user_id"),
        nullable=False
    )

    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    is_booked = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)

    doctor = db.relationship("DoctorProfile", backref="availabilities")


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient_profiles.user_id"))
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor_profiles.user_id"))
    appointment_time = db.Column(db.DateTime)
    status = db.Column(db.String(30), default="scheduled")
    availability_id = db.Column(
        db.Integer,
        db.ForeignKey("doctor_availability.id"),
        nullable=False,
        unique=True  # 🔒 prevents double booking
    )
    status = db.Column(db.String(20), default="BOOKED")

    doctor = db.relationship("DoctorProfile")
    availability = db.relationship("DoctorAvailability")


# ======================
# TELEMEDICINE & CHAT
# ======================


class Consultation(db.Model):
    __tablename__ = "consultations"

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"))
    started_at = db.Column(db.DateTime)
    ended_at = db.Column(db.DateTime)


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(db.Integer, db.ForeignKey("consultations.id"))
    sender_type = db.Column(db.String(20))  # patient / doctor / ai
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ======================
# MEDICAL RECORDS
# ======================


class MedicalRecord(db.Model):
    __tablename__ = "medical_records"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient_profiles.user_id"))
    file_url = db.Column(db.String(255))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Prescription(db.Model):
    __tablename__ = "prescriptions"

    id = db.Column(db.Integer, primary_key=True)

    appointment_id = db.Column(
        db.Integer,
        db.ForeignKey("appointments.id"),
        nullable=False
    )

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patient_profiles.user_id"),
        nullable=False
    )

    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctor_profiles.user_id"),
        nullable=False
    )

    file_path = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(20))  # pdf / image

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointment = db.relationship("Appointment", backref="prescriptions")
    patient = db.relationship("PatientProfile", backref="prescriptions")
    doctor = db.relationship("DoctorProfile", backref="prescriptions")


class PrescriptionItem(db.Model):
    __tablename__ = "prescription_items"

    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey("prescriptions.id"))
    medicine_name = db.Column(db.String(100))
    dosage = db.Column(db.String(50))
    duration = db.Column(db.String(50))


# ======================
# HOSPITAL & BEDS
# ======================


class Hospital(db.Model):
    __tablename__ = "hospitals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)


class Bed(db.Model):
    __tablename__ = "beds"

    id = db.Column(db.Integer, primary_key=True)
    hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id"))
    bed_type = db.Column(db.String(50))
    is_available = db.Column(db.Boolean, default=True)


# ======================
# EMERGENCY
# ======================


class Ambulance(db.Model):
    __tablename__ = "ambulances"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(50), nullable=False)

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    is_available = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=db.func.now())



class EmergencyRequest(db.Model):
    __tablename__ = "emergency_requests"

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patient_profiles.user_id"),
        nullable=False
    )

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    hospital_id = db.Column(
        db.Integer,
        db.ForeignKey("hospitals.id"),
        nullable=True
    )

    ambulance_id = db.Column(
        db.Integer,
        db.ForeignKey("ambulances.id"),
        nullable=True
    )

    status = db.Column(
        db.String(30),
        default="created"  # created → hospital_assigned → ambulance_dispatched → completed
    )

    created_at = db.Column(db.DateTime, default=db.func.now())




# ======================
# PAYMENT AND TRANSCATIONS
# ======================


class PaymentStatus(enum.Enum):
    approved = "approved"
    rejected = "rejected"
    refunded = "refunded"


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)

    appointment_id = db.Column(
        db.Integer,
        db.ForeignKey("appointments.id"),
        nullable=False,
        unique=True
    )

    razorpay_order_id = db.Column(db.String(100), nullable=False)
    razorpay_payment_id = db.Column(db.String(100), nullable=True)

    amount = db.Column(db.Integer, nullable=False)  # in paise
    status = db.Column(db.String(20), nullable=False)  # CREATED / SUCCESS / FAILED

    created_at = db.Column(db.DateTime, default=db.func.now())

    appointment = db.relationship("Appointment", backref="payment")




def seed_roles():
    from app.database.db import db

    for role in SystemRole:
        exists = Role.query.filter_by(name=role.value).first()
        if not exists:
            db.session.add(Role(name=role.value))

    db.session.commit()


class RefreshToken(db.Model):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True)
    expires_at = Column(DateTime)
    revoked = Column(Boolean, default=False)


class Conversation(db.Model):
    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = Column(db.Integer, ForeignKey("users.id"), nullable=False)


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey("conversations.id"))
    sender = db.Column(db.String(10))
    text = db.Column(db.Text)
    # agent_type = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Bill(db.Model):
    __tablename__ = "bills"

    __table_args__ = (
        db.UniqueConstraint(
            "service_type",
            "service_id",
            name="unique_service_bill"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patient_profiles.user_id"),
        nullable=False
    )

    service_type = db.Column(
        db.String(30),  # appointment / ambulance / pharmacy / emergency
        nullable=False
    )

    service_id = db.Column(db.Integer, nullable=False)

    subtotal = db.Column(db.Integer, nullable=False)
    tax_amount = db.Column(db.Integer, default=0)
    discount_amount = db.Column(db.Integer, default=0)
    total_amount = db.Column(db.Integer, nullable=False)

    status = db.Column(
        db.String(20),  # unpaid / paid / refunded
        default="unpaid"
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)



class BillItem(db.Model):
    __tablename__ = "bill_items"

    id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey("bills.id"))

    description = db.Column(db.String(255))
    amount = db.Column(db.Integer)


class PharmacyInventory(db.Model):
    __tablename__ = "pharmacy_inventory"

    id = db.Column(db.Integer, primary_key=True)

    pharmacy_id = db.Column(
        db.Integer,
        db.ForeignKey("pharmacy_profiles.user_id"),
        nullable=False
    )

    medicine_name = db.Column(db.String(150), nullable=False)
    quantity = db.Column(db.Integer, default=0)

    is_active = db.Column(db.Boolean, default=True)


class JanaushadhiKendra(db.Model):
    __tablename__ = "janaushadhi_kendras"

    id = db.Column(db.Integer, primary_key=True)

    sr_no = db.Column(db.Integer)
    kendra_code = db.Column(db.String(50), unique=True)

    name = db.Column(db.String(255))
    state_name = db.Column(db.String(100))
    district_name = db.Column(db.String(100))

    pin_code = db.Column(db.String(10))
    address = db.Column(db.Text)

    # optional – add later if you geocode
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

