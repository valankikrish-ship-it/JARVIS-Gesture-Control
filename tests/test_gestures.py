import unittest

import config
from modules.gesture_detection import (PinchDetector, Scroller, SwipeDetector,
                                       get_pose)
from modules.pause_control import PauseController, is_fist, is_open_palm


def make_hand(index, middle, ring, little):
    """Build 21 fake landmarks. True means that finger is raised."""
    points = [(200, 320)] * 21
    points[0] = (320, 400)  # wrist
    fingers = zip((5, 9, 13, 17), (280, 310, 340, 370),
                  (index, middle, ring, little))
    for base, x, up in fingers:
        heights = (300, 260, 230, 200) if up else (300, 270, 300, 330)
        for step, y in enumerate(heights):
            points[base + step] = (x, y)
    return points


FIST = make_hand(False, False, False, False)
PALM = make_hand(True, True, True, True)
OPEN = config.PINCH_OFF + 0.1
CLOSED = config.PINCH_ON - 0.1


class PoseTests(unittest.TestCase):
    def test_poses(self):
        self.assertEqual(get_pose(make_hand(True, True, False, False)), "scroll")
        self.assertEqual(get_pose(make_hand(True, True, True, False)), "swipe")
        self.assertIsNone(get_pose(PALM))
        self.assertIsNone(get_pose(FIST))

    def test_fist_and_palm(self):
        self.assertTrue(is_fist(FIST))
        self.assertFalse(is_fist(PALM))
        self.assertTrue(is_open_palm(PALM))
        self.assertFalse(is_open_palm(FIST))


class PinchTests(unittest.TestCase):
    def pinch(self, detector, start):
        """Hold a pinch for several frames and collect the events."""
        events = [detector.update(CLOSED, True, start + i * 0.05)
                  for i in range(5)]
        return [event for event in events if event]

    def test_one_pinch_gives_double_click(self):
        detector = PinchDetector()
        detector.update(OPEN, True, 0)
        self.assertEqual(self.pinch(detector, 0.1), ["pending"])
        later = 0.2 + config.DOUBLE_CLICK_TIME
        self.assertEqual(detector.update(OPEN, True, later), "double")

    def test_two_pinches_give_single_click(self):
        detector = PinchDetector()
        detector.update(OPEN, True, 0)
        self.pinch(detector, 0.1)
        detector.update(OPEN, True, 0.4)
        self.assertEqual(self.pinch(detector, 0.5), ["single"])

    def test_blocked_pinch_does_nothing(self):
        detector = PinchDetector()
        detector.update(OPEN, True, 0)
        for i in range(5):
            self.assertIsNone(detector.update(CLOSED, False, 0.1 * i))

    def test_pinch_needs_open_hand_first(self):
        self.assertEqual(self.pinch(PinchDetector(), 0), [])


class MovementTests(unittest.TestCase):
    def test_scroll_direction_and_speed(self):
        scroller = Scroller()
        self.assertEqual(scroller.update(240), 0)
        near = scroller.update(240 - config.SCROLL_DEAD_ZONE - 20)
        far = scroller.update(240 - config.SCROLL_RANGE)
        self.assertTrue(0 < near < far)
        self.assertLess(scroller.update(240 + config.SCROLL_RANGE), 0)

    def test_swipe_and_cooldown(self):
        swipe = SwipeDetector()
        end = 100 + config.SWIPE_DISTANCE
        swipe.update((100, 240), 0)
        self.assertEqual(swipe.update((end, 240), 0.2), "right")
        self.assertIsNone(swipe.update((100, 240), 0.4))

    def test_pause_then_resume(self):
        pause = PauseController()
        pause.update(FIST, 0)
        pause.update(FIST, config.PAUSE_HOLD + 0.1)
        self.assertTrue(pause.paused)
        pause.update(PALM, 5)
        pause.update(PALM, 5.1 + config.RESUME_HOLD)
        self.assertFalse(pause.paused)


if __name__ == "__main__":
    unittest.main()
