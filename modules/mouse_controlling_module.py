from pynput.mouse import Button, Controller

class MouseController:
    __slots__ = ["mouse", "clicked"]

    def __init__(self):
        self.mouse = Controller()
        self.clicked = False

    def move(self, x, y):
        self.mouse.position = (int(x), int(y))

    def left_click(self, times=1):
        self.mouse.click(Button.left, times)

    def right_click(self, times=1):
        self.mouse.click(Button.right, times)

    def press(self):
        if not self.clicked:
            self.mouse.press(Button.left)
            self.clicked = True

    def release(self):
        if self.clicked:
            self.mouse.release(Button.left)
            self.clicked = False
