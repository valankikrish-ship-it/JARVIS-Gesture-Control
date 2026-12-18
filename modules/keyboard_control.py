import pyautogui


def switch_tab(direction):
    """'left' = previous tab, 'right' = next tab."""
    if direction == "left":
        pyautogui.hotkey("ctrl", "shift", "tab")
    elif direction == "right":
        pyautogui.hotkey("ctrl", "tab")