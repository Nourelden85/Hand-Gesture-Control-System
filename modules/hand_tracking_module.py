import cv2
import mediapipe as mp
import numpy as np

class HandTracker:
    __slots__ = ["mode", "max_hands", "detection_con", "track_con", "mp_hands", 
                "hands", "mp_draw", "tip_ids", "results"]
    def __init__(self, mode=False, max_hands=2, detection_con=0.5, track_con=0.5):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(self.mode, self.max_hands, 
                                        min_detection_confidence=self.detection_con, 
                                        min_tracking_confidence=self.track_con)

        self.mp_draw = mp.solutions.drawing_utils
        self.tip_ids = [4, 8, 12, 16, 20]
        self.results = None
    
    def detect_hands(self, img, draw=True):
        """Detect hands in the image and optionally draw landmarks."""
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        img_rgb.flags.writeable = False
        self.results = self.hands.process(img_rgb)
        img_rgb.flags.writeable = True

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img
    
    def get_all_hands_data(self, img):
        """Returns a list of dictionaries containing hand data (label, landmarks, fingers status)."""
        all_hands = []
        if not self.results or not self.results.multi_hand_landmarks:
            return all_hands

        h, w, _ = img.shape

        for hand_no in range(len(self.results.multi_hand_landmarks)):
            hand_data = {}

            label = self.results.multi_handedness[hand_no].classification[0].label
            hand_data["label"] = label

            lm_list = []
            my_hand = self.results.multi_hand_landmarks[hand_no]
            for id, lm in enumerate(my_hand.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
            hand_data["lm_list"] = lm_list

            hand_data["fingers"] = self.fingers_up(lm_list, label)
            
            all_hands.append(hand_data)
        return all_hands

    def fingers_up(self, lm_list, hand_label=None):
        """Returns a list indicating which fingers are up (1) or down (0)."""
        fingers = []
        if not lm_list:
            return [0, 0, 0, 0, 0]

        if hand_label == "Right":
            if lm_list[self.tip_ids[0]][1] < lm_list[self.tip_ids[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)
        else:
            if lm_list[self.tip_ids[0]][1] > lm_list[self.tip_ids[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)

        for id in range(1, 5):
            if lm_list[self.tip_ids[id]][2] < lm_list[self.tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers

    def find_distance(self, p1, p2, lm_list):
        """Calculates the distance between two points"""
        if not lm_list:
            return None
        x1, y1 = lm_list[p1][1:]
        x2, y2 = lm_list[p2][1:]

        length = np.hypot(x2 - x1, y2 - y1)
        return length
