import tkinter as tk
from tkinter import messagebox, ttk
import os
import sqlite3
import platform
import subprocess
import sys
import database
import face_dataset
import face_train
import face_recognition_no_pandas
import camera_test
import csv

# DB init
database.create_tables()

root = tk.Tk()
root.title("Smart Attendance System (No Pandas)")
root.geometry("1200x700")
root.configure(bg="#0F172A")

# Global variable to store attendance results
attendance_results = None

# Title
tk.Label(root,text="SMART ATTENDANCE SYSTEM (CSV VERSION)",
         font=("Segoe UI",24,"bold"),
         bg="#0F172A",fg="#38BDF8").pack(pady=15)

main = tk.Frame(root,bg="#0F172A")
main.pack(expand=True,fill="both")

left = tk.Frame(main,bg="#020617",bd=0)
left.pack(side="left",fill="both",expand=True,padx=15,pady=15)

right = tk.Frame(main,bg="#020617",bd=0)
right.pack(side="right",fill="both",expand=True,padx=15,pady=15)


def register_student():
    sid = entry_id.get()
    name = entry_name.get()
    section = section_var.get()

    if sid=="" or name=="":
        messagebox.showerror("Error","Fill all fields")
        return

    database.add_student(int(sid), name, section)
    messagebox.showinfo("Success",f"{name} Registered")


def create_dataset():
    sid = entry_id.get()
    name = entry_name.get()

    if sid=="" or name=="":
        messagebox.showerror("Error","Enter ID & Name")
        return

    try:
        sid_int = int(sid)
    except ValueError:
        messagebox.showerror("Error", "Student ID must be a number")
        return

    # Check if student already exists
    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute("SELECT name FROM students WHERE id=?", (sid_int,))
    existing = cur.fetchone()
    conn.close()
    
    if existing:
        result = messagebox.askyesno("Student Exists", 
                                   f"Student ID {sid} already exists as '{existing[0]}'.\n"
                                   f"Do you want to create new dataset for '{name}'?")
        if not result:
            return

    messagebox.showinfo("Instructions", 
                       "Dataset capture will start.\n\n"
                       "Instructions:\n"
                       "• Look directly at the camera\n"
                       "• Keep your face centered\n"
                       "• Avoid shadows and ensure good lighting\n"
                       "• Move slightly to capture different angles\n"
                       "• 100 high-quality images will be captured\n\n"
                       "Press OK to start, then press 'q' to stop early.")

    face_dataset.create_dataset(sid_int, name)
    
    # Train model after dataset creation
    success = face_train.train_model()
    
    if success:
        messagebox.showinfo("Success", 
                           f"✅ Dataset created and model trained successfully!\n\n"
                           f"Student: {name} (ID: {sid})\n"
                           f"You can now use face recognition for attendance.")
    else:
        messagebox.showerror("Error", 
                           "❌ Training failed!\n"
                           "Please check if dataset was created properly.")


def start_attendance():
    global attendance_results
    section = section_var.get()
    
    # Check if trainer file exists
    if not os.path.exists('trainer/trainer.yml'):
        messagebox.showerror("Error", 
                           "❌ No trained model found!\n\n"
                           "Please create at least one student dataset first:\n"
                           "1. Enter student ID and name\n"
                           "2. Click 'Capture Face Dataset'\n"
                           "3. Then try attendance again")
        return
    
    # Check if there are students in the selected section
    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students WHERE section=?", (section,))
    count = cur.fetchone()[0]
    conn.close()
    
    if count == 0:
        messagebox.showwarning("No Students", 
                             f"❌ No students found in Section {section}!\n\n"
                             f"Please register students for Section {section} first.")
        return
    
    # Hide attendance results while camera is running
    hide_attendance_results()
    
    messagebox.showinfo("Starting Attendance", 
                       f"📹 Starting webcam attendance for Section {section}\n\n"
                       f"Instructions:\n"
                       f"• Students should look directly at camera\n"
                       f"• Green box = recognized student\n"
                       f"• Red box = unknown/poor quality\n"
                       f"• Yellow box = already marked\n"
                       f"• Press 'q' to stop and save attendance\n"
                       f"• Press 'r' to reset current session")
    
    # Start face recognition
    try:
        attendance_data, error_msg = face_recognition_no_pandas.recognize_face(section)
        
        if error_msg:
            messagebox.showerror("Camera Error", error_msg)
            return
        
        if attendance_data:
            attendance_results = attendance_data
            show_attendance_results()
            
            if section == "BOTH":
                # Mixed section attendance
                messagebox.showinfo("Attendance Complete", 
                                  f"✅ Mixed Section Attendance Complete!\n\n"
                                  f"Overall: {attendance_data['present_count']}/{attendance_data['total_count']} students present\n"
                                  f"Section A: {attendance_data['section_a_present']}/{attendance_data['section_a_total']}\n"
                                  f"Section B: {attendance_data['section_b_present']}/{attendance_data['section_b_total']}\n\n"
                                  f"Files created:\n"
                                  f"• Overall: {attendance_data['filename']}\n"
                                  f"• Summary: {attendance_data['summary_file']}")
            else:
                # Single section attendance
                overall_file = f"attendance/Overall_Attendance_{attendance_data['date']}.csv"
                if os.path.exists(overall_file):
                    messagebox.showinfo("Attendance Complete", 
                                      f"✅ Attendance saved successfully!\n\n"
                                      f"Present: {attendance_data['present_count']}/{attendance_data['total_count']} students\n"
                                      f"Section file: {attendance_data['filename']}\n"
                                      f"📊 Overall attendance: {overall_file}")
                else:
                    messagebox.showinfo("Attendance Complete", 
                                      f"✅ Attendance saved successfully!\n\n"
                                      f"Present: {attendance_data['present_count']}/{attendance_data['total_count']} students\n"
                                      f"File: {attendance_data['filename']}\n\n"
                                      f"💡 Take attendance for other section to generate overall report")
        else:
            messagebox.showwarning("No Data", "No attendance data was recorded.")
            
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")


