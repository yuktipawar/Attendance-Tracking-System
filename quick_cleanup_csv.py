#!/usr/bin/env python3
"""
Quick Cleanup Script (CSV Version)
Removes old students and retrains with only current ones
Works with CSV files instead of Excel
"""

import os
import shutil
import sqlite3
import face_train

def quick_cleanup_for_yuktiipawar_and_tithi():
    """Quick cleanup to keep only yuktiipawar and tithi"""
    
    print("🧹 Quick Cleanup: Keep only yuktiipawar and tithi (CSV Version)")
    print("=" * 60)
    
    # Show current database
    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute("SELECT id, name, section FROM students ORDER BY id")
    students = cur.fetchall()
    
    print("Current students in database:")
    for sid, name, section in students:
        print(f"- ID: {sid} | Name: {name} | Section: {section}")
    
    # Find students to keep (yuktiipawar and tithi)
    students_to_keep = []
    students_to_remove = []
    
    for sid, name, section in students:
        if 'yuktiipawar' in name.lower() or 'tithi' in name.lower():
            students_to_keep.append((sid, name, section))
        else:
            students_to_remove.append((sid, name, section))
    
    print(f"\nStudents to KEEP:")
    for sid, name, section in students_to_keep:
        print(f"✅ ID: {sid} | Name: {name} | Section: {section}")
    
    print(f"\nStudents to REMOVE:")
    for sid, name, section in students_to_remove:
        print(f"❌ ID: {sid} | Name: {name} | Section: {section}")
    
    if not students_to_remove:
        print("\n✅ No cleanup needed - only desired students found!")
        conn.close()
        return
    
    # Confirm cleanup
    confirm = input(f"\nRemove {len(students_to_remove)} students? (y/n): ").lower().strip()
    if confirm != 'y':
        print("Cleanup cancelled")
        conn.close()
        return
    
    # Remove students from database
    for sid, name, section in students_to_remove:
        cur.execute("DELETE FROM students WHERE id=?", (sid,))
        print(f"✅ Removed from database: {name} (ID: {sid})")
    
    conn.commit()
    conn.close()
    
    # Remove dataset folders
    dataset_path = "dataset"
    if os.path.exists(dataset_path):
        for folder in os.listdir(dataset_path):
            folder_path = os.path.join(dataset_path, folder)
            if os.path.isdir(folder_path):
                try:
                    folder_id = int(folder.split("_")[0])
                    # Check if this ID should be removed
                    if any(sid == folder_id for sid, _, _ in students_to_remove):
                        shutil.rmtree(folder_path)
                        print(f"✅ Removed dataset folder: {folder}")
                except:
                    print(f"⚠️  Skipping invalid folder: {folder}")
    
    # Remove old trainer file
    if os.path.exists('trainer/trainer.yml'):
        os.remove('trainer/trainer.yml')
        print("✅ Removed old training model")
    
    # Clean up old attendance files (optional)
    cleanup_old_files = input("\nClean up old attendance files? (y/n): ").lower().strip()
    if cleanup_old_files == 'y':
        attendance_path = "attendance"
        if os.path.exists(attendance_path):
            files_removed = 0
            for file in os.listdir(attendance_path):
                if file.endswith('.csv') or file.endswith('.xlsx'):
                    file_path = os.path.join(attendance_path, file)
                    os.remove(file_path)
                    files_removed += 1
            print(f"✅ Removed {files_removed} old attendance files")
    
    print(f"\n🎉 Cleanup complete! Removed {len(students_to_remove)} students")
    
    # Retrain model
    print("\n🤖 Retraining model with current students...")
    try:
        success = face_train.train_model()
        if success:
            print("✅ Model retrained successfully!")
            print("\n🎉 System is now ready with only yuktiipawar and tithi!")
            print("📄 Note: This version saves attendance as CSV files instead of Excel")
        else:
            print("❌ Model training failed")
    except Exception as e:
        print(f"❌ Training error: {e}")

def show_current_status():
    """Show current system status"""
    print("📊 Current System Status (CSV Version)")
    print("=" * 40)
    
    # Database
    try:
        conn = sqlite3.connect('attendance.db')
        cur = conn.cursor()
        cur.execute("SELECT id, name, section FROM students ORDER BY id")
        students = cur.fetchall()
        conn.close()
        
        print(f"\n👥 Students in Database ({len(students)}):")
        for sid, name, section in students:
            print(f"  ID: {sid:3d} | {name:15s} | Section: {section}")
    except Exception as e:
        print(f"❌ Database error: {e}")
    
    # Datasets
    dataset_path = "dataset"
    if os.path.exists(dataset_path):
        folders = [f for f in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, f))]
        print(f"\n📁 Dataset Folders ({len(folders)}):")
        for folder in folders:
            folder_path = os.path.join(dataset_path, folder)
            try:
                image_count = len([f for f in os.listdir(folder_path) 
                                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                print(f"  {folder:20s} | Images: {image_count:3d}")
            except:
                print(f"  {folder:20s} | Error reading folder")
    
    # Training model
    trainer_exists = os.path.exists('trainer/trainer.yml')
    print(f"\n🤖 Training Model: {'✅ Exists' if trainer_exists else '❌ Missing'}")
    
    # Attendance files
    attendance_path = "attendance"
    if os.path.exists(attendance_path):
        csv_files = [f for f in os.listdir(attendance_path) if f.endswith('.csv')]
        excel_files = [f for f in os.listdir(attendance_path) if f.endswith('.xlsx')]
        print(f"\n📄 Attendance Files:")
        print(f"  CSV files: {len(csv_files)}")
        print(f"  Excel files: {len(excel_files)}")
        if csv_files:
            print("  Recent CSV files:")
            for file in sorted(csv_files)[-3:]:  # Show last 3 files
                print(f"    {file}")

def main():
    print("🚀 Quick Cleanup Tool (CSV Version)")
    print("=" * 35)
    
    show_current_status()
    
    print("\nOptions:")
    print("1. Quick cleanup (keep only yuktiipawar and tithi)")
    print("2. Show status only")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        quick_cleanup_for_yuktiipawar_and_tithi()
    elif choice == "2":
        print("Status shown above")
    else:
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()