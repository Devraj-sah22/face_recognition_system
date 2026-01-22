# test_face_module.py
import cv2
print(f"OpenCV version: {cv2.__version__}")

# Try different ways to access face module
try:
    print("1. Trying cv2.face directly...")
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    print("✓ Success: cv2.face.LBPHFaceRecognizer_create()")
except AttributeError as e:
    print(f"✗ Failed: {e}")
    
try:
    print("\n2. Trying import cv2.face...")
    import cv2.face
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    print("✓ Success: import cv2.face")
except Exception as e:
    print(f"✗ Failed: {e}")
    
try:
    print("\n3. Trying from cv2 import face...")
    from cv2 import face
    recognizer = face.LBPHFaceRecognizer_create()
    print("✓ Success: from cv2 import face")
except Exception as e:
    print(f"✗ Failed: {e}")

print("\n4. Checking available modules...")
print("Available modules with 'face':", [x for x in dir(cv2) if 'face' in x.lower()])