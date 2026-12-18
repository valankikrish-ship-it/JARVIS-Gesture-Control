# JARVIS Gesture Control --- Project Architecture

## 1. Overview

JARVIS Gesture Control is organized as a modular, webcam-driven
computer-vision application. Its conceptual processing flow is:

1.  Capture a frame from the webcam.
2.  Detect a hand and obtain its landmark data.
3.  Interpret the landmark data as a gesture or hand movement.
4.  Apply pause/resume state logic where applicable.
5.  Send the resulting action to the mouse or keyboard control module.
6.  Coordinate the application through the main program and optional
    dashboard.

The diagram below describes the responsibilities suggested by the
project's module layout. It is a conceptual module map, not a verified
call graph.

## 2. High-level architecture

``` mermaid
flowchart TD
    A[Webcam] --> B[main.py]
    B --> C[modules/engine.py]
    C --> D[modules/hand_tracking.py]
    D --> E[Hand landmarks]
    E --> F[modules/gesture_detection.py]
    F --> G[modules/pause_control.py]
    G --> H{Control action}
    H --> I[modules/mouse_control.py]
    H --> J[modules/keyboard_control.py]
    C --> K[dashboard/dashboard.py]
    L[config.py] -. configuration .-> B
    L -. configuration .-> C
    L -. configuration .-> D
    L -. configuration .-> F
```

## 3. Component responsibilities

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  `main.py`                           Application entry point. Starts the
                                      application workflow.

  `config.py`                         Central location for configurable
                                      values.

  `modules/engine.py`                 Coordinates the application's
                                      processing workflow and functional
                                      modules.

  `modules/hand_tracking.py`          Handles hand tracking and landmark
                                      extraction from camera frames.

  `modules/gesture_detection.py`      Interprets hand landmark
                                      information to identify gestures.

  `modules/pause_control.py`          Contains pause/resume control logic
                                      for suspending or resuming
                                      gesture-driven actions.

  `modules/mouse_control.py`          Handles mouse-related computer
                                      control.

  `modules/keyboard_control.py`       Handles keyboard-related computer
                                      control.

  `dashboard/dashboard.py`            Dashboard-related interface or
                                      display functionality.

  `hand_landmarker.task`              MediaPipe task model used for hand
                                      landmark detection.

  `tests/test_gestures.py`            Tests related to gesture-detection
                                      behavior.
  -----------------------------------------------------------------------

## 4. Processing pipeline

### Stage 1 --- Camera input

The webcam provides live image frames to the application.
`camera_test.py` can be used to diagnose camera access separately.

### Stage 2 --- Hand tracking

The hand-tracking component processes frames using the MediaPipe task
model and obtains hand landmark information. The model file is
`hand_landmarker.task`.

### Stage 3 --- Gesture recognition

The gesture-detection component interprets landmark information to
determine which supported gesture or hand movement is present.

### Stage 4 --- Pause/resume state

The pause-control component manages whether gesture-driven actions
should currently be active. This helps prevent unintended computer input
while the system is paused.

### Stage 5 --- Desktop interaction

The control layer separates actions by type: - Mouse-related actions are
handled by `mouse_control.py`. - Keyboard-related actions are handled by
`keyboard_control.py`.

### Stage 6 --- Application coordination and diagnostics

`main.py` starts the application. `engine.py` coordinates the processing
workflow. The dashboard module contains dashboard-related functionality.
`check_setup.py` and `check_speed.py` support setup and performance
checks.

## 5. Repository layout

``` text
JARVIS-Gesture-Control/
├── dashboard/
│   └── dashboard.py          # Dashboard functionality
├── modules/
│   ├── engine.py             # Application workflow coordination
│   ├── gesture_detection.py  # Gesture interpretation
│   ├── hand_tracking.py      # Hand landmark tracking
│   ├── keyboard_control.py   # Keyboard actions
│   ├── mouse_control.py      # Mouse actions
│   └── pause_control.py      # Pause/resume state
├── tests/
│   └── test_gestures.py      # Gesture-related tests
├── config.py                 # Configuration
├── hand_landmarker.task      # Hand landmark model
├── main.py                   # Entry point
├── camera_test.py            # Camera diagnostic
├── check_setup.py            # Setup diagnostic
├── check_speed.py            # Performance diagnostic
├── requirements.txt          # Python dependencies
└── Start_JARVIS.bat          # Windows launcher
```

## 6. Design principles

-   **Modularity:** Tracking, gesture recognition, and computer control
    are separated.
-   **Separation of concerns:** Landmark extraction is distinct from
    gesture interpretation and desktop actions.
-   **Configuration:** Adjustable values are centralized in `config.py`
    where practical.
-   **Testability:** Gesture behavior has a dedicated test location.
-   **Extensibility:** New gesture rules and control actions can be
    added without placing all logic in the entry point.

## 7. Maintenance note

This document is based on the known repository file and module layout.
Before treating it as an exact implementation specification, verify the
actual function calls and data structures in the current source code.
Update the component table, diagram, and processing pipeline whenever
the implementation changes.
