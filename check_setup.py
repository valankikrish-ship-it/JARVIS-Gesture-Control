import sys
from importlib.metadata import version

import cv2
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

print("Python    :", sys.version.split()[0])
print("OpenCV    :", cv2.__version__)
print("MediaPipe :", version("mediapipe"))
print("NumPy     :", np.__version__)

# Load the model to prove the detector really works
options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="hand_landmarker.task"),
    num_hands=1,
)
with vision.HandLandmarker.create_from_options(options):
    print("Hand detector: OK")

print("Stage 1 successful!")