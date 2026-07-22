from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.database.db import db
from app.database.models import seed_roles, RefreshToken
from app.routes.auth import auth_bp
from app.routes.doctors import doctor_bp
from app.routes.patients import patient_bp
from app.routes.hospitals import hospital_bp
from app.routes.pharmacies import pharmacy_bp
from app.routes.emergency import emergency_bp
from app.routes.chatbot import chatbot_bp
from app.routes.appointments import appointment_bp
from app.routes.prescriptions import prescription_bp
from app.routes.medicines import medicine_bp
from app.routes.billing import billing_bp
from app.routes.payments import payment_bp
from app.routes.janaushadhi import janaushadhi_bp
from app.routes.admin import admin_bp
from app.routes.availability import availability_bp
from app.routes.payments import payment_bp
from app.routes.pharmacy_inventory import inventory_bp

jwt = JWTManager()


@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]
    token = RefreshToken.query.filter_by(token=jti, revoked=True).first()
    return token is not None


def create_app():
    app = Flask(__name__)
    CORS(app)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        db.create_all()
        seed_roles()

    app.register_blueprint(auth_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(hospital_bp)
    app.register_blueprint(pharmacy_bp)
    app.register_blueprint(emergency_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(prescription_bp)
    app.register_blueprint(medicine_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(janaushadhi_bp)
    app.register_blueprint(availability_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(inventory_bp)
    return app
