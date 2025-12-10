"""
Quick test script to diagnose volume control issues
"""

print("Testing volume control...")
print("-" * 40)

# Test 1: Check if pycaw imports correctly
try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    print("[OK] pycaw imported successfully")
except ImportError as e:
    print(f"[FAIL] pycaw import failed: {e}")
    exit(1)

# Test 2: Get audio devices
try:
    devices = AudioUtilities.GetSpeakers()
    print(f"[OK] Got speakers device: {devices}")
except Exception as e:
    print(f"[FAIL] Could not get speakers: {e}")
    exit(1)

# Test 3: Activate volume interface
try:
    # In newer pycaw versions, GetSpeakers() returns an AudioDevice wrapper
    # We need to access the underlying IMMDevice via ._dev attribute
    if hasattr(devices, '_dev'):
        print("  Using newer pycaw API (._dev)")
        interface = devices._dev.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )
    else:
        print("  Using older pycaw API (direct)")
        interface = devices.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    print("[OK] Volume interface activated")
except Exception as e:
    print(f"[FAIL] Could not activate volume interface: {e}")
    exit(1)

# Test 4: Get current volume
try:
    current = volume.GetMasterVolumeLevelScalar()
    print(f"[OK] Current volume: {int(current * 100)}%")
except Exception as e:
    print(f"[FAIL] Could not get volume: {e}")

# Test 5: Try to set volume
print("-" * 40)
print("Attempting to change volume...")
try:
    original = volume.GetMasterVolumeLevelScalar()
    
    # Set to 50%
    print("Setting volume to 50%...")
    volume.SetMasterVolumeLevelScalar(0.5, None)
    
    import time
    time.sleep(0.5)
    
    new_vol = volume.GetMasterVolumeLevelScalar()
    print(f"Volume after setting to 50%: {int(new_vol * 100)}%")
    
    # Restore original
    print(f"Restoring original volume ({int(original * 100)}%)...")
    volume.SetMasterVolumeLevelScalar(original, None)
    
    final = volume.GetMasterVolumeLevelScalar()
    print(f"Final volume: {int(final * 100)}%")
    
    if abs(new_vol - 0.5) < 0.05:
        print("\n[SUCCESS] Volume control is working!")
    else:
        print("\n[WARNING] Volume was set but value didn't change as expected")
        print("This might indicate the app is controlling a different audio endpoint")
        
except Exception as e:
    print(f"[FAIL] Error during volume test: {e}")

print("-" * 40)
print("\nListing all audio sessions/devices:")
try:
    sessions = AudioUtilities.GetAllSessions()
    for session in sessions:
        if session.Process:
            print(f"  - {session.Process.name()}")
except Exception as e:
    print(f"Could not list sessions: {e}")
