import cv2
import numpy as np
import os
import pickle
from datetime import datetime, timedelta
import sys

class FaceRecognitionSystem:
    def __init__(self, config):
        self.config = config
        print(f"Initializing Face Recognition System...")
        print(f"OpenCV version: {cv2.__version__}")
        
        # Initialize face detector
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        print(f"Loading cascade from: {cascade_path}")
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            print("ERROR: Failed to load face cascade!")
        else:
            print("Face cascade loaded successfully")
        
        # Initialize LBPH face recognizer - NOW AVAILABLE!
        try:
            print("Creating LBPH Face Recognizer...")
            self.face_recognizer = cv2.face.LBPHFaceRecognizer_create()
            print("✓ LBPH Face Recognizer created successfully!")
        except Exception as e:
            print(f"✗ LBPH Face Recognizer error: {e}")
            self.face_recognizer = None
        
        # Data storage for LBPH
        self.labels = []  # List of label IDs
        self.label_names = {}  # label_id -> name mapping
        self.label_counter = 0  # Counter for new labels
        self.attendance_data = {}
        
        # Load existing data
        self.load_known_faces()
    
    def load_known_faces(self, faces_dir="data/faces"):
        """Load known faces from directory and train LBPH"""
        print(f"Loading known faces from {faces_dir}...")
        
        faces = []
        self.labels = []
        self.label_names = {}
        self.label_counter = 0
        
        try:
            if os.path.exists(faces_dir):
                # Get sorted list of persons for consistent labeling
                persons = sorted(os.listdir(faces_dir))
                
                for person_name in persons:
                    person_path = os.path.join(faces_dir, person_name)
                    
                    if os.path.isdir(person_path):
                        # Assign label ID to this person
                        self.label_names[self.label_counter] = person_name
                        
                        # Load all images for this person
                        image_files = sorted([f for f in os.listdir(person_path) 
                                            if f.lower().endswith(('.jpg', '.png', '.jpeg'))])
                        
                        for image_name in image_files:
                            image_path = os.path.join(person_path, image_name)
                            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                            
                            if image is not None:
                                # Resize to standard size for LBPH
                                image = cv2.resize(image, (200, 200))
                                faces.append(image)
                                self.labels.append(self.label_counter)
                        
                        if image_files:
                            print(f"  Loaded {len(image_files)} images for {person_name}")
                            self.label_counter += 1
            
            # Train LBPH recognizer if we have faces
            if len(faces) > 0 and self.face_recognizer is not None:
                print(f"Training LBPH with {len(faces)} images of {len(self.label_names)} persons...")
                self.face_recognizer.train(faces, np.array(self.labels))
                print(f"✓ LBPH model trained successfully!")
            elif len(faces) > 0:
                print(f"Found {len(faces)} images (LBPH not available)")
            else:
                print("No face images found in database")
                
        except Exception as e:
            print(f"Error loading faces: {e}")
            import traceback
            traceback.print_exc()
    
    def save_known_faces(self):
        """Save LBPH model and label data"""
        try:
            os.makedirs("data/models", exist_ok=True)
            
            # Save LBPH model if trained
            if self.face_recognizer is not None and len(self.labels) > 0:
                self.face_recognizer.save("data/models/lbph_model.yml")
                print("✓ LBPH model saved")
            
            # Save label names
            with open("data/models/labels.pkl", "wb") as f:
                pickle.dump(self.label_names, f)
            
            print("✓ Face data saved successfully")
                
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def load_model_from_file(self):
        """Load trained LBPH model from file"""
        try:
            if os.path.exists("data/models/lbph_model.yml") and self.face_recognizer is not None:
                self.face_recognizer.read("data/models/lbph_model.yml")
                print("✓ LBPH model loaded from file")
            
            if os.path.exists("data/models/labels.pkl"):
                with open("data/models/labels.pkl", "rb") as f:
                    self.label_names = pickle.load(f)
                    self.label_counter = max(self.label_names.keys()) + 1 if self.label_names else 0
                print(f"✓ Loaded {len(self.label_names)} label mappings")
                
        except Exception as e:
            print(f"Error loading model: {e}")
    
    def register_face(self, image: np.ndarray, name: str) -> bool:
        """Register a new face"""
        print(f"Attempting to register face for: {name}")
        
        try:
            # Convert to grayscale for detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces using Haar Cascade
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            print(f"Detected {len(faces)} face(s) in image")
            
            if len(faces) > 0:
                # Create directory for the person
                person_dir = os.path.join("data/faces", name)
                os.makedirs(person_dir, exist_ok=True)
                
                # Save the best face (largest)
                largest_face = None
                largest_area = 0
                
                for (x, y, w, h) in faces:
                    area = w * h
                    if area > largest_area:
                        largest_area = area
                        largest_face = (x, y, w, h)
                
                if largest_face:
                    x, y, w, h = largest_face
                    face_roi = gray[y:y+h, x:x+w]
                    
                    # Save face image
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"face_{timestamp}.jpg"
                    filepath = os.path.join(person_dir, filename)
                    
                    # Resize before saving
                    face_roi_resized = cv2.resize(face_roi, (200, 200))
                    cv2.imwrite(filepath, face_roi_resized)
                    print(f"✓ Face saved to: {filepath}")
                    
                    # Check if person already has a label
                    label_id = None
                    for lid, pname in self.label_names.items():
                        if pname == name:
                            label_id = lid
                            break
                    
                    # If new person, assign new label
                    if label_id is None:
                        label_id = self.label_counter
                        self.label_names[label_id] = name
                        self.label_counter += 1
                    
                    # Retrain LBPH model with new data
                    self.load_known_faces()
                    self.save_known_faces()
                    
                    print(f"✓ Face registered for {name} (Label ID: {label_id})")
                    return True
                else:
                    print("No valid face found to save")
                    return False
            else:
                print("No faces detected in the image")
                return False
                
        except Exception as e:
            print(f"Error registering face: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def recognize_faces(self, frame: np.ndarray):
        """Recognize faces in frame using LBPH"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            face_names = []
            
            for (x, y, w, h) in faces:
                # Extract face region
                face_roi = gray[y:y+h, x:x+w]
                
                # Resize for LBPH recognition
                face_roi = cv2.resize(face_roi, (200, 200))
                
                # Default values
                name = "Unknown"
                confidence = 0
                
                # Recognize using LBPH if available and trained
                if self.face_recognizer is not None and len(self.labels) > 0:
                    try:
                        label_id, conf = self.face_recognizer.predict(face_roi)
                        
                        # In LBPH, lower confidence is better (distance)
                        # Convert to similarity percentage (0-100)
                        if conf < 100:  # Reasonable threshold
                            name = self.label_names.get(label_id, "Unknown")
                            confidence = max(0, 100 - conf)
                        else:
                            name = "Unknown"
                            confidence = 0
                    except Exception as e:
                        print(f"LBPH recognition error: {e}")
                        name = "Unknown"
                        confidence = 0
                
                # Draw rectangle
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                
                # Draw label with confidence
                if name != "Unknown" and confidence > 50:  # 50% confidence threshold
                    label_text = f"{name} ({confidence:.0f}%)"
                else:
                    name = "Unknown"  # Force unknown if confidence too low
                    color = (0, 0, 255)
                    label_text = "Unknown"
                
                cv2.putText(frame, label_text, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                face_names.append(name)
                
                # Record attendance
                if name != "Unknown":
                    self.record_attendance(name)
            
            return frame, face_names
            
        except Exception as e:
            print(f"Error in recognize_faces: {e}")
            import traceback
            traceback.print_exc()
            return frame, []
    
    def record_attendance(self, name: str):
        """Record attendance with timestamp"""
        try:
            now = datetime.now()
            today = now.date()
            
            if name not in self.attendance_data:
                self.attendance_data[name] = {}
            
            if today not in self.attendance_data[name]:
                self.attendance_data[name][today] = {
                    "first_seen": now,
                    "last_seen": now,
                    "duration": timedelta(0)
                }
            else:
                last_seen = self.attendance_data[name][today]["last_seen"]
                if (now - last_seen).seconds > 300:  # 5 minutes gap
                    self.attendance_data[name][today]["duration"] += timedelta(minutes=5)
                self.attendance_data[name][today]["last_seen"] = now
                
        except Exception as e:
            print(f"Error recording attendance: {e}")
    
    def get_stats(self):
        """Get system statistics"""
        try:
            # Count total images
            total_images = 0
            if os.path.exists("data/faces"):
                for person_name in os.listdir("data/faces"):
                    person_path = os.path.join("data/faces", person_name)
                    if os.path.isdir(person_path):
                        images = [f for f in os.listdir(person_path) 
                                 if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
                        total_images += len(images)
            
            model_trained = self.face_recognizer is not None and len(self.labels) > 0
            
            return {
                "total_registered": len(self.label_names),
                "total_images": total_images,
                "model_trained": model_trained,
                "today": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            print(f"Error in get_stats: {e}")
            return {
                "total_registered": 0,
                "total_images": 0,
                "model_trained": False,
                "today": "Error"
            }
    
    def train_model(self):
        """Train/retrain the LBPH face recognition model"""
        try:
            print("Training LBPH model...")
            
            # Reload all faces from disk
            self.load_known_faces()
            
            if self.face_recognizer is not None and len(self.labels) > 0:
                self.save_known_faces()
                print("✓ LBPH model training completed")
                return True
            else:
                print("No face data available for training")
                return False
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def get_attendance_stats(self):
        """Get attendance statistics (compatibility method)"""
        try:
            total_registered = len(self.label_names)
            today = datetime.now().date()
            today_attendance = 0
            
            for name in self.attendance_data:
                if today in self.attendance_data[name]:
                    today_attendance += 1
            
            return {
                "total_recognized": total_registered,
                "today_attendance": today_attendance,
                "current_active": 0,  # Will be updated by UI
                "recognition_accuracy": 85  # Placeholder
            }
        except Exception as e:
            print(f"Error getting attendance stats: {e}")
            return {
                "total_recognized": 0,
                "today_attendance": 0,
                "current_active": 0,
                "recognition_accuracy": 0
            }