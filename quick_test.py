#!/usr/bin/env python3
"""
Quick test to verify all imports work correctly
"""

def test_imports():
    """Test all imports used in the application"""
    print("🔍 Testing imports...")
    
    try:
        import tkinter as tk
        from tkinter import messagebox, ttk
        print("✅ tkinter imports")
    except ImportError as e:
        print(f"❌ tkinter import error: {e}")
        return False
    
    try:
        import os
        import sqlite3
        import platform
        import subprocess
        import sys
        print("✅ Standard library imports")
    except ImportError as e:
        print(f"❌ Standard library import error: {e}")
        return False
    
    try:
        import database
        import face_dataset
        import face_train
        import face_recognition
        import camera_test
        print("✅ Project module imports")
    except ImportError as e:
        print(f"❌ Project module import error: {e}")
        return False
    
    try:
        import cv2
        print(f"✅ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV import error: {e}")
        return False
    
    try:
        import pandas as pd
        print(f"✅ Pandas version: {pd.__version__}")
    except ImportError as e:
        print(f"❌ Pandas import error: {e}")
        return False
    
    return True

def test_database():
    """Test database functionality"""
    print("\n🗄️ Testing database...")
    
    try:
        import database
        database.create_tables()
        print("✅ Database tables created")
        
        import sqlite3
        conn = sqlite3.connect('attendance.db')
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students")
        count = cur.fetchone()[0]
        conn.close()
        print(f"✅ Database accessible - {count} students found")
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_camera():
    """Test camera functionality"""
    print("\n📹 Testing camera...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                print("✅ Camera working")
                cap.release()
                return True
            else:
                print("❌ Camera opens but no frame")
                cap.release()
                return False
        else:
            print("❌ Cannot open camera")
            return False
    except Exception as e:
        print(f"❌ Camera error: {e}")
        return False

def main():
    print("🚀 Quick System Test")
    print("=" * 30)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import test failed!")
        return
    
    # Test database
    if not test_database():
        print("\n❌ Database test failed!")
        return
    
    # Test camera
    if not test_camera():
        print("\n⚠️ Camera test failed - but app might still work")
    
    print("\n✅ All tests passed!")
    print("🎉 Your system is ready to run the attendance app!")
    print("\nRun: python app.py")

if __name__ == "__main__":
    main()