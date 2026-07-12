from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base

class Camera(Base):
    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True, index=True)
    camera_code = Column(String, unique=True, index=True)
    location_name = Column(String)
    status = Column(String, default="online")
    last_seen = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(Integer, index=True)
    offence_type = Column(String)
    confidence_score = Column(Integer)
    status = Column(String, default="pending")
    vehicle_plate = Column(String, nullable=True)
    snapshot_url = Column(String, nullable=True)
    clip_url = Column(String, nullable=True)
    location_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Fine(Base):
    __tablename__ = "fines"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, index=True)
    offender_name = Column(String, nullable=True)
    vehicle_plate = Column(String, nullable=True)
    amount = Column(Integer)
    payment_status = Column(String, default="unpaid")  # unpaid / paid
    assigned_officer = Column(String, nullable=True)
    issued_at = Column(DateTime, default=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="officer")  # officer / admin
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    action = Column(String)          # e.g. "create_incident", "mark_fine_paid"
    resource_type = Column(String)   # e.g. "incident", "fine", "camera"
    resource_id = Column(Integer, nullable=True)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Offender(Base):
    __tablename__ = "offenders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    vehicle_plate = Column(String, nullable=True, index=True)
    id_number = Column(String, nullable=True)  # national/local ID if available
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)
    total_fines = Column(Integer, default=0)
    total_unpaid = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class KnownFace(Base):
    __tablename__ = "known_faces"

    id = Column(Integer, primary_key=True, index=True)
    offender_id = Column(Integer, index=True)
    name = Column(String)
    embedding = Column(String)  # stored as comma-separated floats
    created_at = Column(DateTime, default=datetime.utcnow)
