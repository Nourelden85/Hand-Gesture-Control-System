import numpy as np
from pynput.keyboard import Controller , Key

# 1. Audio Controller
class AudioController:
    def __init__(self):
        self.Keyboard = Controller()
        self.last_action_time = 0
        self.delay = 0.1

    def volume_control(self, mode):
        if mode == "volume_up":
            self.Keyboard.tap(Key.media_volume_up)
        elif mode == "volume_down":
            self.Keyboard.tap(Key.media_volume_down)

    def toggle_mute(self):
        self.Keyboard.tap(Key.media_volume_mute)


# 2. Shortcut Controller
class ShortcutController:
    def __init__(self):
        self.keyboard= Controller()

    def media_control(self, action):
        """
        action: 'next', 'prev', 'play_pause'
        """
        actions = {
            "next": Key.media_next,
            "prev": Key.media_previous,
            "play_pause": Key.media_play_pause
        }
        if action in actions:
            self.keyboard.tap(actions[action])

    def execute_shortcut(self,shortcut):
        shortcut= shortcut.lower()
        combos = {
            "copy": [Key.ctrl, 'c'],
            "paste": [Key.ctrl, 'v'],
            "undo": [Key.ctrl, 'z'],
            "cut": [Key.ctrl, 'x'],
            "alt+tab": [Key.alt,Key.tab],
            "enter": [Key.enter]
        }      
        if shortcut in combos:
            keys = combos[shortcut]
            for key in keys: self.keyboard.press(key)
            for key in reversed(keys):
                if key != Key.alt: self.keyboard.release(key)
                if key == Key.enter:
                    self.keyboard.release(key)
                    self.keyboard.release(key.alt)
