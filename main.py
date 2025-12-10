"""
Hand Gesture Volume & Brightness Control
Main entry point - initializes and runs the application
"""

import cv2
import sys

import config
from hand_detector import HandDetector
from gesture_recognizer import GestureRecognizer
from volume_controller import VolumeController
from brightness_controller import BrightnessController
from gui import GUI


class GestureControlApp:
    """Main application class that orchestrates all components"""
    
    def __init__(self):
        """Initialize all components"""
        print("Initializing Hand Gesture Control...")
        
        # Initialize camera
        print(f"  - Opening camera {config.CAMERA_INDEX}...")
        self.camera = cv2.VideoCapture(config.CAMERA_INDEX)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        self.camera.set(cv2.CAP_PROP_FPS, config.CAMERA_FPS)
        
        if not self.camera.isOpened():
            print("Error: Could not open camera!")
            sys.exit(1)
        
        # Initialize components
        print("  - Initializing hand detector...")
        self.hand_detector = HandDetector()
        
        print("  - Initializing gesture recognizer...")
        self.gesture_recognizer = GestureRecognizer()
        
        print("  - Initializing volume controller...")
        self.volume_controller = VolumeController()
        if not self.volume_controller.is_available():
            print("    Warning: Volume control not available!")
        
        print("  - Initializing brightness controller...")
        self.brightness_controller = BrightnessController()
        if not self.brightness_controller.is_available():
            print("    Warning: Brightness control not available!")
        
        print("  - Initializing GUI...")
        self.gui = GUI()
        
        # Current levels
        self.volume_level = self.volume_controller.get_volume()
        self.brightness_level = self.brightness_controller.get_brightness()
        
        print("Initialization complete!")
        print("\nControls:")
        print(f"  - {config.VOLUME_HAND} hand pinch: Control volume")
        print(f"  - {config.BRIGHTNESS_HAND} hand pinch: Control brightness")
        print("  - Swipe up/down: Adjust volume")
        print("  - Swipe left/right: Adjust brightness")
        print("  - Press 'Q' to quit\n")
    
    def process_gestures(self, gesture_results):
        """
        Process gesture results and update volume/brightness
        
        Args:
            gesture_results: Results from GestureRecognizer
        """
        # Handle pinch gestures
        if gesture_results.get('volume') and gesture_results['volume']['pinch']['active']:
            pinch_value = gesture_results['volume']['pinch']['value']
            self.volume_controller.set_volume_from_gesture(pinch_value)
            self.volume_level = self.volume_controller.get_volume()
        
        if gesture_results.get('brightness') and gesture_results['brightness']['pinch']['active']:
            pinch_value = gesture_results['brightness']['pinch']['value']
            self.brightness_controller.set_brightness_from_gesture(pinch_value)
            self.brightness_level = self.brightness_controller.get_brightness()
        
        # Handle swipe gestures
        for swipe in gesture_results.get('swipes', []):
            direction = swipe['direction']
            
            if direction == 'up':
                self.volume_controller.increase_volume(10)
                self.volume_level = self.volume_controller.get_volume()
                print(f"Volume: {self.volume_level}%")
                
            elif direction == 'down':
                self.volume_controller.decrease_volume(10)
                self.volume_level = self.volume_controller.get_volume()
                print(f"Volume: {self.volume_level}%")
                
            elif direction == 'right':
                self.brightness_controller.increase_brightness(10)
                self.brightness_level = self.brightness_controller.get_brightness()
                print(f"Brightness: {self.brightness_level}%")
                
            elif direction == 'left':
                self.brightness_controller.decrease_brightness(10)
                self.brightness_level = self.brightness_controller.get_brightness()
                print(f"Brightness: {self.brightness_level}%")
    
    def run(self):
        """Main application loop"""
        print("Starting gesture control...")
        
        try:
            while True:
                # Capture frame
                ret, frame = self.camera.read()
                if not ret:
                    print("Error: Could not read frame!")
                    break
                
                # Detect hands
                hands_data = self.hand_detector.detect(frame)
                
                # Draw hand landmarks
                frame = self.hand_detector.draw_landmarks(frame, hands_data)
                
                # Recognize gestures
                gesture_results = self.gesture_recognizer.recognize(hands_data, self.hand_detector)
                
                # Process gestures (update volume/brightness)
                self.process_gestures(gesture_results)
                
                # Render GUI
                frame = self.gui.render(
                    frame,
                    hands_data,
                    gesture_results,
                    self.volume_level,
                    self.brightness_level
                )
                
                # Show frame
                self.gui.show(frame)
                
                # Check for quit
                if self.gui.check_quit():
                    print("Quit requested...")
                    break
        
        except KeyboardInterrupt:
            print("\nInterrupted by user...")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("Cleaning up...")
        self.camera.release()
        self.hand_detector.release()
        self.gui.close()
        print("Goodbye!")


def main():
    """Entry point"""
    app = GestureControlApp()
    app.run()


if __name__ == "__main__":
    main()

