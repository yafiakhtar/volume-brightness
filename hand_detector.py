"""
Hand Detector Module - MediaPipe wrapper for hand detection and tracking
"""

import cv2
import mediapipe as mp
import config


class HandDetector:
    """Wrapper class for MediaPipe Hands detection"""
    
    def __init__(self):
        """Initialize MediaPipe Hands detector"""
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=config.MAX_NUM_HANDS,
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE
        )
        
        self.results = None
    
    def detect(self, frame):
        """
        Detect hands in the given frame
        
        Args:
            frame: BGR image from OpenCV
            
        Returns:
            List of detected hands with their landmarks
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        self.results = self.hands.process(rgb_frame)
        
        hands_data = []
        
        if self.results.multi_hand_landmarks:
            for idx, hand_landmarks in enumerate(self.results.multi_hand_landmarks):
                # Get handedness (left or right)
                handedness = self.results.multi_handedness[idx].classification[0]
                hand_label = handedness.label  # "Left" or "Right"
                confidence = handedness.score
                
                # Extract landmark positions
                landmarks = []
                h, w, _ = frame.shape
                
                for lm in hand_landmarks.landmark:
                    # Convert normalized coordinates to pixel coordinates
                    px, py = int(lm.x * w), int(lm.y * h)
                    landmarks.append({
                        'x': lm.x,  # Normalized (0-1)
                        'y': lm.y,  # Normalized (0-1)
                        'z': lm.z,  # Depth (relative)
                        'px': px,   # Pixel x
                        'py': py    # Pixel y
                    })
                
                hands_data.append({
                    'label': hand_label,
                    'confidence': confidence,
                    'landmarks': landmarks,
                    'raw_landmarks': hand_landmarks
                })
        
        return hands_data
    
    def draw_landmarks(self, frame, hands_data):
        """
        Draw hand landmarks on the frame
        
        Args:
            frame: BGR image from OpenCV
            hands_data: List of detected hands from detect()
            
        Returns:
            Frame with drawn landmarks
        """
        if not config.SHOW_LANDMARKS:
            return frame
        
        for hand in hands_data:
            if config.SHOW_CONNECTIONS:
                self.mp_draw.draw_landmarks(
                    frame,
                    hand['raw_landmarks'],
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
            else:
                # Draw only the landmark points
                for lm in hand['landmarks']:
                    cv2.circle(frame, (lm['px'], lm['py']), 5, config.COLOR_PRIMARY, -1)
        
        return frame
    
    def get_landmark(self, hand_data, landmark_id):
        """
        Get a specific landmark from hand data
        
        Args:
            hand_data: Single hand data dict
            landmark_id: MediaPipe landmark ID (0-20)
            
        Returns:
            Landmark dict with x, y, z, px, py
        """
        if landmark_id < len(hand_data['landmarks']):
            return hand_data['landmarks'][landmark_id]
        return None
    
    def get_fingertip_landmarks(self, hand_data):
        """
        Get all fingertip landmarks
        
        Landmark IDs:
        - 4: Thumb tip
        - 8: Index finger tip
        - 12: Middle finger tip
        - 16: Ring finger tip
        - 20: Pinky tip
        
        Args:
            hand_data: Single hand data dict
            
        Returns:
            Dict with fingertip landmarks
        """
        fingertip_ids = {
            'thumb': 4,
            'index': 8,
            'middle': 12,
            'ring': 16,
            'pinky': 20
        }
        
        fingertips = {}
        for name, idx in fingertip_ids.items():
            fingertips[name] = self.get_landmark(hand_data, idx)
        
        return fingertips
    
    def release(self):
        """Release MediaPipe resources"""
        self.hands.close()


# Landmark reference for MediaPipe Hands:
# 0: WRIST
# 1: THUMB_CMC, 2: THUMB_MCP, 3: THUMB_IP, 4: THUMB_TIP
# 5: INDEX_FINGER_MCP, 6: INDEX_FINGER_PIP, 7: INDEX_FINGER_DIP, 8: INDEX_FINGER_TIP
# 9: MIDDLE_FINGER_MCP, 10: MIDDLE_FINGER_PIP, 11: MIDDLE_FINGER_DIP, 12: MIDDLE_FINGER_TIP
# 13: RING_FINGER_MCP, 14: RING_FINGER_PIP, 15: RING_FINGER_DIP, 16: RING_FINGER_TIP
# 17: PINKY_MCP, 18: PINKY_PIP, 19: PINKY_DIP, 20: PINKY_TIP

