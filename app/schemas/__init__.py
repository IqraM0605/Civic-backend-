from pydantic import BaseModel
from datetime import datetime

class CameraCreate(BaseModel):
    camera_code: str
    location_name: str

class CameraResponse(BaseModel):
    id: int
    camera_code: str
    location_name: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class IncidentCreate(BaseModel):
    camera_id: int
    offence_type: str
    confidence_score: int
    location_name: str
    vehicle_plate: str | None = None
    snapshot_url: str | None = None
    clip_url: str | None = None

class IncidentResponse(BaseModel):
    id: int
    camera_id: int
    offence_type: str
    confidence_score: int
    status: str
    vehicle_plate: str | None
    snapshot_url: str | None
    clip_url: str | None
    location_name: str
    created_at: datetime

    class Config:
        from_attributes = True

class FineCreate(BaseModel):
    incident_id: int
    offender_name: str | None = None
    vehicle_plate: str | None = None
    amount: int
    assigned_officer: str | None = None

class FineResponse(BaseModel):
    id: int
    incident_id: int
    offender_name: str | None
    vehicle_plate: str | None
    amount: int
    payment_status: str
    assigned_officer: str | None
    issued_at: datetime
    paid_at: datetime | None

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "officer"

class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class AuditLogResponse(BaseModel):
    id: int
    username: str
    action: str
    resource_type: str
    resource_id: int | None
    details: str | None
    timestamp: datetime

    class Config:
        from_attributes = True

class OffenderCreate(BaseModel):
    name: str
    vehicle_plate: str | None = None
    id_number: str | None = None
    phone: str | None = None
    address: str | None = None

class OffenderResponse(BaseModel):
    id: int
    name: str
    vehicle_plate: str | None
    id_number: str | None
    phone: str | None
    address: str | None
    total_fines: int
    total_unpaid: int
    created_at: datetime

    class Config:
        from_attributes = True

class CameraStatusUpdate(BaseModel):
    status: str  # online / offline

class CameraHealthSummary(BaseModel):
    total_cameras: int
    online: int
    offline: int
