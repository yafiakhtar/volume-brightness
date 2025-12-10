"""
GUI Module - OpenCV-based GUI with camera feed and visual indicators
"""

import cv2
import numpy as np
import time
import config


class GUI:
    """Handles the visual display with camera feed and indicators"""
    
    def __init__(self):
        """Initialize GUI components"""
        self.window_name = config.WINDOW_NAME
        self.frame_count = 0
        self.fps = 0
        self.fps_start_time = time.time()
        self.fps_update_interval = 1.0  # Update FPS every second
        
        # Create window
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, config.CAMERA_WIDTH, config.CAMERA_HEIGHT)
    
    def update_fps(self):
        """Calculate and update FPS"""
        self.frame_count += 1
        elapsed = time.time() - self.fps_start_time
        
        if elapsed >= self.fps_update_interval:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.fps_start_time = time.time()
    
    def draw_fps(self, frame):
        """Draw FPS counter on frame"""
        if config.SHOW_FPS:
            fps_text = f"FPS: {self.fps:.1f}"
            cv2.putText(
                frame, fps_text,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, config.COLOR_TEXT, 2
            )
        return frame
    
    def draw_volume_bar(self, frame, volume_level, active=False):
        """
        Draw volume indicator bar on the right side
        
        Args:
            frame: BGR image
            volume_level: Current volume (0-100)
            active: Whether volume gesture is active
        """
        h, w = frame.shape[:2]
        
        # Bar dimensions and position (right side)
        bar_width = 30
        bar_height = 200
        bar_x = w - 50
        bar_y = (h - bar_height) // 2
        
        # Background bar
        cv2.rectangle(
            frame,
            (bar_x, bar_y),
            (bar_x + bar_width, bar_y + bar_height),
            config.COLOR_BACKGROUND, -1
        )
        cv2.rectangle(
            frame,
            (bar_x, bar_y),
            (bar_x + bar_width, bar_y + bar_height),
            config.COLOR_VOLUME if active else (100, 100, 100), 2
        )
        
        # Filled portion
        fill_height = int((volume_level / 100) * bar_height)
        fill_y = bar_y + bar_height - fill_height
        
        cv2.rectangle(
            frame,
            (bar_x + 2, fill_y),
            (bar_x + bar_width - 2, bar_y + bar_height - 2),
            config.COLOR_VOLUME, -1
        )
        
        # Volume label
        cv2.putText(
            frame, f"Vol: {int(volume_level)}%",
            (bar_x - 20, bar_y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5, config.COLOR_VOLUME, 1
        )
        
        # Volume icon
        icon_y = bar_y - 35
        cv2.putText(
            frame, "🔊" if volume_level > 0 else "🔇",
            (bar_x, icon_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, config.COLOR_VOLUME, 2
        )
        
        return frame
    
    def draw_brightness_bar(self, frame, brightness_level, active=False):
        """
        Draw brightness indicator bar on the left side
        
        Args:
            frame: BGR image
            brightness_level: Current brightness (0-100)
            active: Whether brightness gesture is active
        """
        h, w = frame.shape[:2]
        
        # Bar dimensions and position (left side)
        bar_width = 30
        bar_height = 200
        bar_x = 20
        bar_y = (h - bar_height) // 2
        
        # Background bar
        cv2.rectangle(
            frame,
            (bar_x, bar_y),
            (bar_x + bar_width, bar_y + bar_height),
            config.COLOR_BACKGROUND, -1
        )
        cv2.rectangle(
            frame,
            (bar_x, bar_y),
            (bar_x + bar_width, bar_y + bar_height),
            config.COLOR_BRIGHTNESS if active else (100, 100, 100), 2
        )
        
        # Filled portion
        fill_height = int((brightness_level / 100) * bar_height)
        fill_y = bar_y + bar_height - fill_height
        
        cv2.rectangle(
            frame,
            (bar_x + 2, fill_y),
            (bar_x + bar_width - 2, bar_y + bar_height - 2),
            config.COLOR_BRIGHTNESS, -1
        )
        
        # Brightness label
        cv2.putText(
            frame, f"Brt: {int(brightness_level)}%",
            (bar_x - 10, bar_y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5, config.COLOR_BRIGHTNESS, 1
        )
        
        # Brightness icon (sun symbol using circle)
        icon_y = bar_y - 30
        cv2.circle(frame, (bar_x + bar_width // 2, icon_y), 8, config.COLOR_BRIGHTNESS, -1)
        
        return frame
    
    def draw_pinch_line(self, frame, pinch_data, color):
        """
        Draw line between thumb and index finger for pinch gesture
        
        Args:
            frame: BGR image
            pinch_data: Pinch gesture data with thumb_pos and index_pos
            color: BGR color tuple
        """
        if pinch_data and pinch_data.get('active') and 'thumb_pos' in pinch_data:
            thumb = pinch_data['thumb_pos']
            index = pinch_data['index_pos']
            
            # Draw line between fingers
            cv2.line(frame, thumb, index, color, 3)
            
            # Draw circles on fingertips
            cv2.circle(frame, thumb, 10, color, -1)
            cv2.circle(frame, index, 10, color, -1)
            
            # Draw midpoint circle (varies with distance)
            mid_x = (thumb[0] + index[0]) // 2
            mid_y = (thumb[1] + index[1]) // 2
            radius = int(10 + pinch_data['value'] * 15)
            cv2.circle(frame, (mid_x, mid_y), radius, color, 2)
        
        return frame
    
    def draw_swipe_indicator(self, frame, swipe_data):
        """
        Draw swipe direction indicator
        
        Args:
            frame: BGR image
            swipe_data: Swipe gesture data
        """
        if not swipe_data:
            return frame
        
        h, w = frame.shape[:2]
        center_x, center_y = w // 2, h // 2
        
        direction = swipe_data.get('direction')
        if direction:
            # Arrow properties
            arrow_length = 80
            color = config.COLOR_PRIMARY
            
            # Calculate arrow endpoints based on direction
            if direction == 'up':
                start = (center_x, center_y + arrow_length // 2)
                end = (center_x, center_y - arrow_length // 2)
                text = "↑ Volume Up"
            elif direction == 'down':
                start = (center_x, center_y - arrow_length // 2)
                end = (center_x, center_y + arrow_length // 2)
                text = "↓ Volume Down"
            elif direction == 'right':
                start = (center_x - arrow_length // 2, center_y)
                end = (center_x + arrow_length // 2, center_y)
                text = "→ Brightness Up"
            elif direction == 'left':
                start = (center_x + arrow_length // 2, center_y)
                end = (center_x - arrow_length // 2, center_y)
                text = "← Brightness Down"
            else:
                return frame
            
            # Draw arrow
            cv2.arrowedLine(frame, start, end, color, 4, tipLength=0.3)
            
            # Draw text
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
            text_x = center_x - text_size[0] // 2
            text_y = center_y + arrow_length + 30
            
            cv2.putText(
                frame, text,
                (text_x, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7, color, 2
            )
        
        return frame
    
    def draw_hand_labels(self, frame, hands_data):
        """
        Draw labels for detected hands
        
        Args:
            frame: BGR image
            hands_data: List of hand data from HandDetector
        """
        for hand in hands_data:
            # Get wrist position for label
            wrist = hand['landmarks'][0]
            label = hand['label']
            
            # Determine what this hand controls
            if label == config.VOLUME_HAND:
                control_text = f"{label} (Volume)"
                color = config.COLOR_VOLUME
            else:
                control_text = f"{label} (Brightness)"
                color = config.COLOR_BRIGHTNESS
            
            # Draw label above wrist
            cv2.putText(
                frame, control_text,
                (wrist['px'] - 40, wrist['py'] - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5, color, 2
            )
        
        return frame
    
    def draw_instructions(self, frame):
        """Draw usage instructions at the bottom of the frame"""
        h, w = frame.shape[:2]
        
        instructions = [
            "Right Hand Pinch: Volume | Left Hand Pinch: Brightness",
            "Swipe Up/Down: Volume | Swipe Left/Right: Brightness",
            "Press 'Q' to quit"
        ]
        
        y_start = h - 70
        for i, text in enumerate(instructions):
            cv2.putText(
                frame, text,
                (10, y_start + i * 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45, config.COLOR_TEXT, 1
            )
        
        return frame
    
    def render(self, frame, hands_data, gesture_results, volume_level, brightness_level):
        """
        Render the complete GUI frame
        
        Args:
            frame: BGR camera frame
            hands_data: List of detected hands
            gesture_results: Gesture recognition results
            volume_level: Current volume (0-100)
            brightness_level: Current brightness (0-100)
            
        Returns:
            Rendered frame
        """
        # Update FPS
        self.update_fps()
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Draw volume bar
        volume_active = gesture_results.get('volume') is not None
        frame = self.draw_volume_bar(frame, volume_level, volume_active)
        
        # Draw brightness bar
        brightness_active = gesture_results.get('brightness') is not None
        frame = self.draw_brightness_bar(frame, brightness_level, brightness_active)
        
        # Draw pinch lines
        if gesture_results.get('volume') and gesture_results['volume'].get('pinch'):
            frame = self.draw_pinch_line(
                frame,
                gesture_results['volume']['pinch'],
                config.COLOR_VOLUME
            )
        
        if gesture_results.get('brightness') and gesture_results['brightness'].get('pinch'):
            frame = self.draw_pinch_line(
                frame,
                gesture_results['brightness']['pinch'],
                config.COLOR_BRIGHTNESS
            )
        
        # Draw swipe indicators
        for swipe in gesture_results.get('swipes', []):
            frame = self.draw_swipe_indicator(frame, swipe)
        
        # Draw hand labels
        frame = self.draw_hand_labels(frame, hands_data)
        
        # Draw FPS
        frame = self.draw_fps(frame)
        
        # Draw instructions
        frame = self.draw_instructions(frame)
        
        return frame
    
    def show(self, frame):
        """
        Display the frame in the window
        
        Args:
            frame: BGR image to display
        """
        cv2.imshow(self.window_name, frame)
    
    def check_quit(self):
        """
        Check if user wants to quit (press 'q')
        
        Returns:
            True if quit requested
        """
        key = cv2.waitKey(1) & 0xFF
        return key == ord('q') or key == ord('Q') or key == 27  # q, Q, or ESC
    
    def close(self):
        """Close the GUI window"""
        cv2.destroyAllWindows()

