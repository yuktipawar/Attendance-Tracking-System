#!/usr/bin/env python3
"""
Smart Attendance System Launcher
Choose between Pandas and No-Pandas versions
"""

import os
import sys
import subprocess

def check_pandas_available():
    """Check if pandas is installed"""
    try:
        import pandas
        import openpyxl
        return True
    except ImportError:
        return False

def show_version_info():
    """Show information about both versions"""
    print("📊 Smart Attendance System - Version Selector")
    print("=" * 55)
    
    pandas_available = check_pandas_available()
    
    print("\n🔍 Available Versions:")
    print("\n1. 📈 PANDAS VERSION (Excel Output)")
    print("   ✅ Creates Excel (.xlsx) files")
    print("   ✅ Professional reports with multiple sheets")
    print("   ✅ Advanced data processing")
    if pandas_available:
        print("   ✅ Dependencies: Available")
    else:
        print("   ❌ Dependencies: Missing (pandas, openpyxl)")
    print("   📁 Run: python app.py")
    
    print("\n2. 📄 NO-PANDAS VERSION (CSV Output)")
    print("   ✅ Creates CSV (.csv) files")
    print("   ✅ Minimal dependencies")
    print("   ✅ Universal compatibility")
    print("   ✅ Better performance")
    print("   ✅ Dependencies: Available (built-in Python)")
    print("   📁 Run: python app_no_pandas.py")
    
    print(f"\n💡 Recommendation:")
    if pandas_available:
        print("   Both versions available - choose based on preference")
        print("   • Excel files → Use Pandas version")
        print("   • CSV files → Use No-Pandas version")
    else:
        print("   Use No-Pandas version (pandas not installed)")

def install_pandas():
    """Install pandas and openpyxl"""
    print("\n📦 Installing pandas and openpyxl...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pandas', 'openpyxl'])
        print("✅ Installation successful!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Installation failed!")
        return False

def launch_version(version):
    """Launch the selected version"""
    if version == "pandas":
        script = "app.py"
        print(f"\n🚀 Launching Pandas version...")
    else:
        script = "app_no_pandas.py"
        print(f"\n🚀 Launching No-Pandas version...")
    
    if not os.path.exists(script):
        print(f"❌ Error: {script} not found!")
        return False
    
    try:
        subprocess.run([sys.executable, script])
        return True
    except KeyboardInterrupt:
        print("\n👋 Application closed by user")
        return True
    except Exception as e:
        print(f"❌ Error launching application: {e}")
        return False

def main():
    show_version_info()
    
    pandas_available = check_pandas_available()
    
    print("\n🎯 What would you like to do?")
    print("1. Launch Pandas version (Excel output)")
    print("2. Launch No-Pandas version (CSV output)")
    if not pandas_available:
        print("3. Install pandas and launch Pandas version")
    print("4. Show system information")
    print("5. Exit")
    
    while True:
        choice = input(f"\nEnter choice (1-{'5' if pandas_available else '6'}): ").strip()
        
        if choice == "1":
            if pandas_available:
                if launch_version("pandas"):
                    break
            else:
                print("❌ Pandas not available. Install it first or use No-Pandas version.")
                install_choice = input("Install pandas now? (y/n): ").lower().strip()
                if install_choice == 'y':
                    if install_pandas():
                        if launch_version("pandas"):
                            break
        
        elif choice == "2":
            if launch_version("no_pandas"):
                break
        
        elif choice == "3" and not pandas_available:
            if install_pandas():
                if launch_version("pandas"):
                    break
        
        elif choice == "4":
            show_system_info()
        
        elif choice == "5" or (choice == "6" and not pandas_available):
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

def show_system_info():
    """Show system information"""
    print("\n🖥️  System Information:")
    print("=" * 30)
    
    print(f"Python version: {sys.version}")
    print(f"Platform: {sys.platform}")
    
    # Check dependencies
    dependencies = [
        ("opencv-python", "cv2"),
        ("opencv-contrib-python", "cv2.face"),
        ("pillow", "PIL"),
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("openpyxl", "openpyxl")
    ]
    
    print("\n📦 Dependencies:")
    for package, import_name in dependencies:
        try:
            if import_name == "cv2.face":
                import cv2
                cv2.face.LBPHFaceRecognizer_create()
                status = "✅ Available"
            else:
                __import__(import_name)
                status = "✅ Available"
        except ImportError:
            status = "❌ Missing"
        except AttributeError:
            status = "❌ Missing (contrib)"
        
        print(f"  {package:20s}: {status}")
    
    # Check files
    print("\n📁 Project Files:")
    files = [
        "app.py",
        "app_no_pandas.py", 
        "face_recognition.py",
        "face_recognition_no_pandas.py",
        "database.py",
        "face_dataset.py",
        "face_train.py"
    ]
    
    for file in files:
        status = "✅ Found" if os.path.exists(file) else "❌ Missing"
        print(f"  {file:30s}: {status}")

if __name__ == "__main__":
    main()