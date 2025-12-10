"""
Gesture Recognizer Module - Detects pinch and swipe gestures from hand landmarks
"""

import math
import time
from collections import deque
import config


class GestureRecognizer:
    """Recognizes gestures from hand landmark data"""
    
    def __init__(self):
        """Initialize gesture recognizer with tracking history"""
        # History for swipe detection (stores wrist positions over time)
        self.position_history = {
            'Left': deque(maxlen=config.SWIPE_HISTORY_SIZE),
            'Right': deque(maxlen=config.SWIPE_HISTORY_SIZE)
        }
        
        # Cooldown tracking for swipes
        self.last_swipe_time = {
            'Left': 0,
            'Right': 0
        }
        
        # Smoothed values for pinch gesture
        self.smoothed_pinch = {
            'Left': None,
            'Right': None
        }
    
    def calculate_distance(self, point1, point2):
        """
        Calculate Euclidean distance between two points (normalized coordinates)
        
        Args:
            point1: Dict with 'x', 'y' keys
            point2: Dict with 'x', 'y' keys
            
        Returns:
            Distance as float
        """
        dx = point1['x'] - point2['x']
        dy = point1['y'] - point2['y']
        return math.sqrt(dx * dx + dy * dy)
    
    def detect_pinch(self, hand_data, hand_detector):
        """
        Detect pinch gesture (thumb and index finger distance)
        
        Args:
            hand_data: Hand data dict from HandDetector
            hand_detector: HandDetector instance to get landmarks
            
        Returns:
            Dict with pinch info: {'active': bool, 'distance': float, 'value': float (0-1)}
        """
        fingertips = hand_detector.get_fingertip_landmarks(hand_data)
        
        thumb = fingertips['thumb']
        index = fingertips['index']
        
        if thumb is None or index is None:
            return {'active': False, 'distance': 0, 'value': 0}
        
        # Calculate distance between thumb and index finger
        distance = self.calculate_distance(thumb, index)
        
        # Normalize to 0-1 range based on config thresholds
        normalized = (distance - config.PINCH_MIN_DISTANCE) / (config.PINCH_MAX_DISTANCE - config.PINCH_MIN_DISTANCE)
        normalized = max(0, min(1, normalized))  # Clamp to 0-1
        
        # Apply smoothing
        hand_label = hand_data['label']
        if self.smoothed_pinch[hand_label] is None:
            self.smoothed_pinch[hand_label] = normalized
        else:
            smoothing = config.VOLUME_SMOOTHING if hand_label == config.VOLUME_HAND else config.BRIGHTNESS_SMOOTHING
            self.smoothed_pinch[hand_label] = (
                smoothing * normalized + 
                (1 - smoothing) * self.smoothed_pinch[hand_label]
            )
        
        return {
            'active': True,
            'distance': distance,
            'value': self.smoothed_pinch[hand_label],
            'thumb_pos': (thumb['px'], thumb['py']),
            'index_pos': (index['px'], index['py'])
        }
    
    def detect_swipe(self, hand_data):
        """
        Detect swipe gesture based on wrist movement over time
        
        Args:
            hand_data: Hand data dict from HandDetector
            
        Returns:
            Dict with swipe info: {'direction': str or None, 'magnitude': float}
        """
        hand_label = hand_data['label']
        wrist = hand_data['landmarks'][0]  # Wrist is landmark 0
        
        current_time = time.time()
        
        # Add current position to history
        self.position_history[hand_label].append({
            'x': wrist['x'],
            'y': wrist['y'],
            'time': current_time
        })
        
        # Need at least a few frames to detect swipe
        if len(self.position_history[hand_label]) < 5:
            return {'direction': None, 'magnitude': 0}
        
        # Check cooldown
        if current_time - self.last_swipe_time[hand_label] < config.SWIPE_COOLDOWN:
            return {'direction': None, 'magnitude': 0}
        
        # Calculate movement from oldest to newest position
        history = list(self.position_history[hand_label])
        start_pos = history[0]
        end_pos = history[-1]
        
        dx = end_pos['x'] - start_pos['x']
        dy = end_pos['y'] - start_pos['y']
        
        # Determine swipe direction
        direction = None
        magnitude = 0
        
        if abs(dx) > config.SWIPE_THRESHOLD or abs(dy) > config.SWIPE_THRESHOLD:
            if abs(dx) > abs(dy):
                # Horizontal swipe
                direction = 'right' if dx > 0 else 'left'
                magnitude = abs(dx)
            else:
                # Vertical swipe
                direction = 'down' if dy > 0 else 'up'
                magnitude = abs(dy)
            
            # Reset cooldown and clear history
            self.last_swipe_time[hand_label] = current_time
            self.position_history[hand_label].clear()
        
        return {'direction': direction, 'magnitude': magnitude}
    
    def recognize(self, hands_data, hand_detector):
        """
        Recognize all gestures from detected hands
        
        Args:
            hands_data: List of hand data from HandDetector.detect()
            hand_detector: HandDetector instance
            
        Returns:
            Dict with gesture results for each hand
        """
        results = {
            'volume': None,
            'brightness': None,
            'swipes': []
        }
        
        for hand_data in hands_data:
            hand_label = hand_data['label']
            
            # Detect pinch gesture
            pinch = self.detect_pinch(hand_data, hand_detector)
            
            # Detect swipe gesture
            swipe = self.detect_swipe(hand_data)
            
            # Assign to volume or brightness based on hand
            if hand_label == config.VOLUME_HAND:
                results['volume'] = {
                    'pinch': pinch,
                    'hand_label': hand_label
                }
            elif hand_label == config.BRIGHTNESS_HAND:
                results['brightness'] = {
                    'pinch': pinch,
                    'hand_label': hand_label
                }
            
            # Track swipes from any hand
            if swipe['direction']:
                results['swipes'].append({
                    'hand': hand_label,
                    'direction': swipe['direction'],
                    'magnitude': swipe['magnitude']
                })
        
        return results
    
    def reset(self):
        """Reset all tracking history"""
        for hand in self.position_history:
            self.position_history[hand].clear()
            self.smoothed_pinch[hand] = None

