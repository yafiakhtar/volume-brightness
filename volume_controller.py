"""
Volume Controller Module - Windows system volume control using pycaw
"""

import config

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except ImportError:
    PYCAW_AVAILABLE = False
    print("Warning: pycaw not available. Volume control will be disabled.")


class VolumeController:
    """Controls system volume on Windows using pycaw"""
    
    def __init__(self):
        """Initialize the volume controller"""
        self.volume_interface = None
        self.min_db = -65.25
        self.max_db = 0.0
        self.current_volume = 50  # Default fallback
        
        if PYCAW_AVAILABLE:
            try:
                # Get the default audio device
                device = AudioUtilities.GetSpeakers()
                
                # In newer pycaw versions, GetSpeakers() returns an AudioDevice wrapper
                # We need to access the underlying IMMDevice via ._dev attribute
                if hasattr(device, '_dev'):
                    # Newer pycaw version - use the underlying device
                    interface = device._dev.Activate(
                        IAudioEndpointVolume._iid_,
                        CLSCTX_ALL,
                        None
                    )
                else:
                    # Older pycaw version - device is the raw IMMDevice
                    interface = device.Activate(
                        IAudioEndpointVolume._iid_,
                        CLSCTX_ALL,
                        None
                    )
                self.volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
                
                # Get volume range
                volume_range = self.volume_interface.GetVolumeRange()
                self.min_db = volume_range[0]
                self.max_db = volume_range[1]
                
                # Get current volume
                self.current_volume = self.get_volume()
                
            except Exception as e:
                print(f"Error initializing volume controller: {e}")
                self.volume_interface = None
    
    def get_volume(self):
        """
        Get current system volume
        
        Returns:
            Volume level as percentage (0-100)
        """
        if self.volume_interface:
            try:
                # Get scalar volume (0.0 to 1.0)
                scalar = self.volume_interface.GetMasterVolumeLevelScalar()
                return int(scalar * 100)
            except Exception as e:
                print(f"Error getting volume: {e}")
        
        return self.current_volume
    
    def set_volume(self, level):
        """
        Set system volume
        
        Args:
            level: Volume level as percentage (0-100)
        """
        # Clamp to valid range
        level = max(config.VOLUME_MIN, min(config.VOLUME_MAX, level))
        self.current_volume = level
        
        if self.volume_interface:
            try:
                # Convert percentage to scalar (0.0 to 1.0)
                scalar = level / 100.0
                self.volume_interface.SetMasterVolumeLevelScalar(scalar, None)
            except Exception as e:
                print(f"Error setting volume: {e}")
    
    def set_volume_from_gesture(self, gesture_value):
        """
        Set volume from gesture value (0-1 normalized)
        
        Args:
            gesture_value: Normalized gesture value (0-1)
        """
        # Convert 0-1 to volume range
        level = int(gesture_value * (config.VOLUME_MAX - config.VOLUME_MIN) + config.VOLUME_MIN)
        self.set_volume(level)
    
    def increase_volume(self, amount=5):
        """
        Increase volume by a fixed amount
        
        Args:
            amount: Amount to increase (default 5%)
        """
        current = self.get_volume()
        self.set_volume(current + amount)
    
    def decrease_volume(self, amount=5):
        """
        Decrease volume by a fixed amount
        
        Args:
            amount: Amount to decrease (default 5%)
        """
        current = self.get_volume()
        self.set_volume(current - amount)
    
    def mute(self):
        """Mute the system audio"""
        if self.volume_interface:
            try:
                self.volume_interface.SetMute(1, None)
            except Exception as e:
                print(f"Error muting: {e}")
    
    def unmute(self):
        """Unmute the system audio"""
        if self.volume_interface:
            try:
                self.volume_interface.SetMute(0, None)
            except Exception as e:
                print(f"Error unmuting: {e}")
    
    def toggle_mute(self):
        """Toggle mute state"""
        if self.volume_interface:
            try:
                current_mute = self.volume_interface.GetMute()
                self.volume_interface.SetMute(not current_mute, None)
            except Exception as e:
                print(f"Error toggling mute: {e}")
    
    def is_muted(self):
        """
        Check if audio is muted
        
        Returns:
            True if muted, False otherwise
        """
        if self.volume_interface:
            try:
                return bool(self.volume_interface.GetMute())
            except Exception as e:
                print(f"Error checking mute state: {e}")
        return False
    
    def is_available(self):
        """
        Check if volume control is available
        
        Returns:
            True if pycaw is available and initialized
        """
        return PYCAW_AVAILABLE and self.volume_interface is not None

