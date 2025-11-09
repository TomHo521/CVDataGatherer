# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This project captures screenshots of DOS games running in web browsers to create training datasets for computer vision annotation. The tool provides a floating sidebar interface for recording gameplay at configurable intervals, avoiding extraneous UI elements like browser chrome, navigation bars, etc. Output is structured for direct upload to Roboflow.

## Architecture

### Main Application: dos_game_recorder.py

The application uses a tkinter-based GUI with threaded capture for non-blocking recording.

**Core Components:**

1. **DOSGameRecorder Class**: Main application controller
   - Manages UI state and recording lifecycle
   - Coordinates between GUI thread (tkinter) and capture thread
   - Handles metadata collection for Roboflow compatibility

2. **UI Layer** (main thread):
   - Always-on-top floating sidebar (280x450px)
   - ROI selection button triggers OpenCV's `selectROI()`
   - Configurable capture interval (1-60 seconds via spinbox)
   - Start/Stop recording controls
   - Visual capture indicator (flashes 📸 for 300ms after each frame)
   - Frame counter

3. **Capture Thread** (background):
   - Runs `capture_loop()` in separate daemon thread
   - Interval-based screenshot capture (not FPS-based)
   - Communicates with UI via `root.after()` for thread safety
   - Gracefully stops when `is_recording` flag is cleared

### Workflow

1. **Launch** → Floating sidebar appears (always on top)
2. **Select Region** → User clicks button, main window hides, OpenCV ROI selector appears
3. **Preview** → 3-second preview with red border confirms selection
4. **Configure** → Adjust capture interval (default: 5 seconds)
5. **Record** → Start button initiates threaded capture loop
6. **Capture** → Each interval: grab screenshot, save JPEG, update metadata, flash indicator
7. **Stop** → Stops thread, saves metadata.json

### Technology Stack

- **tkinter**: GUI framework (built into Python, lightweight)
- **mss**: Cross-platform screen capture
- **opencv-python (cv2)**: ROI selection and image processing
- **numpy**: Array operations for image format conversion
- **threading**: Non-blocking capture loop

### Output Structure (Roboflow-Ready)

Each recording session creates a timestamped directory:
```
captures/
  session_YYYYMMDD_HHMMSS/
    frame_000000_YYYYMMDD_HHMMSS_mmm.jpg
    frame_000001_YYYYMMDD_HHMMSS_mmm.jpg
    ...
    metadata.json
```

**metadata.json** contains:
- `session_start`: Timestamp of recording start
- `roi`: Region coordinates (top, left, width, height)
- `capture_interval`: Seconds between captures
- `frames[]`: Array of frame info (frame_number, filename, timestamp, size)

### Threading and UI Safety

Critical pattern: **Never update tkinter widgets from non-main thread**
```python
# In capture_loop (background thread):
self.root.after(0, self.update_capture_ui)

# update_capture_ui runs in main thread
def update_capture_ui(self):
    self.counter_label.config(text=f"Frames: {self.frame_count}")
```

### Image Processing Pipeline

1. `mss` captures BGRA format from selected region
2. Convert to numpy array
3. `cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)` for OpenCV compatibility
4. Save as JPEG with timestamped filename

## Development Commands

### Setup
```bash
pip install -r requirements.txt
```

### Run the Application
```bash
python dos_game_recorder.py
```

### Test ROI Selection
The `selectROI` window requires:
- Click and drag to draw selection box
- Press SPACE to confirm
- Press ESC to cancel

## Important Implementation Details

### Monitor Selection
Hardcoded to `sct.monitors[1]` (primary monitor). Multi-monitor support would require monitor selection UI.

### ROI Persistence
ROI is stored in instance variable and included in metadata, but not saved between sessions. Consider adding config file for repeated captures of the same game.

### Thread Cleanup
Capture thread is daemon, so it dies with main process. `stop_recording()` uses `join(timeout=2)` to wait for graceful shutdown.

### Window Visibility
Main window is hidden during ROI selection (`withdraw()`/`deiconify()`) to avoid obscuring the screen.

## Legacy Files

- **record_with_window_selection.py**: Old CLI-based implementation (deprecated)
- **main.py**: Code snippets/examples (deprecated)
