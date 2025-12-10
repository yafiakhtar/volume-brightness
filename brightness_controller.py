"""
Brightness Controller Module - Screen brightness control using screen-brightness-control
"""

import config

try:
    import screen_brightness_control as sbc
    SBC_AVAILABLE = True
except ImportError:
    SBC_AVAILABLE = False
    print("Warning: screen-brightness-control not available. Brightness control will be disabled.")


class BrightnessController:
    """Controls screen brightness"""
    
    def __init__(self):
        """Initialize the brightness controller"""
        self.current_brightness = 50  # Default fallback
        self.displays = []
        
        if SBC_AVAILABLE:
            try:
                # Get list of available displays
                self.displays = sbc.list_monitors()
                
                # Get current brightness
                self.current_brightness = self.get_brightness()
                
            except Exception as e:
                print(f"Error initializing brightness controller: {e}")
    
    def get_brightness(self):
        """
        Get current screen brightness
        
        Returns:
            Brightness level as percentage (0-100)
        """
        if SBC_AVAILABLE:
            try:
                # Get brightness (returns list if multiple monitors)
                brightness = sbc.get_brightness()
                
                if isinstance(brightness, list):
                    # Return average if multiple monitors
                    return int(sum(brightness) / len(brightness))
                return int(brightness)
                
            except Exception as e:
                print(f"Error getting brightness: {e}")
        
        return self.current_brightness
    
    def set_brightness(self, level):
        """
        Set screen brightness
        
        Args:
            level: Brightness level as percentage (0-100)
        """
        # Clamp to valid range
        level = max(config.BRIGHTNESS_MIN, min(config.BRIGHTNESS_MAX, level))
        self.current_brightness = level
        
        if SBC_AVAILABLE:
            try:
                # Set brightness for all displays
                sbc.set_brightness(level)
            except Exception as e:
                print(f"Error setting brightness: {e}")
    
    def set_brightness_from_gesture(self, gesture_value):
        """
        Set brightness from gesture value (0-1 normalized)
        
        Args:
            gesture_value: Normalized gesture value (0-1)
        """
        # Convert 0-1 to brightness range
        level = int(gesture_value * (config.BRIGHTNESS_MAX - config.BRIGHTNESS_MIN) + config.BRIGHTNESS_MIN)
        self.set_brightness(level)
    
    def increase_brightness(self, amount=5):
        """
        Increase brightness by a fixed amount
        
        Args:
            amount: Amount to increase (default 5%)
        """
        current = self.get_brightness()
        self.set_brightness(current + amount)
    
    def decrease_brightness(self, amount=5):
        """
        Decrease brightness by a fixed amount
        
        Args:
            amount: Amount to decrease (default 5%)
        """
        current = self.get_brightness()
        self.set_brightness(current - amount)
    
    def fade_to(self, target, duration=1.0):
        """
        Smoothly fade brightness to target level
        
        Args:
            target: Target brightness level (0-100)
            duration: Duration of fade in seconds
        """
        if SBC_AVAILABLE:
            try:
                sbc.fade_brightness(target, start=self.get_brightness())
                self.current_brightness = target
            except Exception as e:
                print(f"Error fading brightness: {e}")
                # Fallback to instant set
                self.set_brightness(target)
    
    def get_display_info(self):
        """
        Get information about available displays
        
        Returns:
            List of display names/info
        """
        if SBC_AVAILABLE:
            try:
                return sbc.list_monitors()
            except Exception as e:
                print(f"Error getting display info: {e}")
        return []
    
    def set_brightness_for_display(self, level, display_index=0):
        """
        Set brightness for a specific display
        
        Args:
            level: Brightness level (0-100)
            display_index: Index of the display
        """
        if SBC_AVAILABLE and display_index < len(self.displays):
            try:
                sbc.set_brightness(level, display=display_index)
            except Exception as e:
                print(f"Error setting brightness for display {display_index}: {e}")
    
    def is_available(self):
        """
        Check if brightness control is available
        
        Returns:
            True if screen-brightness-control is available
        """
        return SBC_AVAILABLE

