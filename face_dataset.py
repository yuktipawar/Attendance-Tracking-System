import cv2
import os
import numpy as np

def create_dataset(sid,name):
    cam = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

    folder = f"dataset/{sid}_{name}"
    os.makedirs(folder,exist_ok=True)

    count = 0
    quality_threshold = 100  # Minimum face size
    
    print(f"Creating dataset for {name} (ID: {sid})")
    print("Look directly at camera. Press 'q' to quit early.")
    
    while True:
        ret, img = cam.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Better detection parameters
        faces = detector.detectMultiScale(gray, 1.1, 6, minSize=(100, 100))

        for(x,y,w,h) in faces:
            # Quality checks
            face_roi = gray[y:y+h, x:x+w]
            
            # Check face size
            if w < quality_threshold or h < quality_threshold:
                cv2.rectangle(img,(x,y),(x+w,y+h),(0,0,255),2)
                cv2.putText(img, "Face too small", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
                continue
            
            # Check if face is roughly centered and frontal
            face_center_x = x + w//2
            face_center_y = y + h//2
            img_center_x = img.shape[1]//2
            img_center_y = img.shape[0]//2
            
            # Face should be reasonably centered
            if abs(face_center_x - img_center_x) > img.shape[1]//3:
                cv2.rectangle(img,(x,y),(x+w,y+h),(255,0,0),2)
                cv2.putText(img, "Center your face", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)
                continue
            
            # Check image sharpness using Laplacian variance
            laplacian_var = cv2.Laplacian(face_roi, cv2.CV_64F).var()
            if laplacian_var < 100:  # Blurry image
                cv2.rectangle(img,(x,y),(x+w,y+h),(0,255,255),2)
                cv2.putText(img, "Image blurry", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)
                continue
            
            # Good quality face - save it
            count += 1
            filename = f"{folder}/{count}.jpg"
            cv2.imwrite(filename, face_roi)
            
            # Visual feedback
            cv2.rectangle(img,(x,y),(x+w,y+h),(0,255,0),2)
            cv2.putText(img, f"Captured: {count}/100", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            
            print(f"Captured image {count}/100 - Quality: {laplacian_var:.1f}")

        # Show progress
        cv2.putText(img, f"Dataset: {count}/100 images", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        cv2.putText(img, "Press 'q' to quit", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        cv2.imshow('Dataset Capture', img)

        if cv2.waitKey(1) & 0xFF == ord('q') or count >= 100:
            break

    cam.release()
    cv2.destroyAllWindows()
    
    if count < 50:
        print(f"Warning: Only {count} images captured. Minimum 50 recommended.")
    else:
        print(f"Dataset creation completed: {count} high-quality images saved.")
    cv2.destroyAllWindows()