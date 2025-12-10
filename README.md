# Hand Gesture Volume & Brightness Control

Control your system volume and screen brightness using hand gestures detected through your webcam.

## Features

- **Pinch Gesture Control**: Use thumb-to-index finger distance to control volume (right hand) or brightness (left hand)
- **Swipe Gesture Control**: Swipe up/down for volume, left/right for brightness
- **Real-time Visual Feedback**: See hand landmarks, gesture indicators, and current levels on screen
- **Smooth Controls**: Built-in smoothing for natural, jitter-free control

## Requirements

- Python 3.11 (recommended) - MediaPipe does not support Python 3.12+
- Windows 10/11 (for volume control via pycaw)
- Webcam

## Installation

1. Clone or download this project

2. Create a virtual environment with Python 3.11 (recommended):
   ```bash
   py -3.11 -m venv venv311
   .\venv311\Scripts\Activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

### Controls

| Gesture | Action |
|---------|--------|
| **Right Hand Pinch** | Control volume - spread fingers for higher, pinch for lower |
| **Left Hand Pinch** | Control brightness - spread fingers for higher, pinch for lower |
| **Swipe Up** | Increase volume by 10% |
| **Swipe Down** | Decrease volume by 10% |
| **Swipe Right** | Increase brightness by 10% |
| **Swipe Left** | Decrease brightness by 10% |
| **Press 'Q'** | Quit the application |

### Tips

- Keep your hand fully visible in the camera frame
- Use good lighting for better hand detection
- Keep a reasonable distance from the camera (arm's length works well)
- For pinch gestures, move your thumb and index finger slowly for precise control

## Configuration

Edit `config.py` to customize:

- **Camera Settings**: Change camera index, resolution, FPS
- **Detection Sensitivity**: Adjust MediaPipe confidence thresholds
- **Gesture Thresholds**: Fine-tune pinch distances and swipe sensitivity
- **Smoothing**: Adjust how responsive the controls are
- **Visual Settings**: Change colors, toggle FPS display, etc.

### Key Configuration Options

```python
# Camera Settings
CAMERA_INDEX = 0  # Change if you have multiple cameras

# Sensitivity
MIN_DETECTION_CONFIDENCE = 0.7  # Lower = more detections, may be less accurate
PINCH_MAX_DISTANCE = 0.25  # Increase if pinch range feels too small

# Smoothing (0-1, higher = more responsive)
VOLUME_SMOOTHING = 0.3
BRIGHTNESS_SMOOTHING = 0.3
```

## Project Structure

```
vol/
├── main.py                  # Application entry point
├── config.py               # Configuration settings
├── hand_detector.py        # MediaPipe hand detection wrapper
├── gesture_recognizer.py   # Gesture detection logic
├── volume_controller.py    # Windows volume control
├── brightness_controller.py # Screen brightness control
├── gui.py                  # Visual interface
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Troubleshooting

### Camera not found
- Make sure your webcam is connected and not in use by another application
- Try changing `CAMERA_INDEX` in `config.py` to 1 or 2

### Volume control not working
- Make sure you're running on Windows
- Run the script as administrator if needed
- Check if pycaw is installed: `pip install pycaw`

### Brightness control not working
- Some monitors (especially external displays) may not support software brightness control
- Try running as administrator
- Check if screen-brightness-control is installed: `pip install screen-brightness-control`

### Hand detection is unreliable
- Improve lighting conditions
- Ensure your hand is fully visible in the frame
- Try lowering `MIN_DETECTION_CONFIDENCE` in `config.py`

## Dependencies

- **opencv-python**: Camera capture and GUI rendering
- **mediapipe**: Hand landmark detection
- **pycaw**: Windows audio control
- **screen-brightness-control**: Cross-platform brightness adjustment
- **numpy**: Numerical operations

## License

MIT License - Feel free to use and modify as needed.

