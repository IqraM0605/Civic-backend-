import cv2
import time
from ultralytics import YOLO

# Load the pretrained YOLOv8 model (downloads automatically on first run)
model = YOLO("yolov8n.pt")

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
        print("Running detection...")
        results = model(frame)

        # Draw detection boxes on the frame
        annotated_frame = results[0].plot()
        cv2.imwrite("detection_result.jpg", annotated_frame)

        # Print what was detected
        for box in results[0].boxes:
            class_id = int(box.cls[0])
            class_name = model.names[class_id]
            confidence = float(box.conf[0])
            print(f"Detected: {class_name} (confidence: {confidence:.2f})")

        print("Result saved as detection_result.jpg")
    else:
        print("ERROR: Could not read frame")

cap.release()
