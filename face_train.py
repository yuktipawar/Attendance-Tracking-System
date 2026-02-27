import cv2
import numpy as np
from PIL import Image
import os

recognizer = cv2.face.LBPHFaceRecognizer_create()
dataset_path = "dataset"
trainer_path = "trainer/trainer.yml"


def train_model():
    faces = []
    ids = []
    
    print("Starting model training...")
    
    # Create trainer directory if it doesn't exist
    os.makedirs("trainer", exist_ok=True)
    
    # Process each person's folder
    for folder in os.listdir(dataset_path):
        folder_path = os.path.join(dataset_path, folder)
        
        # Skip if not a directory
        if not os.path.isdir(folder_path):
            continue
            
        # Extract student ID from folder name (format: ID_name)
        try:
            sid = int(folder.split("_")[0])
        except (ValueError, IndexError):
            print(f"Skipping invalid folder: {folder}")
            continue
        
        image_count = 0
        
        # Process each image in the person's folder
        for img_file in os.listdir(folder_path):
            if not img_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
                
            img_path = os.path.join(folder_path, img_file)
            
            try:
                # Load and convert image
                pil_image = Image.open(img_path).convert('L')
                img_np = np.array(pil_image, 'uint8')
                
                # Validate image quality
                if img_np.size == 0:
                    print(f"Skipping empty image: {img_path}")
                    continue
                
                # Resize to standard size for consistency
                img_np = cv2.resize(img_np, (200, 200))
                
                faces.append(img_np)
                ids.append(sid)
                image_count += 1
                
            except Exception as e:
                print(f"Error processing {img_path}: {e}")
                continue
        
        print(f"Processed {image_count} images for student ID {sid}")
    
    if len(faces) == 0:
        print("Error: No valid training images found!")
        return False
    
    print(f"Training model with {len(faces)} images from {len(set(ids))} students...")
    
    # Train the recognizer
    recognizer.train(faces, np.array(ids))
    recognizer.save(trainer_path)
    
    print(f"✅ Model training completed successfully!")
    print(f"Trained on {len(faces)} images from {len(set(ids))} different students")
    print(f"Model saved to: {trainer_path}")
    
    return True