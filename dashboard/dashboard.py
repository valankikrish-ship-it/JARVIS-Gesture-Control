import ctypes
import time
import tkinter as tk

import cv2
import pyautogui
from PIL import Image, ImageTk

import config
from modules.engine import GestureEngine
from modules.hand_tracking import HandTracker

BG, PANEL = "#070b14", "#0f1726"
CYAN, BLUE, TEXT, DIM = "#22d3ee", "#2563eb", "#e5f4ff", "#7c8aa5"
FIELDS = ["Hand", "Gesture", "Mouse", "Click", "Scroll", "State",
          "Last action", "Sensitivity", "FPS"]
VK_ESCAPE = 0x1B


def escape_pressed():
    return bool(ctypes.windll.user32.GetAsyncKeyState(VK_ESCAPE) & 0x8001)


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.camera = self.tracker = self.engine = self.job = None
        self.fps, self.last_time = 0.0, 0.0
        self.values = {}

        root.title("JARVIS - Gesture Control")
        root.configure(bg=BG)
        root.resizable(False, False)
        self._build()
        root.bind("<KeyPress>", self.on_key)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.show_blank()

    def _button(self, parent, text, command, colour=BLUE):
        return tk.Button(parent, text=text, command=command, bg=colour,
                         fg="white", activebackground=CYAN, relief="flat",
                         font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _build(self):
        tk.Label(self.root, text="J.A.R.V.I.S", bg=BG, fg=CYAN,
                 font=("Consolas", 22, "bold")).grid(
                     row=0, column=0, columnspan=2, pady=(10, 4))

        self.video = tk.Label(self.root, bg="black", highlightthickness=2,
                              highlightbackground=CYAN)
        self.video.grid(row=1, column=0, padx=12, pady=8)

        panel = tk.Frame(self.root, bg=PANEL, padx=14, pady=10)
        panel.grid(row=1, column=1, sticky="ns", padx=(0, 12), pady=8)

        for row, name in enumerate(FIELDS):
            tk.Label(panel, text=name.upper(), bg=PANEL, fg=DIM,
                     font=("Segoe UI", 9)).grid(row=row, column=0,
                                                sticky="w", pady=4)
            value = tk.Label(panel, text="-", bg=PANEL, fg=TEXT, width=13,
                             anchor="e", font=("Consolas", 11, "bold"))
            value.grid(row=row, column=1, sticky="e")
            self.values[name] = value

        buttons = tk.Frame(self.root, bg=BG)
        buttons.grid(row=2, column=0, columnspan=2, pady=(0, 12))

        self.start_button = self._button(buttons, "START", self.start)
        self.stop_button = self._button(buttons, "STOP", self.stop, "#b91c1c")
        self.control_button = self._button(buttons, "ENABLE CONTROL (M)",
                                           self.toggle_control)
        minus = self._button(buttons, "Sens -", lambda: self.sensitivity(-0.1))
        plus = self._button(buttons, "Sens +", lambda: self.sensitivity(0.1))
        for button in (self.start_button, self.stop_button,
                       self.control_button, minus, plus):
            button.pack(side="left", padx=4, ipadx=8, ipady=3)

        self.on_top = tk.BooleanVar(value=False)
        tk.Checkbutton(buttons, text="Keep on top", variable=self.on_top,
                       command=lambda: self.root.attributes(
                           "-topmost", self.on_top.get()),
                       bg=BG, fg=TEXT, selectcolor=PANEL,
                       activebackground=BG).pack(side="left", padx=8)

        self.message = tk.Label(self.root, text="Press START  |  ESC stops",
                                bg=BG, fg=DIM)
        self.message.grid(row=3, column=0, columnspan=2, pady=(0, 8))
        self.set_running(False)

    def set_running(self, running):
        self.start_button.config(state="disabled" if running else "normal")
        self.stop_button.config(state="normal" if running else "disabled")
        self.control_button.config(state="normal" if running else "disabled",
                                   text="ENABLE CONTROL (M)")

    def show_image(self, image):
        self.photo = ImageTk.PhotoImage(image)  # keep a reference
        self.video.config(image=self.photo)

    def show_blank(self):
        self.show_image(Image.new("RGB", (config.FRAME_WIDTH,
                                          config.FRAME_HEIGHT), "black"))
        for label in self.values.values():
            label.config(text="-", fg=TEXT)

    def start(self):
        if self.camera:
            return
        try:
            self.camera = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_MSMF)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
            if not self.camera.isOpened():
                raise RuntimeError("Could not open the webcam.")
            self.tracker = HandTracker(config.MODEL_PATH,
                                       config.DETECTION_CONFIDENCE,
                                       config.TRACKING_CONFIDENCE)
            self.engine = GestureEngine()  # control always starts OFF
        except Exception as error:
            self.stop(f"Start failed: {error}")
            return
        escape_pressed()  # clear any earlier ESC press
        self.last_time = time.monotonic()
        self.set_running(True)
        self.message.config(text="Running  |  ESC stops")
        self.update_frame()

    def stop(self, message="Stopped"):
        if self.job:
            self.root.after_cancel(self.job)
        if self.camera:
            self.camera.release()
        if self.tracker:
            self.tracker.close()
        self.camera = self.tracker = self.engine = self.job = None
        self.set_running(False)
        self.show_blank()
        self.message.config(text=message)

    def update_frame(self):
        self.job = None
        if escape_pressed():
            self.stop("Stopped with ESC")
            return
        try:
            self.process_frame()
        except pyautogui.FailSafeException:
            self.stop("Emergency stop: cursor reached a screen corner")
        except Exception as error:
            self.stop(f"Error: {error}")
        else:
            self.job = self.root.after(5, self.update_frame)

    def process_frame(self):
        ok, frame = self.camera.read()
        if not ok:
            raise RuntimeError("Could not read from the webcam.")

        frame = cv2.flip(frame, 1)
        height, width = frame.shape[:2]
        points = self.tracker.find_hand(frame)
        now = time.monotonic()
        status = self.engine.process(points, now, width, height)

        left, top, right, bottom = self.engine.mouse.control_box(width, height)
        cv2.rectangle(frame, (left, top), (right, bottom), (238, 211, 34), 2)
        if points:
            self.tracker.draw(frame, points)
        anchor = self.engine.scroller.anchor
        if anchor is not None:
            cv2.line(frame, (0, anchor), (width, anchor), (0, 255, 255), 1)

        instant = 1 / max(now - self.last_time, 0.001)
        self.fps = 0.9 * self.fps + 0.1 * instant  # smoothed
        self.last_time = now
        status["FPS"] = f"{self.fps:.0f}"

        colours = {"ACTIVE": "#4ade80", "PAUSED": "#fbbf24"}
        for name, text in status.items():
            self.values[name].config(text=text, fg=colours.get(text, TEXT))

        self.show_image(Image.fromarray(
            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))

    def toggle_control(self):
        if self.engine:
            self.engine.toggle()
            action = "DISABLE" if self.engine.enabled else "ENABLE"
            self.control_button.config(text=f"{action} CONTROL (M)")

    def sensitivity(self, step):
        if self.engine:
            self.engine.change_sensitivity(step)

    def on_key(self, event):
        key = event.char.lower()
        if key == "m":
            self.toggle_control()
        elif key in ("+", "="):
            self.sensitivity(0.1)
        elif key == "-":
            self.sensitivity(-0.1)

    def close(self):
        self.stop()
        self.root.destroy()


def run():
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()