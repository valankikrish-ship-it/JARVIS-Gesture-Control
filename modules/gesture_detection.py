import math
from collections import deque

import config


def is_finger_up(points, tip, middle_joint):
    wrist = points[0]
    return math.dist(points[tip], wrist) > math.dist(points[middle_joint], wrist)


def is_index_up(points):
    return is_finger_up(points, 8, 6)


def other_fingers_open(points):
    fingers = [(12, 10), (16, 14), (20, 18)]
    return sum(is_finger_up(points, tip, joint) for tip, joint in fingers) >= 2


def pinch_ratio(points):
    palm = max(math.dist(points[0], points[9]), 1)
    return math.dist(points[4], points[8]) / palm


def little_is_straight(points):
    """1.0 means perfectly straight; bending lowers the value."""
    length = sum(math.dist(points[i], points[i + 1]) for i in (17, 18, 19))
    return math.dist(points[17], points[20]) / max(length, 1) > config.LITTLE_STRAIGHT


def get_pose(points):
    """Return 'scroll', 'swipe' or None."""
    index = is_finger_up(points, 8, 6)
    middle = is_finger_up(points, 12, 10)
    ring = is_finger_up(points, 16, 14)
    little = is_finger_up(points, 20, 18)

    if index and middle and not ring and not little:
        return "scroll"
    if index and middle and ring and not (little and little_is_straight(points)):
        return "swipe"
    return None


class PoseStabilizer:
    def __init__(self):
        self._clear()

    def _clear(self):
        self.active = None
        self.candidate = None
        self.count = 0
        self.lost = 0

    def reset(self):
        """Called when there is no hand. Swipe mode survives a short loss."""
        if self.active == "swipe" and self.lost < 6:
            self.lost += 1
        else:
            self._clear()

    def update(self, pose):
        self.lost = 0
        if pose == self.active:
            self.candidate, self.count = None, 0
            return self.active
        if pose != self.candidate:
            self.candidate, self.count = pose, 0
        self.count += 1

        if pose is not None:
            needed = config.POSE_FRAMES
        elif self.active == "swipe":
            needed = config.SWIPE_HOLD_FRAMES
        else:
            needed = config.POSE_RELEASE_FRAMES

        if self.count >= needed:
            self.active, self.candidate, self.count = pose, None, 0
        return self.active


class Scroller:
    def __init__(self):
        self.reset()

    def reset(self):
        self.anchor = None

    def update(self, y):
        """Farther from the line = faster. Positive means up."""
        if self.anchor is None:
            self.anchor = y
        offset = self.anchor - y
        extra = abs(offset) - config.SCROLL_DEAD_ZONE
        if extra <= 0:
            return 0
        distance = min(extra / (config.SCROLL_RANGE - config.SCROLL_DEAD_ZONE), 1)
        # Squaring gives fine control nearby and a big boost far away
        speed = config.SCROLL_MIN + (config.SCROLL_MAX - config.SCROLL_MIN) * distance ** 2
        return int(speed) if offset > 0 else -int(speed)


class SwipeDetector:
    def __init__(self):
        self.history = deque()
        self.last_swipe = float("-inf")

    def reset(self):
        pass  # old positions expire by time in update()

    def update(self, point, now):
        """Return 'left', 'right' or None."""
        if now - self.last_swipe < config.SWIPE_COOLDOWN:
            self.history.clear()
            return None

        self.history.append((now, point[0], point[1]))
        while now - self.history[0][0] > config.SWIPE_TIME:
            self.history.popleft()

        dx = point[0] - self.history[0][1]
        dy = point[1] - self.history[0][2]
        if abs(dx) >= config.SWIPE_DISTANCE and abs(dy) < abs(dx) * 0.8:
            self.last_swipe = now
            self.history.clear()
            return "right" if dx > 0 else "left"
        return None


class PinchDetector:
    def __init__(self):
        self.reset()

    def reset(self):
        self.armed = False
        self.held = False
        self.frames = 0
        self.pending = None

    def update(self, ratio, allowed, now):
        """Return 'pending', 'single', 'double' or None."""
        if (self.pending is not None
                and now - self.pending > config.DOUBLE_CLICK_TIME):
            self.pending = None
            return "double"

        if ratio > config.PINCH_OFF:
            self.armed, self.held, self.frames = True, False, 0
            return None
        if not self.armed or self.held:
            return None

        if ratio < config.PINCH_ON and allowed:
            self.frames += 1
        else:
            self.frames = 0

        needed = 1 if self.pending is not None else config.PINCH_FRAMES
        if self.frames < needed:
            return None

        self.held = True
        self.frames = 0
        if self.pending is not None:
            self.pending = None
            return "single"
        self.pending = now
        return "pending"