# JARVIS - Gesture-Controlled Computer

Control a Windows PC with hand gestures using only the laptop webcam.

Built with Python 3.14, MediaPipe (Tasks API), OpenCV, PyAutoGUI, Tkinter and Pillow.

Requires Windows and a webcam. Clone the repository, then open the folder in a terminal.

## Setup (PowerShell, inside the project folder)

    py -3.14 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task" -OutFile "hand_landmarker.task"

## Run

    python main.py

Press START, then ENABLE CONTROL (or M). Control is off at start.

## Gestures

| Gesture | Action |
|---|---|
| Index finger up | Move cursor |
| One thumb-index pinch | Double-click (after a short wait) |
| Two pinches | Single click |
| Index + middle up | Scroll; farther from the line is faster |
| Index + middle + ring up, move sideways | Right: next tab. Left: previous tab |
| Fist (hold) | Pause |
| Open palm (hold) | Resume |

## Keys and safety

- M: control on/off (dashboard selected)
- + / -: sensitivity (dashboard selected)
- ESC: stop, from any window
- Push the physical mouse into a screen corner during control: emergency stop

## Performance

The camera uses the MSMF backend. On the development laptop, FPS rose from about 17 (DSHOW) to 31-32.

## Limitations

Results depend on lighting. One hand only. Windows only.

## Tests

    python -m unittest discover -s tests -v

The tests use fake hand landmarks. They do not use the camera or move the mouse.

## Structure

    main.py                 starts the dashboard
    config.py               all tunable values
    dashboard/dashboard.py  window, camera loop, buttons
    modules/                tracking, gestures, mouse, keyboard, pause, engine
    tests/                  gesture logic tests
    check_speed.py          measures camera and detection time
