import cv2
import os
import sys
from insightface.app import FaceAnalysis
from app.database import SessionLocal, engine, Base
from app.models import KnownFace

Base.metadata.create_all(bind=engine)

print("Loading face model...")
face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=0, det_size=(640, 640))

ENROLLMENT_DIR = "enrollment_photos"

def enroll_photo(filepath, name):
    img = cv2.imread(filepath)
    if img is None:
        print(f"Could not read image: {filepath}")
        return False

    faces = face_app.get(img)
    if len(faces) == 0:
        print(f"No face detected in {filepath}")
        return False

    # Use the largest detected face (in case of multiple)
    face = max(faces, key=lambda f: (f.bbox[2]-f.bbox[0]) * (f.bbox[3]-f.bbox[1]))
    embedding = face.embedding

    embedding_str = ",".join(map(str, embedding.tolist()))

    db = SessionLocal()
    known_face = KnownFace(
        offender_id=None,  # not linking to offenders table yet, keeping simple for now
        name=name,
        embedding=embedding_str
    )
    db.add(known_face)
    db.commit()
    db.close()

    print(f"Enrolled: {name}")
    return True

if __name__ == "__main__":
    for filename in os.listdir(ENROLLMENT_DIR):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            name = os.path.splitext(filename)[0]  # "iqra.jpeg" -> "iqra"
            filepath = os.path.join(ENROLLMENT_DIR, filename)
            enroll_photo(filepath, name)
