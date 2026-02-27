import cv2
import sqlite3
import pandas as pd
from datetime import datetime
import os


def recognize_face(section):
    # Check if trainer file exists
    if not os.path.exists('trainer/trainer.yml'):
        print("❌ Error: trainer/trainer.yml not found!")
        return None, "No trained model found. Please create student datasets first."
    
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read('trainer/trainer.yml')
    except Exception as e:
        print(f"❌ Error loading trained model: {e}")
        return None, f"Error loading model: {e}"

    # Check if cascade file exists
    if not os.path.exists('haarcascade_frontalface_default.xml'):
        print("❌ Error: haarcascade_frontalface_default.xml not found!")
        return None, "Face detection model not found."
    
    faceCascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    
    # Try multiple camera indices
    cam = None
    for camera_index in [0, 1, 2]:
        print(f"🎥 Trying camera index {camera_index}...")
        test_cam = cv2.VideoCapture(camera_index)
        if test_cam.isOpened():
            ret, frame = test_cam.read()
            if ret and frame is not None:
                cam = test_cam
                print(f"✅ Camera {camera_index} working!")
                break
            else:
                test_cam.release()
        else:
            test_cam.release()
    
    if cam is None:
        print("❌ Error: No working camera found!")
        return None, "Camera not accessible. Please check:\n1. Camera permissions\n2. Close other apps using camera\n3. Try different camera"
    
    # Set camera properties for better performance
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cam.set(cv2.CAP_PROP_FPS, 30)
    
    font = cv2.FONT_HERSHEY_SIMPLEX
    attendance = {}
    
    print(f"🎥 Starting attendance for Section {section}")
    print("📋 Instructions:")
    print("   • Look directly at the camera")
    print("   • Stay still for 2-3 seconds when recognized")
    print("   • Press 'q' to quit and save attendance")
    print("   • Press 'r' to reset current session")

    while True:
        ret, img = cam.read()
        
        # Check if frame was read successfully
        if not ret or img is None:
            print("❌ Error: Could not read from camera")
            break
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.1, 6, minSize=(80, 80))

        # Show attendance count on screen
        present_count = len(attendance)
        cv2.putText(img, f"Section {section} - Present: {present_count}", (10, 30), 
                   font, 0.8, (255, 255, 255), 2)
        cv2.putText(img, "Press 'q' to quit, 'r' to reset", (10, 60), 
                   font, 0.6, (255, 255, 255), 1)

        for(x,y,w,h) in faces:
            # Only process faces that are large enough (minimum 80x80 pixels)
            if w < 80 or h < 80:
                label = "Face too small"
                cv2.rectangle(img,(x,y),(x+w,y+h),(0,0,255),2)
                cv2.putText(img,label,(x,y-10),font,0.7,(0,0,255),2)
                continue
                
            id_,conf = recognizer.predict(gray[y:y+h,x:x+w])
            
            # CRITICAL FIX: Add confidence threshold
            # Lower confidence = better match (LBPH works inversely)
            # Typical good matches are < 50, poor matches > 80
            if conf > 70:  # Reject poor matches
                label = f"Unknown (conf: {conf:.1f})"
                cv2.rectangle(img,(x,y),(x+w,y+h),(0,0,255),2)
                cv2.putText(img,label,(x,y-10),font,0.7,(0,0,255),2)
                continue

            conn = sqlite3.connect('attendance.db')
            cur = conn.cursor()
            cur.execute("SELECT name,section FROM students WHERE id=?",(id_,))
            result = cur.fetchone()
            conn.close()

            if result:
                name,sec = result
                if sec==section:
                    # Add time-based deduplication (prevent same person multiple times)
                    current_time = datetime.now()
                    if id_ in attendance:
                        # Check if this person was already marked in last 30 seconds
                        last_time = attendance[id_][2] if len(attendance[id_]) > 2 else None
                        if last_time and (current_time - last_time).seconds < 30:
                            label = f"{name} (Already marked)"
                            color = (0, 255, 255)  # Yellow for already marked
                        else:
                            attendance[id_] = [name, sec, current_time]
                            label = f"{name} ✓ (conf: {conf:.1f})"
                            color = (0, 255, 0)  # Green for newly marked
                            print(f"✅ Marked present: {name} (ID: {id_})")
                    else:
                        attendance[id_] = [name, sec, current_time]
                        label = f"{name} ✓ (conf: {conf:.1f})"
                        color = (0, 255, 0)  # Green for newly marked
                        print(f"✅ Marked present: {name} (ID: {id_})")
                else:
                    label = f"Wrong section (conf: {conf:.1f})"
                    color = (0, 165, 255)  # Orange for wrong section
            else:
                label = f"Not registered (conf: {conf:.1f})"
                color = (0, 0, 255)  # Red for not registered

            cv2.rectangle(img,(x,y),(x+w,y+h),color,2)
            cv2.putText(img,label,(x,y-10),font,0.7,color,2)

        cv2.imshow('Smart Attendance System',img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            # Reset current session
            attendance.clear()
            print("🔄 Session reset - all attendance cleared")

    cam.release()
    cv2.destroyAllWindows()
    
    # Generate attendance data
    attendance_data = save_excel(attendance, section)
    return attendance_data, None



def save_excel(attendance,section):
    date = datetime.now().strftime("%d-%m-%Y")
    current_time = datetime.now().strftime("%H:%M:%S")

    data=[]

    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute("SELECT id,name FROM students WHERE section=?",(section,))
    all_students = cur.fetchall()
    conn.close()

    for sid,name in all_students:
        if sid in attendance:
            # Student was present - get their actual attendance time
            attendance_time = attendance[sid][2] if len(attendance[sid]) > 2 else current_time
            if hasattr(attendance_time, 'strftime'):
                time_str = attendance_time.strftime("%H:%M:%S")
            else:
                time_str = current_time
            status = "Present"
        else:
            time_str = "-"
            status = "Absent"
            
        data.append([sid,name,section,date,time_str,status])

    df = pd.DataFrame(data,columns=["ID","Name","Section","Date","Time","Status"])

    os.makedirs('attendance',exist_ok=True)
    filename = f"attendance/Attendance_{section}_{date}.xlsx"
    df.to_excel(filename,index=False)
    
    present_count = len([s for s in attendance.keys()])
    total_count = len(all_students)
    
    print(f"📊 Attendance Summary:")
    print(f"   Present: {present_count}/{total_count} students")
    print(f"   File saved: {filename}")
    
    # Check if we should generate overall attendance
    check_and_generate_overall_attendance(date)
    
    # Return the attendance data for GUI display
    return {
        'data': data,
        'filename': filename,
        'present_count': present_count,
        'total_count': total_count,
        'section': section,
        'date': date
    }


def check_and_generate_overall_attendance(date):
    """Check if both sections have attendance and generate overall sheet"""
    section_a_file = f"attendance/Attendance_A_{date}.xlsx"
    section_b_file = f"attendance/Attendance_B_{date}.xlsx"
    overall_file = f"attendance/Overall_Attendance_{date}.xlsx"
    
    # Check if both section files exist and overall doesn't exist yet
    if (os.path.exists(section_a_file) and os.path.exists(section_b_file) and 
        not os.path.exists(overall_file)):
        
        try:
            print("🔄 Generating overall attendance sheet...")
            
            # Read both section files
            df_a = pd.read_excel(section_a_file)
            df_b = pd.read_excel(section_b_file)
            
            # Combine data
            all_data = []
            all_data.extend(df_a.values.tolist())
            all_data.extend(df_b.values.tolist())
            
            columns = ["ID", "Name", "Section", "Date", "Time", "Status"]
            df_overall = pd.DataFrame(all_data, columns=columns)
            df_overall = df_overall.sort_values(['Section', 'ID'])
            
            # Calculate statistics
            total_students = len(df_overall)
            present_students = len(df_overall[df_overall['Status'] == 'Present'])
            absent_students = total_students - present_students
            
            # Save overall attendance with multiple sheets
            with pd.ExcelWriter(overall_file, engine='openpyxl') as writer:
                # Main sheet
                df_overall.to_excel(writer, sheet_name='Overall_Attendance', index=False)
                
                # Summary sheet
                summary_data = [
                    ['Overall Summary', '', '', '', '', ''],
                    ['Total Students', total_students, '', '', '', ''],
                    ['Present', present_students, '', '', '', ''],
                    ['Absent', absent_students, '', '', '', ''],
                    ['Attendance Rate', f"{(present_students/total_students)*100:.1f}%", '', '', '', ''],
                    ['', '', '', '', '', ''],
                    ['Section A', len(df_a[df_a['Status'] == 'Present']), f"/{len(df_a)}", '', '', ''],
                    ['Section B', len(df_b[df_b['Status'] == 'Present']), f"/{len(df_b)}", '', '', '']
                ]
                
                df_summary = pd.DataFrame(summary_data, columns=columns)
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
                
                # Individual sections
                df_a.to_excel(writer, sheet_name='Section_A', index=False)
                df_b.to_excel(writer, sheet_name='Section_B', index=False)
            
            print(f"✅ Overall attendance generated: {overall_file}")
            print(f"📈 Overall stats: {present_students}/{total_students} present ({(present_students/total_students)*100:.1f}%)")
            
        except Exception as e:
            print(f"❌ Error generating overall attendance: {e}")