def show_attendance_results():
    """Display attendance results in a table"""
    global attendance_results
    
    if not attendance_results:
        return
    
    # Clear right panel
    for widget in right.winfo_children():
        widget.destroy()
    
    # Title
    tk.Label(right, text="📊 Attendance Results", 
             font=("Segoe UI", 18, "bold"), bg="#020617", fg="#38BDF8").pack(pady=10)
    
    # Summary
    summary_frame = tk.Frame(right, bg="#020617")
    summary_frame.pack(pady=10, fill="x", padx=20)
    
    if attendance_results['section'] == 'BOTH':
        tk.Label(summary_frame, text="Mixed Section Attendance (A+B)", 
                 font=("Segoe UI", 12, "bold"), bg="#020617", fg="#38BDF8").pack(anchor="w")
        tk.Label(summary_frame, text=f"Date: {attendance_results['date']}", 
                 font=("Segoe UI", 12), bg="#020617", fg="white").pack(anchor="w")
        tk.Label(summary_frame, text=f"Overall: {attendance_results['present_count']}/{attendance_results['total_count']} students", 
                 font=("Segoe UI", 12, "bold"), bg="#020617", fg="#16A34A").pack(anchor="w")
        
        if 'section_a_present' in attendance_results:
            tk.Label(summary_frame, text=f"Section A: {attendance_results['section_a_present']}/{attendance_results['section_a_total']}", 
                     font=("Segoe UI", 11), bg="#020617", fg="white").pack(anchor="w")
        if 'section_b_present' in attendance_results:
            tk.Label(summary_frame, text=f"Section B: {attendance_results['section_b_present']}/{attendance_results['section_b_total']}", 
                     font=("Segoe UI", 11), bg="#020617", fg="white").pack(anchor="w")
    else:
        tk.Label(summary_frame, text=f"Section: {attendance_results['section']}", 
                 font=("Segoe UI", 12, "bold"), bg="#020617", fg="white").pack(anchor="w")
        tk.Label(summary_frame, text=f"Date: {attendance_results['date']}", 
                 font=("Segoe UI", 12), bg="#020617", fg="white").pack(anchor="w")
        tk.Label(summary_frame, text=f"Present: {attendance_results['present_count']}/{attendance_results['total_count']} students", 
                 font=("Segoe UI", 12, "bold"), bg="#020617", fg="#16A34A").pack(anchor="w")
    
    # Create Treeview for attendance table
    table_frame = tk.Frame(right, bg="#020617")
    table_frame.pack(pady=10, fill="both", expand=True, padx=20)
    
    # Scrollbars
    v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
    h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal")
    
    # Treeview
    tree = ttk.Treeview(table_frame, columns=("ID", "Name", "Section", "Time", "Status"), 
                        show="headings", yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
    
    # Configure scrollbars
    v_scrollbar.config(command=tree.yview)
    h_scrollbar.config(command=tree.xview)
    
    # Define headings
    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Section", text="Section")
    tree.heading("Time", text="Time")
    tree.heading("Status", text="Status")
    
    # Configure column widths
    tree.column("ID", width=60, anchor="center")
    tree.column("Name", width=150, anchor="w")
    tree.column("Section", width=80, anchor="center")
    tree.column("Time", width=100, anchor="center")
    tree.column("Status", width=100, anchor="center")
    
    # Insert data
    for row in attendance_results['data']:
        sid, name, section, date, time_str, status = row
        # Color coding for status
        if status == "Present":
            tree.insert("", "end", values=(sid, name, section, time_str, status), tags=("present",))
        else:
            tree.insert("", "end", values=(sid, name, section, time_str, status), tags=("absent",))
    
    # Configure tags for colors
    tree.tag_configure("present", background="#16A34A", foreground="white")
    tree.tag_configure("absent", background="#DC2626", foreground="white")
    
    # Pack table and scrollbars
    tree.grid(row=0, column=0, sticky="nsew")
    v_scrollbar.grid(row=0, column=1, sticky="ns")
    h_scrollbar.grid(row=1, column=0, sticky="ew")
    
    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)
    
    # Buttons
    button_frame = tk.Frame(right, bg="#020617")
    button_frame.pack(pady=10, fill="x", padx=20)
    
    tk.Button(button_frame, text="📁 Open CSV File", 
              command=lambda: open_csv_file(attendance_results['filename']),
              bg="#0284C7", fg="white", font=("Segoe UI", 11, "bold")).pack(side="left", padx=5)
    
    tk.Button(button_frame, text="🔄 New Attendance", 
              command=hide_attendance_results,
              bg="#16A34A", fg="white", font=("Segoe UI", 11, "bold")).pack(side="left", padx=5)


