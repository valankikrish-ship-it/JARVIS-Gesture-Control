import config
from modules.gesture_detection import (PinchDetector, PoseStabilizer, Scroller,
                                       SwipeDetector, get_pose, is_index_up,
                                       other_fingers_open, pinch_ratio)
from modules.keyboard_control import switch_tab
from modules.mouse_control import MouseController
from modules.pause_control import PauseController, is_fist, is_open_palm


def describe(points, ratio):
    """Name of the gesture currently seen."""
    if is_fist(points):
        return "Fist"
    if ratio < config.PINCH_ON:
        return "Pinch"
    pose = get_pose(points)
    if pose == "scroll":
        return "Two fingers"
    if pose == "swipe":
        return "Three fingers"
    if is_open_palm(points):
        return "Open palm"
    return "Pointing" if is_index_up(points) else "Hand"


class GestureEngine:
    def __init__(self):
        self.mouse = MouseController(config.SENSITIVITY, config.SMOOTHING,
                                     config.CONTROL_CENTER_Y,
                                     config.EDGE_PADDING)
        self.pinch = PinchDetector()
        self.stabilizer = PoseStabilizer()
        self.scroller = Scroller()
        self.swipe = SwipeDetector()
        self.pause = PauseController()
        self.enabled = False
        self.click, self.click_time = "Idle", 0
        self.action, self.action_time = "-", 0

    def toggle(self):
        self.enabled = not self.enabled
        self.pause.paused = False
        self.pause.cancel()
        self._reset_gestures()
        self.mouse.reset()

    def change_sensitivity(self, step):
        value = self.mouse.sensitivity + step
        self.mouse.sensitivity = min(max(value, config.MIN_SENSITIVITY),
                                     config.MAX_SENSITIVITY)

    def _reset_gestures(self):
        self.pinch.reset()
        self.stabilizer.reset()
        self.scroller.reset()
        self.swipe.reset()

    def process(self, points, now, width, height):
        """Perform actions for this frame and return the status."""
        gesture, scroll = "No hand", "Idle"
        moving = blocked = False
        ratio = None
        if points:
            ratio = pinch_ratio(points)
            gesture = describe(points, ratio)

        if points and self.enabled:
            blocked = self.pause.update(points, now)
        else:
            self.pause.cancel()

        if points and self.enabled and not blocked:
            raw = get_pose(points) if ratio > config.PINCH_FREEZE else None
            pose = self.stabilizer.update(raw)

            if pose == "scroll":
                self.pinch.reset()
                self.swipe.reset()
                amount = self.scroller.update(points[9][1])
                scroll = "Ready"
                if amount:
                    self.mouse.scroll(amount)
                    scroll = "Up" if amount > 0 else "Down"
            elif pose == "swipe":
                self.pinch.reset()
                self.scroller.reset()
                direction = self.swipe.update(points[9], now)
                if direction:
                    switch_tab(direction)
                    self.action = f"Swipe {direction}"
                    self.action_time = now
            else:
                self.scroller.reset()
                self.swipe.reset()
                event = self.pinch.update(ratio, other_fingers_open(points), now)
                if event:
                    self.mouse.click(event)
                    names = {"pending": "Waiting...", "single": "Single click",
                             "double": "Double click"}
                    self.click, self.click_time = names[event], now
                elif (raw is None and ratio > config.PINCH_FREEZE
                      and is_index_up(points)):
                    self.mouse.move(points[8], width, height)
                    moving = True
        else:
            self._reset_gestures()

        if not moving:
            self.mouse.reset()
        if now - self.click_time > 1:
            self.click = "Idle"
        if now - self.action_time > 1:
            self.action = "-"

        if not self.enabled:
            mouse_state, state = "Off", "Control off"
        elif self.pause.paused:
            mouse_state, state = "Blocked", "PAUSED"
        else:
            mouse_state = "Moving" if moving else "Ready"
            state = "ACTIVE"

        return {
            "Hand": "Detected" if points else "Not detected",
            "Gesture": gesture,
            "Mouse": mouse_state,
            "Click": self.click,
            "Scroll": scroll,
            "State": state,
            "Last action": self.action,
            "Sensitivity": f"{self.mouse.sensitivity:.1f}",
        }