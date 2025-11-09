import cv2
import numpy as np
import pyautogui
import time
import mss
import os

# --- Configuration ---
os.makedirs("output", exist_ok=True)
OUTPUT_FILE = os.path.join("output", "dosgame_capture.avi")

# Adjust these coordinates to the browser area you want to capture.
MONITOR_REGION = {'top': 100, 'left': 100, 'width': 800, 'height': 600}

FPS = 10
RECORD_SECONDS = 60

# --- Setup ---
sct = mss.mss()
fourcc = cv2.VideoWriter_fourcc(*"XVID")
out = cv2.VideoWriter(
    OUTPUT_FILE, fourcc, FPS, 
    (MONITOR_REGION['width'], MONITOR_REGION['height'])
)

print("Recording will start in 3 seconds. Switch to your browser window...")
time.sleep(3)
start_time = time.time()

# --- Recording loop ---
while True:
    frame_np = np.array(sct.grab(MONITOR_REGION))
    frame = cv2.cvtColor(frame_np, cv2.COLOR_BGRA2BGR)
    out.write(frame)
    cv2.imshow("Recording Preview (press Q to stop)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    if time.time() - start_time > RECORD_SECONDS:
        break

out.release()
cv2.destroyAllWindows()
print(f"✅ Recording complete: {OUTPUT_FILE}")