def hide_attendance_results():
    """Hide attendance results and show attendance panel"""
    # Clear right panel
    for widget in right.winfo_children():
        widget.destroy()
    
    # Restore original right panel content
    tk.Label(right,text="Attendance Panel",
             font=("Segoe UI",18,"bold"),bg="#020617",fg="#38BDF8").pack(pady=30)

    tk.Button(right,text="Start Webcam Attendance",
              command=start_attendance,bg="#F97316",fg="white",
              font=("Segoe UI",15,"bold"),height=2).pack(pady=50,fill="x",padx=60)

    tk.Label(right,text="Press Q to Stop Camera",
             font=("Segoe UI",12,"bold"),bg="#020617",fg="red").pack()


def open_csv_file(filename):
    """Open CSV file with default application"""
    try:
        if platform.system() == "Windows":
            os.startfile(filename)
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(["open", filename])
        else:  # Linux
            subprocess.run(["xdg-open", filename])
    except Exception as e:
        messagebox.showerror("Error", f"Could not open file: {e}")


def open_debug_tool():
    try:
        subprocess.Popen([sys.executable, "test_recognition.py"])
        messagebox.showinfo("Debug Tool", "Debug tool opened in separate window")
    except Exception as e:
        messagebox.showerror("Error", f"Could not open debug tool: {e}")


def test_camera():
    """Test camera functionality"""
    try:
        camera_test.test_camera()
    except Exception as e:
        messagebox.showerror("Error", f"Camera test failed: {e}")


