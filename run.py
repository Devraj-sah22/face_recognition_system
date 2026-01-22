# run.py
import sys
import os
import subprocess
import platform

def check_dependencies():
    """Check if all dependencies are installed"""
    required_packages = ['PyQt5', 'opencv-python', 'numpy']
    
    print("🔍 Checking dependencies...")
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} not installed")
            return False
    return True

def main():
    print("=" * 50)
    print("FACE RECOGNITION SYSTEM - PREMIUM DASHBOARD")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        return
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️ Some dependencies are missing.")
        print("Run: pip install PyQt5 opencv-python numpy")
        return
    
    print("\n✅ All dependencies satisfied!")
    print("🚀 Starting application...")
    
    # Import and run main application
    try:
        from main import main as app_main
        app_main()
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all files are in place:")
        print("- main.py")
        print("- core/ folder with face_recognition.py and config.py")
        print("- ui/ folder with main_window.py")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

if __name__ == "__main__":
    main()