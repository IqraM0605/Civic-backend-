import cv2
import time

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open camera")
else:
    print("Camera opened, warming up...")
    time.sleep(2)  # let the camera adjust

    # Discard the first several frames while it stabilizes
    for i in range(10):
        ret, frame = cap.read()
        time.sleep(0.1)

    if ret:
        cv2.imwrite("test_snapshot.jpg", frame)
        print("Snapshot saved as test_snapshot.jpg")
    else:
        print("ERROR: Could not read frame")

cap.release()
