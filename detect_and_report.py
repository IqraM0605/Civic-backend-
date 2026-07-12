import cv2
import time
import requests
from ultralytics import YOLO

API_URL = "http://127.0.0.1:8000"
CAMERA_ID = 1  # matches your existing CAM-001 in the database

def get_token():
    response = requests.post(
        f"{API_URL}/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    return response.json()["access_token"]

def main():
    model = YOLO("yolov8n.pt")
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open camera")
        return

    print("Camera opened, warming up...")
    time.sleep(2)
    for i in range(10):
        ret, frame = cap.read()
        time.sleep(0.1)

    if not ret:
        print("ERROR: Could not read frame")
        return

    print("Running detection...")
    results = model(frame)

    person_detected = False
    best_confidence = 0

    for box in results[0].boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        confidence = float(box.conf[0])
        if class_name == "person" and confidence > 0.5:
            person_detected = True
            best_confidence = max(best_confidence, confidence)

    if person_detected:
        print(f"Person detected with confidence {best_confidence:.2f} — reporting incident...")

        snapshot_path = "snapshot.jpg"
        cv2.imwrite(snapshot_path, frame)

        token = get_token()
        incident_data = {
            "camera_id": CAMERA_ID,
            "offence_type": "littering",  # placeholder until real action-detection exists
            "confidence_score": int(best_confidence * 100),
            "location_name": "MG Road Junction",
            "vehicle_plate": None,
            "snapshot_url": None,
            "clip_url": None
        }

        response = requests.post(
            f"{API_URL}/incidents",
            json=incident_data,
            headers={"Authorization": f"Bearer {token}"}
        )

        if response.status_code == 200:
            print("Incident created successfully:")
            print(response.json())
        else:
            print(f"Failed to create incident: {response.status_code} {response.text}")
    else:
        print("No person detected — no incident created.")

    cap.release()

if __name__ == "__main__":
    main()
