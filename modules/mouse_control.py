import math

import pyautogui

import config

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0


class MouseController:
    def __init__(self, sensitivity, smoothing, center_y, padding):
        self.screen_w, self.screen_h = pyautogui.size()
        self.sensitivity = sensitivity
        self.smoothing = smoothing
        self.center_y = center_y
        self.padding = padding
        self.position = None
        self.click_position = None

    def control_box(self, frame_w, frame_h):
        box_w = frame_w / self.sensitivity
        box_h = frame_h / self.sensitivity
        left = (frame_w - box_w) / 2
        top = frame_h * self.center_y - box_h / 2
        return int(left), int(top), int(left + box_w), int(top + box_h)

    def move(self, point, frame_w, frame_h):
        left, top, right, bottom = self.control_box(frame_w, frame_h)
        ratio_x = min(max((point[0] - left) / (right - left), 0), 1)
        ratio_y = min(max((point[1] - top) / (bottom - top), 0), 1)

        pad = self.padding
        target_x = pad + ratio_x * (self.screen_w - 1 - 2 * pad)
        target_y = pad + ratio_y * (self.screen_h - 1 - 2 * pad)

        if self.position is None:
            self.position = tuple(pyautogui.position())

        x, y = self.position
        distance = math.hypot(target_x - x, target_y - y)
        if distance < config.DEAD_ZONE:
            return

        speed = min(distance / config.FAST_DISTANCE, 1)
        alpha = self.smoothing + (config.MAX_SMOOTHING - self.smoothing) * speed
        x += (target_x - x) * alpha
        y += (target_y - y) * alpha
        self.position = (x, y)
        pyautogui.moveTo(round(x), round(y))

    def click(self, kind):
        if kind == "pending":
            self.click_position = tuple(pyautogui.position())
        elif kind == "double":
            pyautogui.doubleClick(*self.click_position)
        elif kind == "single":
            pyautogui.click(*self.click_position)

    def scroll(self, amount):
        pyautogui.scroll(amount)

    def reset(self):
        self.position = None