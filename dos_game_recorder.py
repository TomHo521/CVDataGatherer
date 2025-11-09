"""
DOS Game Recorder - Enhanced GUI Version
Captures DOS games from web browsers to create Roboflow-ready datasets
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import numpy as np
from mss import mss
import time
import os
import json
from datetime import datetime
import threading
import subprocess
import platform


class DOSGameRecorder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("DOS Game Recorder")
        self.root.geometry("360x720")
        self.root.resizable(False, False)

        # Make window always on top
        self.root.attributes('-topmost', True)

        # Recording state
        self.is_recording = False
        self.roi = None
        self.capture_thread = None
        self.frame_count = 0
        self.capture_interval = 5
        self.last_capture_time = None
        self.next_capture_countdown = 0

        # Output directory
        self.session_dir = None
        self.metadata = {
            "session_start": None,
            "roi": None,
            "capture_interval": 5,
            "frames": []
        }

        self.setup_ui()
        self.update_countdown_display()

    def setup_ui(self):
        """Create the enhanced GUI interface"""

        # Modern color palette
        DARK_BG = "#1a1d29"
        ACCENT_BLUE = "#5b9cff"
        ACCENT_GREEN = "#4caf50"
        ACCENT_RED = "#ef5350"
        TEXT_PRIMARY = "#ffffff"
        TEXT_SECONDARY = "#b0b8c4"
        CARD_BG = "#242936"
        BORDER_COLOR = "#2d3142"

        # Set main window background
        self.root.configure(bg=DARK_BG)

        # Header with gradient effect (simulated with frame)
        header = tk.Frame(self.root, bg="#6366f1", pady=25)
        header.pack(fill='x')

        tk.Label(
            header,
            text="🎮 DOS GAME RECORDER",
            font=("Helvetica Neue", 20, "bold"),
            bg="#6366f1",
            fg=TEXT_PRIMARY
        ).pack()

        tk.Label(
            header,
            text="AI Training Dataset Builder",
            font=("Helvetica Neue", 11),
            bg="#6366f1",
            fg="#e0e7ff"
        ).pack(pady=(5, 0))

        # Current Status Section
        status_frame = tk.LabelFrame(
            self.root,
            text="📊 Current Status",
            font=("Helvetica Neue", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            padx=20,
            pady=15,
            relief="flat",
            borderwidth=2,
            highlightbackground=BORDER_COLOR,
            highlightcolor=BORDER_COLOR,
            highlightthickness=1
        )
        status_frame.pack(padx=15, pady=(15, 10), fill='both')

        # Region status
        status_row1 = tk.Frame(status_frame, bg=CARD_BG)
        status_row1.pack(fill='x', pady=5)
        tk.Label(
            status_row1,
            text="Region:",
            font=("Helvetica Neue", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            width=10,
            anchor='w'
        ).pack(side='left')
        self.region_status = tk.Label(
            status_row1,
            text="❌ Not Selected",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=ACCENT_RED,
            anchor='w'
        )
        self.region_status.pack(side='left', fill='x', expand=True)

        # Size status
        status_row2 = tk.Frame(status_frame, bg=CARD_BG)
        status_row2.pack(fill='x', pady=5)
        tk.Label(
            status_row2,
            text="Size:",
            font=("Helvetica Neue", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            width=10,
            anchor='w'
        ).pack(side='left')
        self.size_status = tk.Label(
            status_row2,
            text="--",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            anchor='w'
        )
        self.size_status.pack(side='left', fill='x', expand=True)

        # Interval status
        status_row3 = tk.Frame(status_frame, bg=CARD_BG)
        status_row3.pack(fill='x', pady=5)
        tk.Label(
            status_row3,
            text="Interval:",
            font=("Helvetica Neue", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            width=10,
            anchor='w'
        ).pack(side='left')
        self.interval_status = tk.Label(
            status_row3,
            text="5 seconds",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            anchor='w'
        )
        self.interval_status.pack(side='left', fill='x', expand=True)

        # Recording status
        status_row4 = tk.Frame(status_frame, bg=CARD_BG)
        status_row4.pack(fill='x', pady=5)
        tk.Label(
            status_row4,
            text="Recording:",
            font=("Helvetica Neue", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            width=10,
            anchor='w'
        ).pack(side='left')
        self.recording_status = tk.Label(
            status_row4,
            text="⚫ Stopped",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            anchor='w'
        )
        self.recording_status.pack(side='left', fill='x', expand=True)

        # Step 1: Region Selection
        region_frame = tk.LabelFrame(
            self.root,
            text="① Select Game Area",
            font=("Helvetica Neue", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            padx=20,
            pady=15,
            relief="flat",
            borderwidth=2,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )
        region_frame.pack(padx=15, pady=(10, 10), fill='both')

        self.select_btn = tk.Button(
            region_frame,
            text="📐 SELECT REGION",
            command=self.select_region_clicked,
            bg=ACCENT_BLUE,
            fg=TEXT_PRIMARY,
            font=("Helvetica Neue", 13, "bold"),
            pady=14,
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground="#4a8cff",
            activeforeground=TEXT_PRIMARY
        )
        self.select_btn.pack(fill='x')

        tk.Label(
            region_frame,
            text="Draw a box around the game window",
            font=("Helvetica Neue", 9),
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        ).pack(pady=(8, 0))

        # Step 2: Capture Settings
        settings_frame = tk.LabelFrame(
            self.root,
            text="② Capture Settings",
            font=("Helvetica Neue", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            padx=20,
            pady=15,
            relief="flat",
            borderwidth=2,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )
        settings_frame.pack(padx=15, pady=(10, 10), fill='both')

        tk.Label(
            settings_frame,
            text="Capture interval:",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        ).pack(anchor='w', pady=(0, 8))

        # Dropdown with presets
        self.interval_var = tk.StringVar(value="5 seconds (default)")

        # Configure ttk style for combobox
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "Custom.TCombobox",
            fieldbackground=DARK_BG,
            background=ACCENT_BLUE,
            foreground=TEXT_PRIMARY,
            borderwidth=0
        )

        self.interval_dropdown = ttk.Combobox(
            settings_frame,
            textvariable=self.interval_var,
            values=[
                "1 second (very fast)",
                "3 seconds (fast)",
                "5 seconds (default)",
                "10 seconds (slow)",
                "30 seconds (very slow)",
                "60 seconds (1 minute)",
                "Custom..."
            ],
            state='readonly',
            font=("Helvetica Neue", 10),
            width=25,
            style="Custom.TCombobox"
        )
        self.interval_dropdown.pack(fill='x')
        self.interval_dropdown.bind('<<ComboboxSelected>>', self.on_interval_changed)

        # Custom interval frame (hidden by default)
        self.custom_frame = tk.Frame(settings_frame, bg=CARD_BG)
        tk.Label(
            self.custom_frame,
            text="Enter seconds:",
            font=("Helvetica Neue", 9),
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        ).pack(side='left', padx=(0, 5))
        self.custom_entry = tk.Entry(
            self.custom_frame,
            width=8,
            font=("Helvetica Neue", 10),
            bg=DARK_BG,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief="flat",
            borderwidth=2
        )
        self.custom_entry.pack(side='left', padx=(0, 5))
        tk.Button(
            self.custom_frame,
            text="Apply",
            command=self.apply_custom_interval,
            font=("Helvetica Neue", 9, "bold"),
            bg=ACCENT_GREEN,
            fg=TEXT_PRIMARY,
            pady=4,
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground="#45a049"
        ).pack(side='left')

        # Step 3: Recording
        recording_frame = tk.LabelFrame(
            self.root,
            text="③ Record",
            font=("Helvetica Neue", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            padx=20,
            pady=15,
            relief="flat",
            borderwidth=2,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )
        recording_frame.pack(padx=15, pady=(10, 10), fill='both')

        self.record_btn = tk.Button(
            recording_frame,
            text="▶ START RECORDING",
            command=self.toggle_recording,
            bg=ACCENT_GREEN,
            fg=TEXT_PRIMARY,
            font=("Helvetica Neue", 14, "bold"),
            pady=16,
            state='disabled',
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground="#45a049",
            activeforeground=TEXT_PRIMARY
        )
        self.record_btn.pack(fill='x')

        # Status display
        status_display = tk.Frame(recording_frame, pady=12, bg=CARD_BG)
        status_display.pack(fill='x')

        tk.Label(
            status_display,
            text="Frames captured:",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        ).pack()
        self.counter_label = tk.Label(
            status_display,
            text="0",
            font=("Helvetica Neue", 32, "bold"),
            bg=CARD_BG,
            fg=ACCENT_BLUE
        )
        self.counter_label.pack(pady=(5, 0))

        # Capture indicator with timestamp
        self.capture_flash = tk.Frame(recording_frame, bg=ACCENT_GREEN, height=70)
        self.capture_flash.pack(fill='x', pady=10)
        self.capture_flash.pack_forget()  # Hide initially

        self.capture_indicator = tk.Label(
            self.capture_flash,
            text="",
            font=("Helvetica Neue", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=ACCENT_GREEN
        )
        self.capture_indicator.pack(pady=12)

        # Countdown to next capture
        self.countdown_label = tk.Label(
            recording_frame,
            text="",
            font=("Helvetica Neue", 10),
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        )
        self.countdown_label.pack()

        # Progress bar
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor=DARK_BG,
            background=ACCENT_BLUE,
            borderwidth=0,
            thickness=8
        )
        self.progress = ttk.Progressbar(
            recording_frame,
            mode='determinate',
            length=300,
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress.pack(fill='x', pady=5)
        self.progress.pack_forget()  # Hide initially

        # Footer
        footer = tk.Frame(self.root, bg=DARK_BG, padx=15, pady=15)
        footer.pack(side='bottom', fill='x')

        self.folder_label = tk.Label(
            footer,
            text="📂 Output: Not started",
            font=("Helvetica Neue", 9),
            bg=DARK_BG,
            fg=TEXT_SECONDARY,
            anchor='w'
        )
        self.folder_label.pack(fill='x', pady=(0, 10))

        button_frame = tk.Frame(footer, bg=DARK_BG)
        button_frame.pack(fill='x')

        self.view_folder_btn = tk.Button(
            button_frame,
            text="📁 Open Folder",
            command=self.open_output_folder,
            bg=ACCENT_BLUE,
            fg=TEXT_PRIMARY,
            font=("Helvetica Neue", 10, "bold"),
            pady=10,
            state='disabled',
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground="#4a8cff"
        )
        self.view_folder_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))

        tk.Button(
            button_frame,
            text="✕ Exit",
            command=self.on_exit,
            bg="#3d4254",
            fg=TEXT_SECONDARY,
            font=("Helvetica Neue", 10, "bold"),
            pady=10,
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            activebackground="#4e5468"
        ).pack(side='left', fill='x', expand=True, padx=(5, 0))

    def on_interval_changed(self, event=None):
        """Handle interval dropdown selection"""
        selection = self.interval_var.get()

        if selection == "Custom...":
            self.custom_frame.pack(fill='x', pady=5)
        else:
            self.custom_frame.pack_forget()
            # Parse interval from selection
            interval = int(selection.split()[0])
            self.capture_interval = interval
            self.interval_status.config(text=f"{interval} second{'s' if interval > 1 else ''}")

    def apply_custom_interval(self):
        """Apply custom interval from entry"""
        try:
            interval = int(self.custom_entry.get())
            if 1 <= interval <= 300:
                self.capture_interval = interval
                self.interval_status.config(text=f"{interval} seconds (custom)")
                self.interval_var.set(f"{interval} seconds (custom)")
                self.custom_frame.pack_forget()
                messagebox.showinfo("Success", f"Interval set to {interval} second{'s' if interval > 1 else ''}")
            else:
                messagebox.showwarning("Invalid", "Please enter 1-300 seconds")
        except ValueError:
            messagebox.showwarning("Invalid", "Please enter a valid number")

    def select_region_clicked(self):
        """Handle region selection button click"""
        result = messagebox.showinfo(
            "Ready to Select",
            "After clicking OK:\n\n"
            "1. You'll have 3 SECONDS\n"
            "2. QUICKLY switch to your browser\n"
            "3. A screenshot will be taken\n"
            "4. Draw a box around the game area\n"
            "5. Press SPACE to confirm\n\n"
            "Click OK, then switch to your browser!"
        )

        if result:
            self.countdown_and_capture()

    def countdown_and_capture(self):
        """Show countdown then capture"""
        countdown_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 80, "bold"),
            fg="red",
            bg="yellow"
        )
        countdown_label.place(relx=0.5, rely=0.5, anchor="center")

        def update_countdown(seconds_left):
            if seconds_left > 0:
                countdown_label.config(text=str(seconds_left))
                self.root.after(1000, lambda: update_countdown(seconds_left - 1))
            else:
                countdown_label.config(text="NOW!")
                self.root.after(300, lambda: self.finalize_capture(countdown_label))

        update_countdown(3)

    def finalize_capture(self, countdown_label):
        """Hide window and take screenshot"""
        countdown_label.destroy()
        self.root.withdraw()
        self.root.after(100, self.select_region)

    def select_region(self):
        """Let user draw selection box"""
        try:
            with mss() as sct:
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                img = np.array(screenshot)
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

                roi = cv2.selectROI(
                    "Draw box around GAME AREA (SPACE=confirm, ESC=cancel)",
                    img,
                    fromCenter=False,
                    showCrosshair=True
                )
                cv2.destroyAllWindows()

                self.root.deiconify()

                if roi == (0, 0, 0, 0):
                    messagebox.showwarning("Cancelled", "Region selection cancelled")
                    return

                x, y, w, h = roi
                self.roi = {"top": y, "left": x, "width": w, "height": h}

                self.region_status.config(text="✅ Selected", fg="#4caf50")
                self.size_status.config(text=f"{w}x{h} at ({x},{y})", fg="#ffffff")
                self.record_btn.config(state='normal')

                self.show_preview()

        except Exception as e:
            self.root.deiconify()
            messagebox.showerror("Error", f"Failed to select region: {str(e)}")

    def show_preview(self):
        """Show 3-second preview"""
        try:
            with mss() as sct:
                for _ in range(9):
                    img = sct.grab(self.roi)
                    frame = np.array(img)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                    h, w = frame.shape[:2]
                    cv2.rectangle(frame, (0, 0), (w-1, h-1), (0, 255, 0), 3)
                    cv2.putText(
                        frame,
                        "This will be recorded",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                    cv2.imshow("Preview (3 seconds)", frame)
                    if cv2.waitKey(300) & 0xFF == ord('q'):
                        break

                cv2.destroyAllWindows()
        except Exception as e:
            print(f"Preview error: {e}")

    def toggle_recording(self):
        """Start or stop recording"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        """Begin capture loop"""
        if self.roi is None:
            messagebox.showwarning("No Region", "Please select a region first")
            return

        # Create session directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = f"captures/session_{timestamp}"
        os.makedirs(self.session_dir, exist_ok=True)

        # Initialize metadata
        self.metadata = {
            "session_start": timestamp,
            "roi": self.roi,
            "capture_interval": self.capture_interval,
            "frames": []
        }

        self.is_recording = True
        self.frame_count = 0

        # Update UI
        self.record_btn.config(text="■ STOP RECORDING", bg="#ef5350")
        self.recording_status.config(text="🔴 Recording", fg="#ef5350")
        self.select_btn.config(state='disabled')
        self.interval_dropdown.config(state='disabled')
        self.folder_label.config(text=f"📂 Output: {self.session_dir}")
        self.view_folder_btn.config(state='normal')
        self.progress.pack(fill='x', pady=5)

        # Start capture thread
        self.capture_thread = threading.Thread(target=self.capture_loop, daemon=True)
        self.capture_thread.start()

    def stop_recording(self):
        """Stop capture loop"""
        self.is_recording = False

        # Wait for thread
        if self.capture_thread:
            self.capture_thread.join(timeout=2)

        # Save metadata
        self.save_metadata()

        # Update UI
        self.record_btn.config(text="▶ START RECORDING", bg="#4caf50")
        self.recording_status.config(text="⚫ Stopped", fg="#b0b8c4")
        self.select_btn.config(state='normal')
        self.interval_dropdown.config(state='readonly')
        self.capture_flash.pack_forget()
        self.countdown_label.config(text="")
        self.progress.pack_forget()

        messagebox.showinfo(
            "Recording Complete",
            f"Captured {self.frame_count} frames\n\n"
            f"Saved to:\n{self.session_dir}"
        )

    def capture_loop(self):
        """Main capture loop in background thread"""
        with mss() as sct:
            while self.is_recording:
                try:
                    capture_start = time.time()

                    # Capture frame
                    img = sct.grab(self.roi)
                    frame = np.array(img)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                    # Save frame
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                    filename = f"frame_{self.frame_count:06d}_{timestamp}.jpg"
                    filepath = os.path.join(self.session_dir, filename)
                    cv2.imwrite(filepath, frame)

                    # Update metadata
                    self.metadata["frames"].append({
                        "frame_number": self.frame_count,
                        "filename": filename,
                        "timestamp": timestamp,
                        "size": {"width": self.roi["width"], "height": self.roi["height"]}
                    })

                    self.frame_count += 1
                    self.last_capture_time = datetime.now()

                    # Update UI (thread-safe)
                    self.root.after(0, self.update_capture_ui)

                    # Wait for next interval with countdown updates
                    elapsed = time.time() - capture_start
                    remaining = max(0, self.capture_interval - elapsed)

                    while remaining > 0 and self.is_recording:
                        self.next_capture_countdown = remaining
                        time.sleep(0.1)
                        remaining -= 0.1

                except Exception as e:
                    print(f"Capture error: {e}")
                    break

    def update_capture_ui(self):
        """Update UI after capture (runs in main thread)"""
        self.counter_label.config(text=str(self.frame_count))

        # Show flash indicator
        self.capture_flash.pack(fill='x', pady=10)
        time_str = self.last_capture_time.strftime("%H:%M:%S") if self.last_capture_time else ""
        self.capture_indicator.config(text=f"📸 CAPTURED!\nFrame #{self.frame_count} at {time_str}")

        # Hide flash after 1.5 seconds
        self.root.after(1500, lambda: self.capture_flash.pack_forget())

    def update_countdown_display(self):
        """Update countdown and progress bar"""
        if self.is_recording and self.next_capture_countdown > 0:
            remaining = int(self.next_capture_countdown)
            self.countdown_label.config(text=f"Next capture in: {remaining}s")

            # Update progress bar
            progress_value = ((self.capture_interval - self.next_capture_countdown) / self.capture_interval) * 100
            self.progress['value'] = progress_value
        elif self.is_recording:
            self.countdown_label.config(text="Capturing...")
            self.progress['value'] = 0

        # Continue updating
        self.root.after(100, self.update_countdown_display)

    def open_output_folder(self):
        """Open the captures folder in file manager"""
        if self.session_dir and os.path.exists(self.session_dir):
            system = platform.system()
            try:
                if system == "Darwin":  # macOS
                    subprocess.run(["open", self.session_dir])
                elif system == "Windows":
                    subprocess.run(["explorer", self.session_dir])
                else:  # Linux
                    subprocess.run(["xdg-open", self.session_dir])
            except Exception as e:
                messagebox.showerror("Error", f"Could not open folder: {e}")
        else:
            messagebox.showwarning("No Folder", "No recording session folder yet")

    def save_metadata(self):
        """Save session metadata as JSON"""
        if self.session_dir:
            metadata_path = os.path.join(self.session_dir, "metadata.json")
            with open(metadata_path, 'w') as f:
                json.dump(self.metadata, f, indent=2)

    def on_exit(self):
        """Clean exit"""
        if self.is_recording:
            if messagebox.askyesno("Recording Active", "Stop recording and exit?"):
                self.stop_recording()
                self.root.quit()
        else:
            self.root.quit()

    def run(self):
        """Start the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)
        self.root.mainloop()


if __name__ == "__main__":
    app = DOSGameRecorder()
    app.run()
