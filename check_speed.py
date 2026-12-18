"""Measure which part of JARVIS limits the FPS. It does not control the mouse."""
import time

import cv2

import config
from modules.hand_tracking import HandTracker

FRAMES = 100


def main():
    camera = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_MSMF)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    if not camera.isOpened():
        print("Could not open the webcam.")
        return

    tracker = None
    try:
        tracker = HandTracker(config.MODEL_PATH, config.DETECTION_CONFIDENCE,
                              config.TRACKING_CONFIDENCE)
        for _ in range(20):  # let the camera warm up
            camera.read()

        print("Keep your hand in view...")
        read_time = detect_time = 0.0
        found = count = 0
        for _ in range(FRAMES):
            start = time.perf_counter()
            ok, frame = camera.read()
            middle = time.perf_counter()
            if not ok:
                break
            found += tracker.find_hand(cv2.flip(frame, 1)) is not None
            detect_time += time.perf_counter() - middle
            read_time += middle - start
            count += 1

        if count:
            print(f"Camera read   : {1000 * read_time / count:.1f} ms")
            print(f"Hand detection: {1000 * detect_time / count:.1f} ms")
            print(f"FPS (no GUI)  : {count / (read_time + detect_time):.1f}")
            print(f"Hand found in : {found}/{count} frames")
    finally:
        camera.release()
        if tracker:
            tracker.close()


if __name__ == "__main__":
    main()
