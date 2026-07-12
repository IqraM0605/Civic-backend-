import cv2
import time

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open camera")
else:
    print("Camera opened. Capturing 30 frames over ~3 seconds...")
    count = 0
    start = time.time()

    while count < 30:
        ret, frame = cap.read()
        if ret:
            count += 1
        time.sleep(0.1)

    elapsed = time.time() - start
    print(f"Captured {count} frames in {elapsed:.2f} seconds (~{count/elapsed:.1f} fps)")

cap.release()
