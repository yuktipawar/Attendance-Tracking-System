#!/usr/bin/env python3
"""
Test script to debug face recognition issues
Run this to test recognition accuracy and confidence levels
"""

import cv2
import sqlite3
import numpy as np
from datetime import datetime
import os

def test_recognition():
    """Test face recognition with detailed logging"""
    
    # Check if trainer file exists
    if not os.path.exists('trainer/trainer.yml'):
        print("❌ Error: trainer/trainer.yml not found!")
        print("Please run 'Capture Face Dataset' first to create training data.")
        return
    
    # Load recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read('trainer/trainer.yml')
    
    # Load face detector
    faceCascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    
    # Start camera
    cam = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    print("🎥 Starting recognition test...")
    print("📋 This will show detailed confidence scores for debugging")
    print("Press 'q' to quit, 's' to save a test image")
    
    frame_count = 0
    
    while True:
        ret, img = cam.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.1, 6, minSize=(80, 80))
        
        frame_count += 1
        
        for i, (x, y, w, h) in enumerate(faces):
            # Extract face region
            face_roi = gray[y:y+h, x:x+w]
            
            # Get prediction
            id_, conf = recognizer.predict(face_roi)
            
            # Get student info from database
            conn = sqlite3.connect('attendance.db')
            cur = conn.cursor()
            cur.execute("SELECT name,section FROM students WHERE id=?", (id_,))
            result = cur.fetchone()
            conn.close()
            
            # Determine label and color based on confidence
            if conf <= 50:
                color = (0, 255, 0)  # Green - excellent match
                confidence_level = "EXCELLENT"
            elif conf <= 70:
                color = (0, 255, 255)  # Yellow - good match
                confidence_level = "GOOD"
            elif conf <= 90:
                color = (0, 165, 255)  # Orange - poor match
                confidence_level = "POOR"
            else:
                color = (0, 0, 255)  # Red - very poor match
                confidence_level = "REJECT"
            
            if result and conf <= 70:
                name, section = result
                label = f"{name} ({confidence_level})"
                detail = f"ID:{id_} Conf:{conf:.1f} Sec:{section}"
            else:
                label = f"Unknown ({confidence_level})"
                detail = f"ID:{id_} Conf:{conf:.1f}"
            
            # Draw rectangle and labels
            cv2.rectangle(img, (x, y), (x+w, y+h), color, 2)
            cv2.putText(img, label, (x, y-10), font, 0.8, color, 2)
            cv2.putText(img, detail, (x, y+h+20), font, 0.6, color, 1)
            
            # Log to console every 30 frames
            if frame_count % 30 == 0:
                print(f"Frame {frame_count}: Face {i+1} - {label} - {detail}")
        
        # Show frame info
        cv2.putText(img, f"Frame: {frame_count}", (10, 30), font, 0.7, (255, 255, 255), 2)
        cv2.putText(img, "Press 'q' to quit, 's' to save", (10, 60), font, 0.6, (255, 255, 255), 1)
        
        cv2.imshow('Recognition Test', img)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # Save current frame for analysis
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_frame_{timestamp}.jpg"
            cv2.imwrite(filename, img)
            print(f"💾 Saved test frame: {filename}")
    
    cam.release()
    cv2.destroyAllWindows()
    print("🏁 Recognition test completed")

def show_database_info():
    """Show current database contents"""
    try:
        conn = sqlite3.connect('attendance.db')
        cur = conn.cursor()
        cur.execute("SELECT id, name, section FROM students ORDER BY id")
        students = cur.fetchall()
        conn.close()
        
        print("\n📚 Current Students in Database:")
        print("-" * 40)
        for sid, name, section in students:
            print(f"ID: {sid:3d} | Name: {name:15s} | Section: {section}")
        print("-" * 40)
        print(f"Total: {len(students)} students")
        
    except Exception as e:
        print(f"❌ Error reading database: {e}")

def check_training_data():
    """Check training dataset structure"""
    dataset_path = "dataset"
    
    if not os.path.exists(dataset_path):
        print("❌ Dataset folder not found!")
        return
    
    print("\n📁 Training Dataset Analysis:")
    print("-" * 50)
    
    total_images = 0
    for folder in os.listdir(dataset_path):
        folder_path = os.path.join(dataset_path, folder)
        
        if not os.path.isdir(folder_path):
            continue
        
        try:
            sid = int(folder.split("_")[0])
            name = folder.split("_", 1)[1] if "_" in folder else "Unknown"
        except:
            print(f"⚠️  Invalid folder name: {folder}")
            continue
        
        image_files = [f for f in os.listdir(folder_path) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        image_count = len(image_files)
        total_images += image_count
        
        status = "✅" if image_count >= 50 else "⚠️ " if image_count >= 20 else "❌"
        print(f"{status} ID: {sid:3d} | {name:15s} | Images: {image_count:3d}")
    
    print("-" * 50)
    print(f"Total images: {total_images}")
    print("\nRecommendations:")
    print("✅ Good: 50+ images per person")
    print("⚠️  Okay: 20-49 images per person") 
    print("❌ Poor: <20 images per person")

if __name__ == "__main__":
    print("🔍 Face Recognition Debug Tool")
    print("=" * 40)
    
    # Show current database
    show_database_info()
    
    # Check training data
    check_training_data()
    
    # Ask user what to do
    print("Options:")
    print("1. Test live recognition (camera)")
    print("2. Test camera only")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        test_recognition()
    elif choice == "2":
        import camera_test
        camera_test.test_camera()
    else:
        print("👋 Goodbye!")