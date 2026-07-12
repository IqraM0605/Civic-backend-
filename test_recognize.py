import cv2
import time
import numpy as np
from insightface.app import FaceAnalysis
from app.database import SessionLocal
from app.models import KnownFace

print("Loading face model...")
face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=0, det_size=(640, 640))

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def load_known_faces():
    db = SessionLocal()
    faces = db.query(KnownFace).all()
    known = []
    for f in faces:
        embedding = [float(x) for x in f.embedding.split(",")]
        known.append({"name": f.name, "embedding": embedding})
    db.close()
    return known

def identify_face(embedding, known_faces, threshold=0.4):
    best_match = None
    best_score = -1
    for known in known_faces:
        score = cosine_similarity(embedding, known["embedding"])
        if score > best_score:
            best_score = score
            best_match = known["name"]
    if best_score > threshold:
        return best_match, best_score
    return "Unknown", best_score

known_faces = load_known_faces()
print(f"Loaded {len(known_faces)} known face(s)")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("ERROR: Could not open camera")
else:
    print("Camera opened, warming up...")
    time.sleep(2)
    for i in range(10):
        ret, frame = cap.read()
        time.sleep(0.1)

    if ret:
        faces = face_app.get(frame)
        print(f"Detected {len(faces)} face(s) in frame")

        for face in faces:
            name, score = identify_face(face.embedding, known_faces)
            print(f"Match: {name} (similarity: {score:.3f})")

            box = face.bbox.astype(int)
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), color, 2)
            cv2.putText(frame, f"{name} ({score:.2f})", (box[0], box[1]-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imwrite("recognition_result.jpg", frame)
        print("Result saved as recognition_result.jpg")

cap.release()
