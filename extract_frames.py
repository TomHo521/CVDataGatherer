import cv2
import os

VIDEO_PATH = os.path.join("output", "dosgame_capture.avi")
FRAME_DIR = os.path.join("output", "frames")
os.makedirs(FRAME_DIR, exist_ok=True)

cap = cv2.VideoCapture(VIDEO_PATH)
i = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    if i % 5 == 0:  # save every 5th frame
        path = os.path.join(FRAME_DIR, f"frame_{i:05d}.jpg")
        cv2.imwrite(path, frame)
    i += 1
cap.release()

print(f"✅ Extracted frames saved in {FRAME_DIR}")
