# install_final.py
import subprocess
import sys
import os

def run_command(cmd):
    """Run a command and return success status"""
    try:
        print(f"Running: {cmd}")
        subprocess.check_call(cmd, shell=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {cmd}")
        print(f"Error: {e}")
        return False

def main():
    print("=" * 60)
    print("FACE RECOGNITION SYSTEM - FINAL SETUP")
    print("=" * 60)
    
    # Check if we're in virtual environment
    if not hasattr(sys, 'real_prefix') and not hasattr(sys, 'base_prefix') != sys.prefix:
        print("⚠️  Not in virtual environment. Creating one...")
        run_command("python -m venv venv")
        print("✅ Virtual environment created")
        print("Please activate it and run this script again:")
        print("Windows: .\\venv\\Scripts\\activate")
        print("Then: python install_final.py")
        return
    
    print("📦 Installing required packages...")
    print("-" * 40)
    
    packages = [
        "pip install PyQt5",
        "pip install opencv-contrib-python",
        "pip install numpy",
        "pip install Pillow",
        "pip install qdarkstyle"
    ]
    
    for cmd in packages:
        if not run_command(cmd):
            print(f"❌ Failed to install: {cmd}")
            return
    
    print("\n📁 Creating project structure...")
    print("-" * 40)
    
    directories = [
        "data/faces",
        "data/models", 
        "assets",
        "utils",
        "core",
        "ui"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created: {directory}")
    
    # Create __init__.py files
    for module in ["utils", "core", "ui"]:
        init_file = os.path.join(module, "__init__.py")
        with open(init_file, "w") as f:
            f.write("# Package initialization\n")
        print(f"✅ Created: {init_file}")
    
    print("\n" + "=" * 60)
    print("✅ SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n🎯 NEXT STEPS:")
    print("1. Make sure you have the following files:")
    print("   - main.py (fixed version)")
    print("   - core/face_recognition.py (fixed version)")
    print("   - core/config.py")
    print("   - ui/main_window.py (fixed version)")
    print("\n2. Run the application:")
    print("   python main.py")
    print("\n3. If camera doesn't work:")
    print("   - Click 'Scan Cameras'")
    print("   - Try different camera indices (0, 1, 2)")
    print("   - Use 'Add Sample Faces' to test without camera")
    print("\n💡 TIPS:")
    print("• Register faces with good lighting")
    print("• Train model after registering faces")
    print("• Recognition works best with multiple samples per person")
    print("=" * 60)

if __name__ == "__main__":
    main()