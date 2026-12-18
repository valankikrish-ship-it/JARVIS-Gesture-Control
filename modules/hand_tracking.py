import time

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Pairs of landmark IDs to join with lines
CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),          # index
    (5, 9), (9, 10), (10, 11), (11, 12),     # middle
    (9, 13), (13, 14), (14, 15), (15, 16),   # ring
    (13, 17), (17, 18), (18, 19), (19, 20),  # little
    (0, 17),                                 # palm edge
]


class HandTracker:
    def __init__(self, model_path, detection_conf, tracking_conf):
        options = vision.HandLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=model_path),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.last_timestamp = 0

    def find_hand(self, frame):
        """Return 21 (x, y) pixel points, or None if there is no hand."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # VIDEO mode needs a timestamp that always increases
        now = int(time.monotonic() * 1000)
        self.last_timestamp = max(now, self.last_timestamp + 1)
        result = self.detector.detect_for_video(image, self.last_timestamp)

        if not result.hand_landmarks:
            return None

        # MediaPipe gives 0-1 values, so convert them to pixels
        height, width = frame.shape[:2]
        return [(int(p.x * width), int(p.y * height))
                for p in result.hand_landmarks[0]]

    def draw(self, frame, points):
        for start, end in CONNECTIONS:
            cv2.line(frame, points[start], points[end], (255, 200, 0), 2)

        for index, (x, y) in enumerate(points):
            cv2.circle(frame, (x, y), 4, (255, 255, 255), -1)
            cv2.putText(frame, str(index), (x + 5, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)

    def close(self):
        self.detector.close()