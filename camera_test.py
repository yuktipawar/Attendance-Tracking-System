#!/usr/bin/env python3
"""
Camera Test Utility
Quick test to check if camera is working properly
"""

import cv2
import sys

def test_camera():
    """Test camera functionality"""
    print("🎥 Camera Test Utility")
    print("=" * 30)
    
    # Test multiple camera indices
    working_cameras = []
    
    for i in range(5):  # Test cameras 0-4
        print(f"Testing camera index {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                height, width = frame.shape[:2]
                print(f"✅ Camera {i}: Working ({width}x{height})")
                working_cameras.append(i)
            else:
                print(f"❌ Camera {i}: Opens but no frame")
        else:
            print(f"❌ Camera {i}: Cannot open")
        
        cap.release()
    
    if not working_cameras:
        print("\n❌ No working cameras found!")
        print("\nTroubleshooting:")
        print("1. Check if camera is connected")
        print("2. Close other apps using camera (Skype, Teams, etc.)")
        print("3. Check camera permissions")
        print("4. Try different USB port")
        return False
    
    print(f"\n✅ Found {len(working_cameras)} working camera(s): {working_cameras}")
    
    # Test the first working camera
    camera_index = working_cameras[0]
    print(f"\n🎥 Testing camera {camera_index} with live preview...")
    print("Press 'q' to quit, 's' to save test image")
    
    cap = cv2.VideoCapture(camera_index)
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to read frame")
            break
        
        frame_count += 1
        
        # Add frame info
        cv2.putText(frame, f"Camera {camera_index} - Frame {frame_count}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to quit, 's' to save", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow('Camera Test', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f"camera_test_{camera_index}.jpg"
            cv2.imwrite(filename, frame)
            print(f"💾 Saved test image: {filename}")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"✅ Camera test completed. Processed {frame_count} frames.")
    return True

def check_opencv():
    """Check OpenCV installation"""
    try:
        print(f"OpenCV version: {cv2.__version__}")
        
        # Check if contrib modules are available
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            print("✅ OpenCV contrib modules available")
        except AttributeError:
            print("❌ OpenCV contrib modules not available")
            print("Install with: pip install opencv-contrib-python")
            return False
        
        return True
    except ImportError:
        print("❌ OpenCV not installed")
        print("Install with: pip install opencv-python opencv-contrib-python")
        return False

def main():
    print("🔍 Smart Attendance System - Camera Diagnostics")
    print("=" * 50)
    
    # Check OpenCV
    if not check_opencv():
        return
    
    # Test camera
    if test_camera():
        print("\n✅ Camera test successful!")
        print("Your camera should work with the attendance system.")
    else:
        print("\n❌ Camera test failed!")
        print("Please fix camera issues before using attendance system.")

if __name__ == "__main__":
    main()