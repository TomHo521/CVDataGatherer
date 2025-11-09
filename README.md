# CV Data Gatherer

A Python application for capturing screenshots from any screen region to create computer vision training datasets. Features a floating sidebar interface with configurable capture intervals and Roboflow-ready output.

## Features

- **Floating Sidebar Interface**: Always-on-top control panel that won't interfere with your content
- **Region Selection**: Draw a bounding box around any screen area you want to capture
- **Configurable Intervals**: Capture frames every 1-60 seconds (default: 5 seconds)
- **Visual Feedback**: See exactly when frames are captured with a flash indicator
- **Roboflow-Ready**: Organized output with metadata for easy annotation upload
- **Non-Blocking Recording**: UI remains responsive during capture

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Usage

**IMPORTANT:** Open the content you want to capture BEFORE launching the application!

1. **Open your content:**
   - Open any application, browser, or window you want to capture
   - Position it so the content is visible on screen

2. **Launch the application:**
   ```bash
   python main.py
   ```
   - A floating sidebar will appear

3. **Select capture area:**
   - Click "Select Capture Area" button
   - A dialog will appear - read the instructions
   - Click OK and **IMMEDIATELY** click on your content window
   - Watch the countdown: **3... 2... 1... NOW!**
   - An image will appear showing what was on your screen
   - Click and drag to draw a box around **ONLY the area you want to capture**
   - Press **SPACE** to confirm (or ESC to cancel)
   - Preview window shows what will be recorded

4. **Configure capture:**
   - Adjust "Interval (seconds)" if needed (default: 5 seconds)

5. **Start recording:**
   - Click START button
   - Interact with your content as needed
   - Watch for the "📸 CAPTURED" indicator when frames are saved

6. **Stop recording:**
   - Click STOP button
   - Frames are saved to `captures/session_YYYYMMDD_HHMMSS/`

## Output Format

Each recording session creates a timestamped directory:

```
captures/
  session_20250108_143022/
    frame_000000_20250108_143022_456.jpg
    frame_000001_20250108_143027_789.jpg
    ...
    metadata.json
```

The `metadata.json` file contains:
- Session timestamp
- ROI coordinates
- Capture interval
- Frame-by-frame details (filename, timestamp, size)

This structure is ready for upload to annotation platforms like Roboflow.

## Tips for Best Results

- **Workflow is key**: Always open your content FIRST, then launch the application
- **Be ready to switch**: When you click OK on the countdown dialog, IMMEDIATELY click your content window
- **Watch the countdown**: The window shows 3...2...1...NOW! - you have 3 seconds to switch
- **Position the sidebar**: Drag it to the side of your screen so it doesn't overlap your capture area
- **Maximize your content**: Full screen or maximized windows make it easier to select the capture area
- **Select precisely**: When the screenshot appears, draw your box around ONLY the area you want (exclude unnecessary UI elements)
- **Check the screenshot**: The image shown should be your content, not your desktop! If you see your desktop wallpaper, you didn't switch fast enough
- **Test the interval**: For static content, 5 seconds works well. For dynamic content, you may want 1-2 seconds
- **Watch the indicator**: The 📸 flash confirms each capture so you know what moments were recorded

## Technical Details

- Uses `mss` for fast screen capture
- OpenCV for region selection and image processing
- Tkinter for lightweight, cross-platform GUI
- Threaded capture for non-blocking recording

For architecture details, see [CLAUDE.md](CLAUDE.md)

