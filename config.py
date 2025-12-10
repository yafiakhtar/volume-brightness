"""
Configuration settings for Hand Gesture Volume & Brightness Control
"""

# Camera Settings
CAMERA_INDEX = 0  # Default camera (0 = primary webcam)
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# MediaPipe Hand Detection Settings
MAX_NUM_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# Gesture Recognition Settings
# Pinch gesture thresholds (normalized distance between thumb and index finger)
PINCH_MIN_DISTANCE = 0.02  # Fingers touching
PINCH_MAX_DISTANCE = 0.25  # Fingers fully spread

# Swipe gesture settings
SWIPE_THRESHOLD = 0.15  # Minimum movement to register a swipe
SWIPE_COOLDOWN = 0.5  # Seconds between swipe detections
SWIPE_HISTORY_SIZE = 10  # Number of frames to track for swipe detection

# Volume Control Settings
VOLUME_SMOOTHING = 0.3  # Smoothing factor (0-1, higher = more responsive)
VOLUME_MIN = 0
VOLUME_MAX = 100

# Brightness Control Settings
BRIGHTNESS_SMOOTHING = 0.3  # Smoothing factor (0-1, higher = more responsive)
BRIGHTNESS_MIN = 0
BRIGHTNESS_MAX = 100

# GUI Settings
WINDOW_NAME = "Hand Gesture Control"
SHOW_LANDMARKS = True
SHOW_CONNECTIONS = True
SHOW_FPS = True

# Colors (BGR format for OpenCV)
COLOR_PRIMARY = (255, 128, 0)  # Orange
COLOR_SECONDARY = (0, 255, 128)  # Green
COLOR_VOLUME = (255, 0, 128)  # Pink/Magenta
COLOR_BRIGHTNESS = (0, 200, 255)  # Yellow/Gold
COLOR_TEXT = (255, 255, 255)  # White
COLOR_BACKGROUND = (40, 40, 40)  # Dark gray

# Hand assignment (which hand controls what)
# "Right" hand controls volume, "Left" hand controls brightness
VOLUME_HAND = "Right"
BRIGHTNESS_HAND = "Left"

