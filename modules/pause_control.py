import config
from modules.gesture_detection import (is_finger_up, little_is_straight,
                                       pinch_ratio)

FINGERS = [(8, 6), (12, 10), (16, 14), (20, 18)]


def is_fist(points):
    return not any(is_finger_up(points, tip, joint) for tip, joint in FINGERS)


def is_open_palm(points):
    all_up = all(is_finger_up(points, tip, joint) for tip, joint in FINGERS)
    return (all_up and little_is_straight(points)
            and pinch_ratio(points) > config.PINCH_FREEZE)


class PauseController:
    def __init__(self):
        self.paused = False
        self.since = None  # when the current gesture started

    def cancel(self):
        self.since = None

    def update(self, points, now):
        """Return True if all actions must be blocked."""
        fist = is_fist(points)
        wanted = is_open_palm(points) if self.paused else fist
        hold = config.RESUME_HOLD if self.paused else config.PAUSE_HOLD

        if not wanted:
            self.since = None
        elif self.since is None:
            self.since = now
        elif now - self.since >= hold:
            self.paused = not self.paused
            self.since = None

        return self.paused or fist