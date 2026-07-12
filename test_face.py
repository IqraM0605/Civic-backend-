import cv2
import time
from insightface.app import FaceAnalysis

print("Loading face analysis model...")
app = FaceAnalysis(name="buffalo_l")
app.prepare(ctx_id=0, det_size=(640, 640))
print("Model loaded successfully")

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
        faces = app.get(frame)
        print(f"Detected {len(faces)} face(s)")
        for i, face in enumerate(faces):
            print(f"Face {i+1}: bbox={face.bbox}, embedding shape={face.embedding.shape}")

        # Draw boxes and save
        for face in faces:
            box = face.bbox.astype(int)
            cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
        cv2.imwrite("face_test_result.jpg", frame)
        print("Result saved as face_test_result.jpg")
    else:
        print("ERROR: Could not read frame")

cap.release()
