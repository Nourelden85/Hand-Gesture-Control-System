import tkinter as tk

import cv2
import threading
import math
import numpy as np

from pyautogui import size, hotkey
from modules.hand_tracking_module import HandTracker
from modules.mouse_controlling_module import MouseController
from modules.view_controlling_module import ViewController
from modules.system_controlling_module import AudioController, ShortcutController

class RoboTechApp:
    def __init__(self, window):
        self.window = window
        self.window.title("ROBOTECH CONTROL CENTER")
        
        self.screen_w, self.screen_h = size()
        self.window.geometry(f"{self.screen_w}x{self.screen_h}")
        self.window.configure(bg="#050509")
        self.window.attributes('-fullscreen', True)

        self.is_running = False
        self.angle = 0  

        self.hand_tracker = HandTracker()
        self.mouse_controller = MouseController()
        self.view_controller = ViewController()
        self.audio_controller = AudioController()
        self.shortcut_controller = ShortcutController()

        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, 640)
        self.cap.set(4, 480)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1) 

        self._build_ui()
        self._animate()


    def _build_ui(self):
        self.canvas = tk.Canvas(self.window, width=self.screen_w, height=self.screen_h, 
                               bg="#050509", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.cx, self.cy = self.screen_w // 2, self.screen_h // 2

        for i in range(4):
            r = 200 + (i * 100)
            self.canvas.create_oval(self.cx-r, self.cy-r, self.cx+r, self.cy+r, outline="#1e3a8a", width=2)

        self.canvas.create_text(self.cx, self.cy - 100, text="RoboTech", fill="white", font=("Impact", 80))
        self.status_text = self.canvas.create_text(self.cx, self.cy + 150, text="READY TO LAUNCH", 
                                                 fill="#3b82f6", font=("Arial", 16, "italic"))

        self.icons = ['⚙️', '🤖', '⚡', '💡', '🔧', '📡', '🎯', '🔬']
        self.icon_objects = [self.canvas.create_text(0, 0, text=icon, fill="#3b82f6", font=("Arial", 40)) for icon in self.icons]

        self.start_btn = tk.Button(self.window, text="START TRACKING", command=self.start_tracking,
                                   bg="#1e3a8a", fg="white", font=("Arial", 22, "bold"),
                                   padx=50, pady=15, relief="flat", cursor="hand2",
                                   activebackground="#3b82f6")
        self.canvas.create_window(self.cx, self.cy + 50, window=self.start_btn)

        exit_btn = tk.Button(self.window, text="EXIT", command=self.window.quit, bg="#7f1d1d", fg="white", padx=15, pady=8)
        self.canvas.create_window(self.cx, self.screen_h - 85, window=exit_btn)

    def _animate(self):
        if not self.is_running:
            self.angle += 0.02
            radius = 350
            for i, obj in enumerate(self.icon_objects):
                curr_angle = self.angle + (i * (2 * math.pi / len(self.icons)))
                x = self.cx + radius * math.cos(curr_angle)
                y = self.cy + radius * math.sin(curr_angle)
                self.canvas.coords(obj, x, y)
        self.window.after(16, self._animate)

    def start_tracking(self):
        if self.is_running:
            return
        self.window.withdraw()
        self.is_running = True
        threading.Thread(target=self.run_logic, daemon=True).start()

    def run_logic(self):
        hotkey('win', 'd')
        cam_w, cam_h = 640, 480
        offset = 100

        pos_x = self.screen_w - cam_w
        pos_y = 0

        window_name = "Hand Gesture Project"
        cv2.namedWindow(window_name)
        cv2.moveWindow(window_name, pos_x, pos_y)
        
        plocX, plocY = 0, 0
        prev_y = 0
        smoothing = 5
        clicked = is_dragging = False

        can_mute = can_play_pause = can_next = can_prev = can_switch_tab = can_enter = True

        while self.is_running:
            ret, frame = self.cap.read()
            if not ret: break


            frame = cv2.resize(frame, (cam_w, cam_h))
            frame = cv2.flip(frame, 1)
            cv2.rectangle(frame, (offset, offset), (cam_w - offset, cam_h - offset), (0, 255, 0), 2)

            frame = self.hand_tracker.detect_hands(frame)
            hand_data = self.hand_tracker.get_all_hands_data(frame)
            mode = "IDLE"
            audio_mode_active = False

            for hand in hand_data:
                if hand["label"] == "Right" and hand["fingers"][4] == 1:
                    audio_mode_active = True
                    break

            for hand in hand_data:
                fingers = hand["fingers"]
                label = hand["label"]
                landmarks = hand["lm_list"]

                if label == "Left":
                    if audio_mode_active:
                        mode = "AUDIO MODE"

                        if fingers[1] and not any(fingers[2:5]): self.audio_controller.volume_control("volume_up")
                        elif not fingers[1] and all(fingers[2:5]): self.audio_controller.volume_control("volume_down")

                        if not any(fingers[1:]):
                            if can_mute: self.audio_controller.toggle_mute(); can_mute = False
                        else: can_mute = True

                        if fingers[0] == 0 and fingers[4] == 0 and all(fingers[1:4]):
                            if can_play_pause: self.shortcut_controller.media_control("play_pause"); can_play_pause = False
                        else: can_play_pause = True

                        if fingers[0] == 0 and fingers[2] == 0 and fingers[4] == 1:
                            if can_next:
                                self.shortcut_controller.media_control("next")
                                can_next = False
                        else:
                            can_next = True

                        if fingers[0] == 0 and fingers[3] == 0 and fingers[4] == 1:
                            if can_prev:
                                self.shortcut_controller.media_control("prev")
                                can_prev = False
                        else:
                            can_prev = True

                        # if fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
                        #     if fingers[0] == 1 and can_enter:
                        #         self.shortcut_controller.execute_shortcut("enter")
                        #         can_enter = False
                        #     if can_switch_tab:
                        #         self.shortcut_controller.execute_shortcut("alt+tab")
                        #         mode = "SWITCHING TABS"
                        #         can_switch_tab = False
                        # else:
                        #     can_enter = True
                        #     can_switch_tab = True
                    else:
                        dist_thumb_index = self.hand_tracker.find_distance(4, 8, landmarks)
                        dist_thumb_middle = self.hand_tracker.find_distance(4, 12, landmarks)
                        dist_thumb_ring = self.hand_tracker.find_distance(4, 16, landmarks)
                        dist_thumb_pinky = self.hand_tracker.find_distance(4, 20, landmarks)

                        if dist_thumb_index < 25:
                            if not clicked: self.mouse_controller.left_click(); clicked = True
                        elif dist_thumb_middle < 25:
                            if not clicked: self.mouse_controller.left_click(2); clicked = True
                        elif dist_thumb_ring < 25:
                            if not clicked: self.mouse_controller.right_click(); clicked = True
                        elif dist_thumb_pinky < 25:
                            if not is_dragging: self.mouse_controller.press(); is_dragging = True
                        else:
                            if is_dragging: self.mouse_controller.release(); is_dragging = False
                            clicked = False

                if label == "Right":
                    if fingers[1] and not any(fingers[2:5]):
                        mode = "MOUSE"
                        x1, y1 = landmarks[8][1], landmarks[8][2]
                        x3 = np.interp(x1, (offset, cam_w - offset), (0, self.screen_w))
                        y3 = np.interp(y1, (offset, cam_h - offset), (0, self.screen_h))
                        distance = np.sqrt((x3 - plocX) ** 2 + (y3 - plocY) ** 2)
                        if distance > 2:
                            clocX = plocX + (x3 - plocX) / smoothing
                            clocY = plocY + (y3 - plocY) / smoothing
                            self.mouse_controller.move(clocX, clocY)
                            plocX, plocY = clocX, clocY
                    # elif fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
                    #     mode = "SCROLL"
                    #     current_y = landmarks[8][2]
                    #     if abs(current_y - prev_y) > 10:
                    #         if current_y < prev_y:
                    #             self.view_controller.scroll("down")
                    #         else:
                    #             self.view_controller.scroll("up")
                    #     prev_y = current_y

                    # elif fingers[1] and fingers[2] and fingers[3]:
                    #     mode = "ZOOM"
                    #     current_y = landmarks[8][2]
                    #     if abs(current_y - prev_y) > 10:
                    #         if current_y < prev_y:
                    #             self.view_controller.zoom("in")
                    #         else:
                    #             self.view_controller.zoom("out")
                    #     prev_y = current_y

            cv2.putText(frame, mode, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            cv2.imshow("Hand Gesture Project", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cv2.destroyAllWindows()
        self.is_running = False
        self.window.after(0, self.window.deiconify)

    def cleanup_and_exit(self):
        self.is_running = False
        if hasattr(self, 'cap'):
            self.cap.release()
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = RoboTechApp(root)
    root.mainloop()
