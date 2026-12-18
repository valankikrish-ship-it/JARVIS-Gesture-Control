import time

import cv2

import config

BACKENDS = {"DSHOW": cv2.CAP_DSHOW, "MSMF": cv2.CAP_MSMF}

for name, backend in BACKENDS.items():
    for fmt in ("default", "MJPG"):
        camera = cv2.VideoCapture(config.CAMERA_INDEX, backend)
        if fmt == "MJPG":
            camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        camera.set(cv2.CAP_PROP_FPS, 30)

        for _ in range(20):  # warm up
            camera.read()

        start = time.perf_counter()
        frames = [camera.read() for _ in range(60)]
        seconds = time.perf_counter() - start
        good = [frame for ok, frame in frames if ok]

        if good:
            height, width = good[-1].shape[:2]
            print(f"{name:6} {fmt:8} {len(good) / seconds:5.1f} FPS  "
                  f"{width}x{height}  brightness {good[-1].mean():.0f}")
        else:
            print(f"{name:6} {fmt:8} failed")
        camera.release()