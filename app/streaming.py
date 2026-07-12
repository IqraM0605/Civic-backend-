import cv2
import time
import requests
import numpy as np
from ultralytics import YOLO
from insightface.app import FaceAnalysis
from app.database import SessionLocal
from app.models import KnownFace

API_URL = "http://127.0.0.1:8000"
model = YOLO("yolov8n.pt")

print("Loading face recognition model...")
face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=0, det_size=(640, 640))

def load_known_faces():
    db = SessionLocal()
    faces = db.query(KnownFace).all()
    known = []
    for f in faces:
        embedding = [float(x) for x in f.embedding.split(",")]
        known.append({"name": f.name, "embedding": embedding})
    db.close()
    return known

KNOWN_FACES = load_known_faces()
print(f"Loaded {len(KNOWN_FACES)} known face(s) for live recognition")

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def identify_face(embedding, threshold=0.4):
    best_match = None
    best_score = -1
    for known in KNOWN_FACES:
        score = cosine_similarity(embedding, known["embedding"])
        if score > best_score:
            best_score = score
            best_match = known["name"]
    if best_score > threshold:
        return best_match, best_score
    return "Unknown", best_score

_token_cache = {"token": None, "fetched_at": 0}

def get_token():
    now = time.time()
    if _token_cache["token"] and (now - _token_cache["fetched_at"] < 6 * 60 * 60):
        return _token_cache["token"]
    response = requests.post(
        f"{API_URL}/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    token = response.json()["access_token"]
    _token_cache["token"] = token
    _token_cache["fetched_at"] = now
    return token

def report_incident(camera_id, confidence, identified_name):
    try:
        token = get_token()
        incident_data = {
            "camera_id": camera_id,
            "offence_type": "littering",
            "confidence_score": int(confidence * 100),
            "location_name": "MG Road Junction",
            "vehicle_plate": None,
            "snapshot_url": None,
            "clip_url": None
        }
        requests.post(
            f"{API_URL}/incidents",
            json=incident_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=2
        )
        print(f"Incident reported: {identified_name} (confidence {confidence:.2f})")
    except Exception as e:
        print(f"Failed to report incident: {e}")

def generate_camera_stream(camera_id: int = 1):
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open camera")
        return

    last_report_time = 0
    REPORT_COOLDOWN = 15
    frame_count = 0
    DETECT_EVERY_N_FRAMES = 5

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1

            if frame_count % DETECT_EVERY_N_FRAMES == 0:
                faces = face_app.get(frame)

                for face in faces:
                    name, score = identify_face(face.embedding)
                    box = face.bbox.astype(int)
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), color, 2)
                    cv2.putText(frame, f"{name} ({score:.2f})", (box[0], box[1]-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                    now = time.time()
                    if now - last_report_time > REPORT_COOLDOWN:
                        report_incident(camera_id, score, name)
                        last_report_time = now

            ret2, buffer = cv2.imencode(".jpg", frame)
            if not ret2:
                continue

            frame_bytes = buffer.tobytes()
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
            )

            time.sleep(0.1)
    finally:
        cap.release()