def generate_overall_csv():
    """Generate overall attendance CSV manually"""
    try:
        from datetime import datetime
        date = datetime.now().strftime("%d-%m-%Y")
        
        # Ensure attendance directory exists
        os.makedirs('attendance', exist_ok=True)
        
        section_a_file = f"attendance/Attendance_A_{date}.csv"
        section_b_file = f"attendance/Attendance_B_{date}.csv"
        
        print(f"Looking for files:")
        print(f"Section A: {section_a_file} - {'EXISTS' if os.path.exists(section_a_file) else 'NOT FOUND'}")
        print(f"Section B: {section_b_file} - {'EXISTS' if os.path.exists(section_b_file) else 'NOT FOUND'}")
        
        if not os.path.exists(section_a_file) and not os.path.exists(section_b_file):
            messagebox.showwarning("No Files", 
                                 f"No attendance files found for today ({date})\n\n"
                                 f"Expected files:\n"
                                 f"• {section_a_file}\n"
                                 f"• {section_b_file}\n\n"
                                 f"Take attendance first, then try again.")
            return
        
        all_data = []
        sections_found = []
        
        # Read Section A if exists
        if os.path.exists(section_a_file):
            try:
                with open(section_a_file, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    next(reader)  # Skip header
                    for row in reader:
                        all_data.append(row)
                sections_found.append("A")
                print(f"✅ Read Section A: {len([row for row in all_data if row[2] == 'A'])} students")
            except Exception as e:
                print(f"❌ Error reading Section A: {e}")
        
        # Read Section B if exists
        if os.path.exists(section_b_file):
            try:
                with open(section_b_file, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    next(reader)  # Skip header
                    section_b_data = []
                    for row in reader:
                        all_data.append(row)
                        section_b_data.append(row)
                sections_found.append("B")
                print(f"✅ Read Section B: {len(section_b_data)} students")
            except Exception as e:
                print(f"❌ Error reading Section B: {e}")
        
        if not all_data:
            messagebox.showwarning("No Data", "No attendance data found in files")
            return
        
        # Sort data by section and ID
        all_data.sort(key=lambda x: (x[2], int(x[0])))
        
        # Save overall CSV
        overall_file = f"attendance/Overall_Attendance_{date}.csv"
        with open(overall_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["ID", "Name", "Section", "Date", "Time", "Status"])
            writer.writerows(all_data)
        
        # Calculate and save summary
        total = len(all_data)
        present = len([row for row in all_data if row[5] == 'Present'])
        
        summary_file = f"attendance/Summary_{date}.csv"
        with open(summary_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Description", "Value"])
            writer.writerow(["Total Students", total])
            writer.writerow(["Present", present])
            writer.writerow(["Absent", total - present])
            writer.writerow(["Attendance Rate", f"{(present/total)*100:.1f}%"])
            writer.writerow(["Sections Found", ", ".join(sections_found)])
        
        print(f"✅ Generated overall attendance: {overall_file}")
        print(f"✅ Generated summary: {summary_file}")
        
        messagebox.showinfo("Success", 
                           f"✅ Overall attendance generated!\n\n"
                           f"Files created:\n"
                           f"• {overall_file}\n"
                           f"• {summary_file}\n\n"
                           f"Statistics:\n"
                           f"Present: {present}/{total} ({(present/total)*100:.1f}%)\n"
                           f"Sections: {', '.join(sections_found)}")
        
        # Ask if user wants to open the file
        open_file = messagebox.askyesno("Open File", "Open the overall attendance file now?")
        if open_file:
            open_csv_file(overall_file)
        
    except Exception as e:
        print(f"❌ Error in generate_overall_csv: {e}")
        messagebox.showerror("Error", f"Could not generate overall attendance:\n{e}")


# LEFT PANEL
tk.Label(left,text="Student Registration",
         font=("Segoe UI",18,"bold"),bg="#020617",fg="#38BDF8").pack(pady=15)

style = {"font":("Segoe UI",13),"bg":"#020617","fg":"white"}

tk.Label(left,text="Student ID",**style).pack(pady=5)
entry_id = tk.Entry(left,font=("Segoe UI",14))
entry_id.pack(pady=5,fill="x",padx=40)

tk.Label(left,text="Student Name",**style).pack(pady=5)
entry_name = tk.Entry(left,font=("Segoe UI",14))
entry_name.pack(pady=5,fill="x",padx=40)

section_var = tk.StringVar(value="A")

tk.Label(left,text="Section",**style).pack(pady=5)
tk.Radiobutton(left,text="Section A",variable=section_var,value="A",
               bg="#020617",fg="white",selectcolor="#020617").pack()
tk.Radiobutton(left,text="Section B",variable=section_var,value="B",
               bg="#020617",fg="white",selectcolor="#020617").pack()
tk.Radiobutton(left,text="Both Sections (A+B)",variable=section_var,value="BOTH",
               bg="#020617",fg="white",selectcolor="#020617").pack()

tk.Button(left,text="Register Student",
          command=register_student,bg="#0284C7",fg="white",
          font=("Segoe UI",13,"bold")).pack(pady=10,fill="x",padx=40)

tk.Button(left,text="Capture Face Dataset",
          command=create_dataset,bg="#16A34A",fg="white",
          font=("Segoe UI",13,"bold")).pack(pady=10,fill="x",padx=40)

tk.Button(left,text="🔍 Debug Recognition",
          command=open_debug_tool,bg="#7C3AED",fg="white",
          font=("Segoe UI",11,"bold")).pack(pady=5,fill="x",padx=40)

tk.Button(left,text="📹 Test Camera",
          command=test_camera,bg="#DC2626",fg="white",
          font=("Segoe UI",11,"bold")).pack(pady=5,fill="x",padx=40)

tk.Button(left,text="📊 Generate Overall CSV",
          command=generate_overall_csv,bg="#059669",fg="white",
          font=("Segoe UI",11,"bold")).pack(pady=5,fill="x",padx=40)

# RIGHT PANEL
hide_attendance_results()  # Initialize the right panel

root.mainloop()