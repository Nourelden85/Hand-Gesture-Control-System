from pynput.mouse import Controller as MouseController
from pynput.keyboard import Controller as KeyboardController, Key

class ViewController:
    __slots__ = ["mouse", "keyboard", "scroll_amount"]

    def __init__(self, scroll_amount=1):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.scroll_amount = scroll_amount

    def scroll(self, direction):
        """
        direction:
            "up"   → scroll up
            "down" → scroll down
        """
        step = self.scroll_amount if direction == "up" else -self.scroll_amount
        self.mouse.scroll(0, step)

    def zoom(self, mode):
        """
        mode:
            "in"  → zoom in
            "out" → zoom out
        """
        step = self.scroll_amount if mode == "in" else -self.scroll_amount
        with self.keyboard.pressed(Key.ctrl):
            self.mouse.scroll(0, step)
