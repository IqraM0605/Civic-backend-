from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.auth import get_current_user, log_action
from app.models import Camera, Incident, Fine, AuditLog, Offender
from app.schemas import CameraCreate, CameraResponse, IncidentCreate, IncidentResponse, FineCreate, FineResponse, AuditLogResponse, OffenderCreate, OffenderResponse, CameraStatusUpdate, CameraHealthSummary
from typing import List

router = APIRouter()

@router.post("/cameras", response_model=CameraResponse)
def create_camera(camera: CameraCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_camera = Camera(camera_code=camera.camera_code, location_name=camera.location_name)
    db.add(new_camera)
    db.commit()
    db.refresh(new_camera)
    log_action(db, current_user["sub"], "create_camera", "camera", new_camera.id)
    return new_camera

@router.get("/cameras", response_model=List[CameraResponse])
def list_cameras(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Camera).all()

@router.post("/incidents", response_model=IncidentResponse)
def create_incident(incident: IncidentCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_incident = Incident(**incident.dict())
    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)
    log_action(db, current_user["sub"], "create_incident", "incident", new_incident.id)
    return new_incident

@router.get("/incidents", response_model=List[IncidentResponse])
def list_incidents(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Incident).all()

@router.patch("/incidents/{incident_id}/status", response_model=IncidentResponse)
def update_incident_status(incident_id: int, status: str, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    incident.status = status
    db.commit()
    db.refresh(incident)
    log_action(db, current_user["sub"], f"update_incident_status_to_{status}", "incident", incident.id)
    return incident

@router.post("/fines", response_model=FineResponse)
def create_fine(fine: FineCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_fine = Fine(**fine.dict())
    db.add(new_fine)
    db.commit()
    db.refresh(new_fine)
    log_action(db, current_user["sub"], "create_fine", "fine", new_fine.id)
    return new_fine

@router.get("/fines", response_model=List[FineResponse])
def list_fines(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Fine).all()

@router.patch("/fines/{fine_id}/pay", response_model=FineResponse)
def mark_fine_paid(fine_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    fine = db.query(Fine).filter(Fine.id == fine_id).first()
    fine.payment_status = "paid"
    fine.paid_at = datetime.utcnow()
    db.commit()
    db.refresh(fine)
    log_action(db, current_user["sub"], "mark_fine_paid", "fine", fine.id)
    return fine

from app.auth import hash_password, verify_password, create_access_token
from app.schemas import UserCreate, UserResponse, Token
from app.models import User
from fastapi.security import OAuth2PasswordRequestForm

@router.post("/auth/signup", response_model=UserResponse)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    new_user = User(
        username=user.username,
        hashed_password=hash_password(user.password),
        role="officer"  # public signup can never grant admin
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/audit-logs", response_model=List[AuditLogResponse])
def list_audit_logs(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).all()

@router.post("/offenders", response_model=OffenderResponse)
def create_offender(offender: OffenderCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_offender = Offender(**offender.dict())
    db.add(new_offender)
    db.commit()
    db.refresh(new_offender)
    log_action(db, current_user["sub"], "create_offender", "offender", new_offender.id)
    return new_offender

@router.get("/offenders", response_model=List[OffenderResponse])
def list_offenders(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Offender).all()

@router.get("/offenders/search", response_model=List[OffenderResponse])
def search_offenders(plate: str = None, name: str = None, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    query = db.query(Offender)
    if plate:
        query = query.filter(Offender.vehicle_plate.ilike(f"%{plate}%"))
    if name:
        query = query.filter(Offender.name.ilike(f"%{name}%"))
    return query.all()

@router.post("/cameras/{camera_id}/heartbeat", response_model=CameraResponse)
def camera_heartbeat(camera_id: int, db: Session = Depends(get_db)):
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    camera.last_seen = datetime.utcnow()
    camera.status = "online"
    db.commit()
    db.refresh(camera)
    return camera

@router.patch("/cameras/{camera_id}/status", response_model=CameraResponse)
def update_camera_status(camera_id: int, update: CameraStatusUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    camera.status = update.status
    db.commit()
    db.refresh(camera)
    log_action(db, current_user["sub"], f"update_camera_status_to_{update.status}", "camera", camera.id)
    return camera

@router.get("/cameras/health/summary", response_model=CameraHealthSummary)
def camera_health_summary(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    total = db.query(Camera).count()
    online = db.query(Camera).filter(Camera.status == "online").count()
    offline = total - online
    return {"total_cameras": total, "online": online, "offline": offline}

from sqlalchemy import func

@router.get("/hotspots/top-locations")
def top_violation_zones(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    results = (
        db.query(Incident.location_name, func.count(Incident.id).label("incident_count"))
        .group_by(Incident.location_name)
        .order_by(func.count(Incident.id).desc())
        .all()
    )
    return [{"location_name": r[0], "incident_count": r[1]} for r in results]

@router.get("/hotspots/by-offence-type")
def incidents_by_offence_type(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    results = (
        db.query(Incident.offence_type, func.count(Incident.id).label("count"))
        .group_by(Incident.offence_type)
        .order_by(func.count(Incident.id).desc())
        .all()
    )
    return [{"offence_type": r[0], "count": r[1]} for r in results]

@router.get("/hotspots/trend-daily")
def daily_incident_trend(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    results = (
        db.query(func.date(Incident.created_at).label("date"), func.count(Incident.id).label("count"))
        .group_by(func.date(Incident.created_at))
        .order_by(func.date(Incident.created_at))
        .all()
    )
    return [{"date": str(r[0]), "count": r[1]} for r in results]

from fastapi.responses import StreamingResponse
from app.streaming import generate_camera_stream

@router.get("/cameras/{camera_id}/stream")
def stream_camera(camera_id: int):
    return StreamingResponse(
        generate_camera_stream(camera_id),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
