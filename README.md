# Hand Gesture Control

A real-time computer vision application built with Python, OpenCV, and MediaPipe that detects hand landmarks and translates hand gestures into mouse actions, system controls, and view management commands.

## Features

- **Real-Time Hand Tracking:** Detects single or dual hands, extracts 21 3D/2D landmarks per hand, identifies handedness (`Left` / `Right`), and tracks individual finger states (`up` / `down`).

- **Mouse Control:** Maps hand movements and finger gestures to cursor navigation and click actions.

- **System Control:** Executes OS-level actions through predefined hand gestures.

- **View Control:** Handles screen/window or zoom/navigation view adjustments based on hand gestures.

- **Modular Architecture:** Separates hand tracking from action controllers so new gestures and modules can be added easily.

## Project Structure

```
Hand-Gesture/
├── main.py                              # Application entry point and main video processing loop
├── requirements.txt                     # Python dependencies
└── modules/
    ├── hand_tracking_module.py          # MediaPipe hand detection, landmark extraction & finger state logic
    ├── mouse_controlling_module.py      # Cursor movement and mouse click actions
    ├── system_controlling_module.py     # System-level controls and shortcuts
    └── view_controlling_module.py       # View navigation and display controls

```

## Prerequisites

- Python 3.10 or higher

- A working webcam

- OS permissions enabled for mouse/keyboard automation (if prompted on Windows/macOS/Linux)

## Installation

1. **Clone the repository:**

   ```
   git clone https://github.com/YOUR_USERNAME/hand-gesture-control.git
   cd hand-gesture-control

   ```

2. **Create and activate a virtual environment (recommended):**

   ```
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate

   ```

3. **Install dependencies:**

   ```
   pip install -r requirements.txt

   ```

## Usage

Run the main script to start the webcam feed and gesture recognition:

```
python main.py

```

- Ensure your hand is clearly visible within the camera frame with adequate lighting.

- Press `q` (or `Esc`, depending on your exit key binding in `main.py`) to close the application window.

## How It Works

1. **Frame Capture:** `main.py` captures live frames from the webcam using OpenCV.

2. **Landmark Detection:** `HandTracker` in `modules/hand_tracking_module.py` processes each frame via MediaPipe Hands to locate 21 hand landmarks and determine which fingers are raised.

3. **Gesture Mapping:** Extracted landmark coordinates, finger states, and inter-finger distances are passed to the respective controller modules (`mouse_controlling_module.py`, `system_controlling_module.py`, and `view_controlling_module.py`) to trigger actions.

## Contributing

Contributions, issues, and feature requests are welcome. Feel free to fork the repository and submit a pull request.
