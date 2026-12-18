# JARVIS Gesture Control

A Python-based, real-time hand gesture control system that uses a webcam
and computer vision to interact with the desktop. The project uses
OpenCV and MediaPipe hand-landmark detection, with separate modules for
gesture recognition and computer control.

## Features

-   Real-time webcam input.
-   Hand landmark detection using the MediaPipe Hand Landmarker task
    model.
-   Separate modules for hand tracking, gesture detection, and computer
    control.
-   Mouse-control and keyboard-control modules.
-   Pause/resume control module.
-   Configurable settings in `config.py`.
-   Optional dashboard module.
-   Windows launcher script.
-   Gesture-related tests.

## Project Structure

``` text
JARVIS-Gesture-Control/
├── dashboard/
│   └── dashboard.py
├── modules/
│   ├── engine.py
│   ├── gesture_detection.py
│   ├── hand_tracking.py
│   ├── keyboard_control.py
│   ├── mouse_control.py
│   └── pause_control.py
├── tests/
│   └── test_gestures.py
├── .gitignore
├── README.md
├── ARCHITECTURE.md
├── Start_JARVIS.bat
├── camera_test.py
├── check_setup.py
├── check_speed.py
├── config.py
├── hand_landmarker.task
├── main.py
└── requirements.txt
```

## Requirements

-   Python compatible with the dependencies in `requirements.txt`.
-   A working webcam.
-   The included `hand_landmarker.task` model file.

## Setup

### 1. Clone the repository

``` bash
git clone https://github.com/valankikrish-ship-it/JARVIS-Gesture-Control.git
cd JARVIS-Gesture-Control
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If you use Command Prompt:

``` bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Check the setup

``` bash
python check_setup.py
```

### 5. Run the application

``` bash
python main.py
```

On Windows, you can also double-click `Start_JARVIS.bat`.

## Configuration

Review `config.py` to adjust the project's configurable values. After
changing settings, run the application and test the behavior.

## Troubleshooting

-   **Camera does not open:** Close other applications using the webcam
    and check the camera index/configuration.
-   **Model file error:** Confirm `hand_landmarker.task` exists in the
    project root and that the configured model path points to it.
-   **Missing package:** Activate the virtual environment and run
    `pip install -r requirements.txt`.
-   **Unexpected behavior:** Run `camera_test.py`, `check_setup.py`, or
    `check_speed.py` and inspect the terminal output.

## Tests

Run the tests with:

``` bash
python -m pytest
```

If pytest is not installed:

``` bash
python -m pip install pytest
```

## Updating the repository

After making changes:

``` bash
git add .
git commit -m "Describe your changes"
git push
```

## Future Improvements

-   Add a project demonstration video.
-   Document the exact supported gesture-to-action mappings.
-   Expand automated tests and setup documentation.

## License

No license has been specified yet. Add a `LICENSE` file if you intend to
publish explicit reuse permissions.
