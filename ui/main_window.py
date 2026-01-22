from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QMessageBox, QInputDialog,
                             QFrame, QGridLayout, QGroupBox, QLineEdit, QTabWidget,
                             QComboBox, QProgressBar, QTextEdit)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QImage, QPixmap, QFont
import cv2
import numpy as np
from datetime import datetime
import time

class CameraThread(QThread):
    frame_ready = pyqtSignal(np.ndarray)
    camera_error = pyqtSignal(str)
    
    def __init__(self, camera_index=0):
        super().__init__()
        self.camera_index = camera_index
        self.running = False
        self.camera = None
    
    def run(self):
        try:
            print(f"Attempting to open camera {self.camera_index}")
            # Try different backends
            backends = [
                cv2.CAP_DSHOW,  # DirectShow (Windows)
                cv2.CAP_ANY,    # Auto-detect
                0               # Default
            ]
            
            for backend in backends:
                try:
                    self.camera = cv2.VideoCapture(self.camera_index + backend)
                    if self.camera.isOpened():
                        print(f"Camera {self.camera_index} opened with backend {backend}")
                        break
                except:
                    continue
            
            if not self.camera or not self.camera.isOpened():
                self.camera_error.emit(f"Failed to open camera {self.camera_index}")
                return
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            print(f"Camera {self.camera_index} initialized successfully")
            self.running = True
            
            while self.running:
                ret, frame = self.camera.read()
                if ret and frame is not None:
                    self.frame_ready.emit(frame)
                else:
                    # Brief pause if frame capture fails
                    time.sleep(0.01)
                
                self.msleep(33)  # ~30 FPS
                
        except Exception as e:
            self.camera_error.emit(f"Camera error: {str(e)}")
        finally:
            if self.camera:
                self.camera.release()
    
    def stop(self):
        self.running = False
        self.quit()
        self.wait()

class MainWindow(QMainWindow):
    def __init__(self, config):
        super().__init__()
        self.config = config
        
        # Import here to avoid circular imports
        from core.face_recognition import FaceRecognitionSystem
        self.face_system = FaceRecognitionSystem(config)
        
        self.camera_thread = None
        self.current_frame = None
        self.setup_ui()
        
        # Scan for available cameras
        self.scan_cameras()
    
    def setup_ui(self):
        self.setWindowTitle("Face Recognition System - Premium Dashboard")
        self.setGeometry(100, 100, 1200, 700)
        
        # Store original dark theme stylesheet
        self.dark_stylesheet = self.get_dark_stylesheet()
        
        # Apply premium dark theme with blue accents
        self.setStyleSheet(self.dark_stylesheet)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Left panel - Camera (60%)
        left_panel = QVBoxLayout()
        left_panel.setSpacing(15)
        
        # Camera header with icon
        camera_header = QLabel("🎥 LIVE CAMERA FEED")
        camera_header.setStyleSheet("""
            font-size: 20px; 
            font-weight: bold; 
            color: #58a6ff; 
            padding: 10px;
            border-bottom: 2px solid #30363d;
        """)
        camera_header.setAlignment(Qt.AlignCenter)
        left_panel.addWidget(camera_header)
        
        # Camera feed container
        camera_container = QFrame()
        camera_container.setStyleSheet("""
            QFrame {
                background-color: #161b22;
                border: 2px solid #30363d;
                border-radius: 12px;
                padding: 10px;
            }
        """)
        camera_layout = QVBoxLayout(camera_container)
        
        self.camera_label = QLabel("📡 Camera Initializing...")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #8b949e;
                background-color: #0d1117;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        camera_layout.addWidget(self.camera_label)
        
        left_panel.addWidget(camera_container)
        
        # Camera controls
        controls_group = QGroupBox("Camera Controls")
        controls_layout = QGridLayout()
        
        self.start_btn = QPushButton("▶ START CAMERA")
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.toggle_camera)
        self.start_btn.setToolTip("Start/Stop camera feed")
        controls_layout.addWidget(self.start_btn, 0, 0)
        
        self.register_btn = QPushButton("📷 REGISTER FACE")
        self.register_btn.clicked.connect(self.register_face)
        self.register_btn.setToolTip("Register a new face from current frame")
        controls_layout.addWidget(self.register_btn, 0, 1)
        
        self.train_btn = QPushButton("⚡ TRAIN MODEL")
        self.train_btn.setObjectName("warning")
        self.train_btn.clicked.connect(self.train_model)
        self.train_btn.setToolTip("Train recognition model with all registered faces")
        controls_layout.addWidget(self.train_btn, 1, 0)
        
        self.scan_btn = QPushButton("🔍 SCAN CAMERAS")
        self.scan_btn.clicked.connect(self.scan_cameras)
        self.scan_btn.setToolTip("Scan for available cameras")
        controls_layout.addWidget(self.scan_btn, 1, 1)
        
        # Camera selection
        controls_layout.addWidget(QLabel("Camera:"), 2, 0)
        self.camera_combo = QComboBox()
        self.camera_combo.setToolTip("Select camera device")
        controls_layout.addWidget(self.camera_combo, 2, 1)
        
        controls_group.setLayout(controls_layout)
        left_panel.addWidget(controls_group)
        
        # Status bar
        self.status_bar = QLabel("✅ System Ready")
        self.status_bar.setStyleSheet("""
            QLabel {
                background-color: #161b22;
                color: #8b949e;
                padding: 10px;
                border-radius: 6px;
                font-size: 13px;
                border-left: 4px solid #238636;
            }
        """)
        left_panel.addWidget(self.status_bar)
        
        # Right panel - Dashboard (40%)
        right_panel = QVBoxLayout()
        right_panel.setSpacing(15)
        
        # Dashboard header
        dashboard_header = QLabel("📊 DASHBOARD ANALYTICS")
        dashboard_header.setStyleSheet("""
            font-size: 20px; 
            font-weight: bold; 
            color: #58a6ff; 
            padding: 10px;
            border-bottom: 2px solid #30363d;
        """)
        dashboard_header.setAlignment(Qt.AlignCenter)
        right_panel.addWidget(dashboard_header)
        
        # Stats grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)
        
        self.total_card = self.create_stat_card("👥 REGISTERED FACES", "0", "#58a6ff")
        self.images_card = self.create_stat_card("🖼️ TRAINING IMAGES", "0", "#3fb950")
        self.model_card = self.create_stat_card("🤖 MODEL STATUS", "Not Trained", "#da9e3b")
        self.camera_card = self.create_stat_card("📹 CAMERA STATUS", "OFF", "#f85149")
        
        stats_grid.addWidget(self.total_card, 0, 0)
        stats_grid.addWidget(self.images_card, 0, 1)
        stats_grid.addWidget(self.model_card, 1, 0)
        stats_grid.addWidget(self.camera_card, 1, 1)
        
        right_panel.addLayout(stats_grid)
        
        # Progress bar for model training
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setTextVisible(True)
        right_panel.addWidget(self.progress_bar)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Recognition tab - FIXED: Initialize layout properly
        recog_tab = QWidget()
        recog_layout = QVBoxLayout(recog_tab)  # Pass the widget to layout
        
        # Quick actions
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QVBoxLayout()
        
        self.add_sample_btn = QPushButton("➕ ADD SAMPLE FACES")
        self.add_sample_btn.clicked.connect(self.add_sample_faces)
        self.add_sample_btn.setToolTip("Add sample face data for testing")
        
        self.clear_data_btn = QPushButton("🗑️ CLEAR ALL DATA")
        self.clear_data_btn.setObjectName("danger")
        self.clear_data_btn.clicked.connect(self.clear_all_data)
        self.clear_data_btn.setToolTip("Clear all registered faces and models")
        
        actions_layout.addWidget(self.add_sample_btn)
        actions_layout.addWidget(self.clear_data_btn)
        actions_group.setLayout(actions_layout)
        recog_layout.addWidget(actions_group)
        
        # Log output
        log_group = QGroupBox("System Log")
        log_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        recog_layout.addWidget(log_group)
        
        recog_layout.addStretch()
        
        # Settings tab
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)
        
        # Theme settings
        theme_group = QGroupBox("🎨 Theme Settings")
        theme_layout = QGridLayout()
        
        dark_theme_btn = QPushButton("🌙 Dark Theme")
        dark_theme_btn.clicked.connect(lambda: self.set_theme("dark"))
        
        light_theme_btn = QPushButton("☀️ Light Theme")
        light_theme_btn.clicked.connect(lambda: self.set_theme("light"))
        
        blue_theme_btn = QPushButton("🔵 Blue Theme")
        blue_theme_btn.clicked.connect(lambda: self.set_theme("blue"))
        
        theme_layout.addWidget(dark_theme_btn, 0, 0)
        theme_layout.addWidget(light_theme_btn, 0, 1)
        theme_layout.addWidget(blue_theme_btn, 1, 0, 1, 2)
        theme_group.setLayout(theme_layout)
        settings_layout.addWidget(theme_group)
        
        # Recognition settings
        recog_settings = QGroupBox("⚙️ Recognition Settings")
        recog_layout_settings = QGridLayout()
        
        recog_layout_settings.addWidget(QLabel("Confidence Threshold:"), 0, 0)
        self.confidence_input = QLineEdit("50")
        recog_layout_settings.addWidget(self.confidence_input, 0, 1)
        
        recog_layout_settings.addWidget(QLabel("Face Size:"), 1, 0)
        self.face_size_input = QLineEdit("200")
        recog_layout_settings.addWidget(self.face_size_input, 1, 1)
        
        recog_settings.setLayout(recog_layout_settings)
        settings_layout.addWidget(recog_settings)
        
        # System info
        sys_group = QGroupBox("💻 System Information")
        sys_layout = QVBoxLayout()
        self.sys_info = QLabel("Loading system information...")
        self.sys_info.setWordWrap(True)
        sys_layout.addWidget(self.sys_info)
        sys_group.setLayout(sys_layout)
        settings_layout.addWidget(sys_group)
        
        settings_layout.addStretch()
        
        # About tab
        about_tab = QWidget()
        about_layout = QVBoxLayout(about_tab)
        
        about_text = QLabel("""
        <div style='color: #c9d1d9; line-height: 1.6;'>
        <h2 style='color: #58a6ff;'>Face Recognition System v1.0</h2>
        <p><b>Premium Desktop Application</b></p>
        <hr style='border-color: #30363d;'>
        <p>📍 <b>Features:</b></p>
        <ul>
        <li>Real-time face detection and recognition</li>
        <li>Face registration and management</li>
        <li>Model training with LBPH algorithm</li>
        <li>Premium dark theme with blue accents</li>
        <li>Dashboard analytics and statistics</li>
        <li>Multi-camera support</li>
        <li>Export/Import functionality</li>
        </ul>
        <p>📍 <b>Technology:</b></p>
        <ul>
        <li>Python 3.10+</li>
        <li>OpenCV 4.8+ for computer vision</li>
        <li>PyQt5 for premium GUI</li>
        <li>Haar Cascade + LBPH Face Recognizer</li>
        </ul>
        <p>📍 <b>Usage Instructions:</b></p>
        <ol>
        <li>Start camera from Camera Controls</li>
        <li>Register faces using 'Register Face'</li>
        <li>Train model with 'Train Model'</li>
        <li>System will automatically recognize faces</li>
        <li>View analytics in Dashboard</li>
        </ol>
        </div>
        """)
        about_text.setWordWrap(True)
        about_layout.addWidget(about_text)
        about_layout.addStretch()
        
        self.tabs.addTab(recog_tab, "Recognition")
        self.tabs.addTab(settings_tab, "Settings")
        self.tabs.addTab(about_tab, "About")
        right_panel.addWidget(self.tabs)
        
        # Add panels to main layout
        main_layout.addLayout(left_panel, 60)
        main_layout.addLayout(right_panel, 40)
        
        # Update timer for stats
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_stats)
        self.update_timer.start(2000)  # Update every 2 seconds
        
        # Initial stats update
        self.update_stats()
        self.log("System initialized successfully")
    
    def create_stat_card(self, title, value, color="#58a6ff"):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #161b22;
                border-radius: 12px;
                border: 1px solid #30363d;
                padding: 20px;
            }}
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {color}; 
            font-size: 14px; 
            font-weight: bold; 
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        title_label.setAlignment(Qt.AlignCenter)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("""
            color: white; 
            font-size: 28px; 
            font-weight: bold;
            font-family: 'Consolas', 'Monaco', monospace;
        """)
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setObjectName(f"value_{title.replace(' ', '_').replace('🎥', '')}")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
    
    def scan_cameras(self):
        """Scan for available cameras"""
        self.log("Scanning for available cameras...")
        self.camera_combo.clear()
        
        available_cams = []
        for i in range(5):  # Check first 5 indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cams.append(f"Camera {i}")
                cap.release()
        
        if available_cams:
            self.camera_combo.addItems(available_cams)
            self.log(f"Found {len(available_cams)} camera(s)")
            self.status_bar.setText(f"✅ Found {len(available_cams)} camera(s)")
        else:
            self.camera_combo.addItem("No cameras found")
            self.log("⚠️ No cameras detected")
            self.status_bar.setText("⚠️ No cameras detected - Connect a camera")
    
    def toggle_camera(self):
        if self.camera_thread and self.camera_thread.isRunning():
            # Stop camera
            self.camera_thread.stop()
            self.camera_thread = None
            self.start_btn.setText("▶ START CAMERA")
            self.start_btn.setObjectName("primary")
            self.camera_label.setText("📡 Camera Feed Stopped")
            self.camera_label.setPixmap(QPixmap())
            
            # SAFELY update camera card with error handling
            try:
                value_label = self.findChild(QLabel, "value_CAMERA_STATUS")
                if value_label:
                    value_label.setText("OFF")
                    value_label.setStyleSheet("color: #f85149; font-size: 28px; font-weight: bold;")
            except:
                pass  # Ignore if widget not found
            
            self.log("Camera stopped")
            self.status_bar.setText("⏹ Camera stopped")
        else:
            # Start camera
            try:
                # Get selected camera index
                selected_text = self.camera_combo.currentText()
                if selected_text == "No cameras found":
                    QMessageBox.warning(self, "No Camera", "No cameras detected. Please connect a camera.")
                    return
                
                camera_index = int(selected_text.split()[-1])
                self.camera_thread = CameraThread(camera_index)
                self.camera_thread.frame_ready.connect(self.process_frame)
                self.camera_thread.camera_error.connect(self.camera_error_handler)
                self.camera_thread.start()
                
                self.start_btn.setText("⏹ STOP CAMERA")
                self.start_btn.setObjectName("danger")
                
                # SAFELY update camera card with error handling
                try:
                    value_label = self.findChild(QLabel, "value_CAMERA_STATUS")
                    if value_label:
                        value_label.setText("ON")
                        value_label.setStyleSheet("color: #3fb950; font-size: 28px; font-weight: bold;")
                except:
                    pass  # Ignore if widget not found
                
                self.log(f"Camera {camera_index} starting...")
                self.status_bar.setText("🎥 Starting camera...")
                
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to start camera:\n{str(e)}")
                self.log(f"Camera error: {str(e)}")
    
    def camera_error_handler(self, error_msg):
        self.log(f"Camera error: {error_msg}")
        self.status_bar.setText(f"❌ {error_msg}")
        if self.camera_thread:
            self.camera_thread.stop()
            self.camera_thread = None
        self.start_btn.setText("▶ START CAMERA")
        self.start_btn.setObjectName("primary")
    
    def process_frame(self, frame):
        """Process camera frame for face recognition"""
        try:
            # Store current frame for registration
            self.current_frame = frame.copy()
            
            # Recognize faces
            processed_frame, names = self.face_system.recognize_faces(frame)
            
            # Convert to QImage
            rgb_image = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            
            # Display image
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.camera_label.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.camera_label.setPixmap(scaled_pixmap)
            
            # Update status if faces detected
            if names:
                recognized = [n for n in names if n != "Unknown"]
                if recognized:
                    self.status_bar.setText(f"✅ Recognized: {', '.join(recognized)}")
                else:
                    self.status_bar.setText("👤 Face detected (Unknown)")
        
        except Exception as e:
            self.log(f"Frame processing error: {str(e)}")
    
    def register_face(self):
        """Register a new face"""
        if self.current_frame is None:
            QMessageBox.warning(self, "Warning", "No camera frame available. Please start the camera first!")
            return
        
        # Get name from user
        name, ok = QInputDialog.getText(self, "Register Face", 
                                       "Enter person's name:", 
                                       QLineEdit.Normal, "")
        if ok and name.strip():
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(30)
            
            if self.face_system.register_face(self.current_frame, name.strip()):
                self.progress_bar.setValue(100)
                QMessageBox.information(self, "Success", 
                                      f"✅ Face registered for {name}!\n\nDon't forget to train the model for recognition.")
                self.log(f"Registered face: {name}")
                self.status_bar.setText(f"✅ Registered: {name}")
                self.update_stats()
            else:
                self.progress_bar.setValue(0)
                QMessageBox.warning(self, "Error", 
                                  "❌ Failed to register face.\n\nMake sure:\n• Face is clearly visible\n• Good lighting\n• Face fills most of the frame")
                self.log(f"Failed to register face: {name}")
            
            self.progress_bar.setVisible(False)
    
    def train_model(self):
        """Train the face recognition model"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(10)
        
        if self.face_system.train_model():
            self.progress_bar.setValue(100)
            QMessageBox.information(self, "Success", 
                                  "✅ Model trained successfully!\n\nThe system can now recognize registered faces.")
            self.log("Model trained successfully")
            self.status_bar.setText("✅ Model trained successfully")
            self.update_stats()
        else:
            self.progress_bar.setValue(0)
            QMessageBox.warning(self, "Warning", 
                              "⚠️ No faces to train on!\n\nPlease register some faces first.")
            self.log("Training failed: No faces registered")
        
        self.progress_bar.setVisible(False)
    
    def add_sample_faces(self):
        """Add sample faces for testing"""
        reply = QMessageBox.question(self, "Add Sample Faces",
                                   "This will add sample face data for testing.\nContinue?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(25)
            
            # Create sample faces
            try:
                import os
                import numpy as np
                
                sample_names = ["John Doe", "Jane Smith", "Admin User"]
                for name in sample_names:
                    person_dir = os.path.join("data/faces", name)
                    os.makedirs(person_dir, exist_ok=True)
                    
                    for i in range(3):
                        # Create simple placeholder image
                        img = np.zeros((200, 200, 3), dtype=np.uint8)
                        color = [(70, 130, 180), (60, 179, 113), (255, 165, 0)][sample_names.index(name) % 3]
                        img[:] = color
                        
                        # Add text
                        cv2.putText(img, name, (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 
                                  0.7, (255, 255, 255), 2)
                        cv2.putText(img, f"Sample {i+1}", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 
                                  0.5, (255, 255, 255), 1)
                        
                        # Save
                        filename = f"{name.replace(' ', '_')}_sample_{i+1}.jpg"
                        cv2.imwrite(os.path.join(person_dir, filename), img)
                
                self.progress_bar.setValue(75)
                
                # Train model with sample data
                if self.face_system.train_model():
                    self.progress_bar.setValue(100)
                    QMessageBox.information(self, "Success", 
                                          "✅ Sample faces added and model trained!")
                    self.log("Sample faces added and trained")
                    self.update_stats()
                else:
                    self.progress_bar.setValue(0)
                    QMessageBox.warning(self, "Warning", "Added samples but training failed")
            
            except Exception as e:
                self.progress_bar.setValue(0)
                QMessageBox.critical(self, "Error", f"Failed to add samples: {str(e)}")
                self.log(f"Error adding samples: {str(e)}")
            
            self.progress_bar.setVisible(False)
    
    def clear_all_data(self):
        """Clear all registered faces and models"""
        reply = QMessageBox.question(self, "Clear All Data",
                                   "⚠️ WARNING: This will delete ALL registered faces and models!\nThis action cannot be undone.\n\nContinue?",
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                import shutil
                import os
                
                # Remove data directories
                if os.path.exists("data/faces"):
                    shutil.rmtree("data/faces")
                    os.makedirs("data/faces", exist_ok=True)
                
                if os.path.exists("data/models"):
                    shutil.rmtree("data/models")
                    os.makedirs("data/models", exist_ok=True)
                
                # Reset face recognition system
                from core.face_recognition import FaceRecognitionSystem
                self.face_system = FaceRecognitionSystem(self.config)
                
                QMessageBox.information(self, "Success", "✅ All data cleared successfully!")
                self.log("All data cleared")
                self.update_stats()
                self.status_bar.setText("✅ All data cleared")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to clear data: {str(e)}")
                self.log(f"Error clearing data: {str(e)}")
    
    def update_stats(self):
        """Update dashboard statistics"""
        try:
            stats = self.face_system.get_stats()
            
            # Update stat cards - with error handling
            try:
                total_label = self.findChild(QLabel, "value_REGISTERED_FACES")
                if total_label:
                    total_label.setText(str(stats["total_registered"]))
            except:
                pass
            
            try:
                images_label = self.findChild(QLabel, "value_TRAINING_IMAGES")
                if images_label:
                    images_label.setText(str(stats["total_images"]))
            except:
                pass
            
            try:
                model_status = "TRAINED" if stats["model_trained"] else "NOT TRAINED"
                model_color = "#3fb950" if stats["model_trained"] else "#da9e3b"
                model_label = self.findChild(QLabel, "value_MODEL_STATUS")
                if model_label:
                    model_label.setText(model_status)
                    model_label.setStyleSheet(f"color: {model_color}; font-size: 28px; font-weight: bold;")
            except:
                pass
            
            # Update system info
            try:
                model_status = "TRAINED" if stats["model_trained"] else "NOT TRAINED"
                model_color = "#3fb950" if stats["model_trained"] else "#da9e3b"
                self.sys_info.setText(f"""
                <div style='color: #8b949e; line-height: 1.6;'>
                <p><b>🕐 Last Update:</b> {stats['today']}</p>
                <p><b>👥 Registered Persons:</b> {stats['total_registered']}</p>
                <p><b>🖼️ Training Images:</b> {stats['total_images']}</p>
                <p><b>🤖 Model Status:</b> <span style='color: {model_color};'>{model_status}</span></p>
                <p><b>📂 Data Directory:</b> data/faces/</p>
                <p><b>🎯 Confidence Threshold:</b> 50%</p>
                </div>
                """)
            except:
                pass
            
        except Exception as e:
            self.log(f"Error updating stats: {str(e)}")
    
    def get_dark_stylesheet(self):
        """Return complete dark theme stylesheet"""
        return """
            QMainWindow {
                background-color: #0d1117;
            }
            QLabel {
                color: #c9d1d9;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            QPushButton {
                background-color: #21262d;
                color: #c9d1d9;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 10px 15px;
                font-weight: bold;
                font-size: 12px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #30363d;
                border-color: #58a6ff;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #0d1117;
                border-color: #1f6feb;
            }
            QPushButton:disabled {
                background-color: #161b22;
                color: #8b949e;
                border-color: #30363d;
            }
            QPushButton#primary {
                background-color: #238636;
                color: white;
                border-color: #2ea043;
                font-weight: bold;
            }
            QPushButton#primary:hover {
                background-color: #2ea043;
                border-color: #3fb950;
            }
            QPushButton#danger {
                background-color: #da3633;
                color: white;
                border-color: #f85149;
            }
            QPushButton#danger:hover {
                background-color: #f85149;
                border-color: #ff6d6a;
            }
            QPushButton#warning {
                background-color: #da9e3b;
                color: white;
                border-color: #e3b341;
            }
            QPushButton#warning:hover {
                background-color: #e3b341;
                border-color: #ecbd48;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #0d1117;
                color: #c9d1d9;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #1f6feb;
                background-color: #161b22;
            }
            QGroupBox {
                color: #58a6ff;
                border: 1px solid #30363d;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 14px;
                background-color: #161b22;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
            }
            QTabWidget::pane {
                border: 1px solid #30363d;
                background-color: #0d1117;
                border-radius: 8px;
                padding: 5px;
            }
            QTabBar::tab {
                background-color: #161b22;
                color: #8b949e;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #0d1117;
                color: #58a6ff;
                border-bottom: 3px solid #1f6feb;
            }
            QTabBar::tab:hover {
                background-color: #21262d;
                color: #c9d1d9;
            }
            QProgressBar {
                border: 1px solid #30363d;
                border-radius: 4px;
                text-align: center;
                background-color: #0d1117;
                color: #c9d1d9;
            }
            QProgressBar::chunk {
                background-color: #238636;
                border-radius: 4px;
            }
        """
    
    def get_light_stylesheet(self):
        """Return complete light theme stylesheet"""
        return """
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333333;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            QPushButton {
                background-color: #e9ecef;
                color: #333333;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 10px 15px;
                font-weight: bold;
                font-size: 12px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #dee2e6;
                border-color: #007acc;
            }
            QPushButton:pressed {
                background-color: #ced4da;
                border-color: #005a9e;
            }
            QPushButton:disabled {
                background-color: #f8f9fa;
                color: #6c757d;
                border-color: #dee2e6;
            }
            QPushButton#primary {
                background-color: #007acc;
                color: white;
                border-color: #0066b3;
                font-weight: bold;
            }
            QPushButton#primary:hover {
                background-color: #0066b3;
                border-color: #005a9e;
            }
            QPushButton#danger {
                background-color: #dc3545;
                color: white;
                border-color: #c82333;
            }
            QPushButton#danger:hover {
                background-color: #c82333;
                border-color: #bd2130;
            }
            QPushButton#warning {
                background-color: #ffc107;
                color: #212529;
                border-color: #ffb507;
            }
            QPushButton#warning:hover {
                background-color: #e0a800;
                border-color: #d39e00;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #ffffff;
                color: #333333;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #007acc;
                background-color: #ffffff;
            }
            QGroupBox {
                color: #007acc;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 14px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background-color: #f5f5f5;
                border-radius: 8px;
                padding: 5px;
            }
            QTabBar::tab {
                background-color: #ffffff;
                color: #6c757d;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #f5f5f5;
                color: #007acc;
                border-bottom: 3px solid #007acc;
            }
            QTabBar::tab:hover {
                background-color: #e9ecef;
                color: #333333;
            }
            QProgressBar {
                border: 1px solid #dee2e6;
                border-radius: 4px;
                text-align: center;
                background-color: #ffffff;
                color: #333333;
            }
            QProgressBar::chunk {
                background-color: #007acc;
                border-radius: 4px;
            }
        """
    
    def get_blue_stylesheet(self):
        """Return complete blue theme stylesheet"""
        return """
            QMainWindow {
                background-color: #001f3f;
            }
            QLabel {
                color: #ffffff;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            QPushButton {
                background-color: #003366;
                color: #ffffff;
                border: 1px solid #004080;
                border-radius: 6px;
                padding: 10px 15px;
                font-weight: bold;
                font-size: 12px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #004080;
                border-color: #39cccc;
            }
            QPushButton:pressed {
                background-color: #00264d;
                border-color: #00a8a8;
            }
            QPushButton:disabled {
                background-color: #00264d;
                color: #6699cc;
                border-color: #004080;
            }
            QPushButton#primary {
                background-color: #0074d9;
                color: white;
                border-color: #0066b3;
                font-weight: bold;
            }
            QPushButton#primary:hover {
                background-color: #0066b3;
                border-color: #005a9e;
            }
            QPushButton#danger {
                background-color: #ff4136;
                color: white;
                border-color: #e6392e;
            }
            QPushButton#danger:hover {
                background-color: #e6392e;
                border-color: #cc2e24;
            }
            QPushButton#warning {
                background-color: #ff851b;
                color: white;
                border-color: #e67619;
            }
            QPushButton#warning:hover {
                background-color: #e67619;
                border-color: #cc6616;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #00264d;
                color: #ffffff;
                border: 1px solid #004080;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #39cccc;
                background-color: #003366;
            }
            QGroupBox {
                color: #39cccc;
                border: 1px solid #004080;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 14px;
                background-color: #00264d;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
            }
            QTabWidget::pane {
                border: 1px solid #004080;
                background-color: #001f3f;
                border-radius: 8px;
                padding: 5px;
            }
            QTabBar::tab {
                background-color: #00264d;
                color: #6699cc;
                padding: 12px 24px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #001f3f;
                color: #39cccc;
                border-bottom: 3px solid #39cccc;
            }
            QTabBar::tab:hover {
                background-color: #003366;
                color: #ffffff;
            }
            QProgressBar {
                border: 1px solid #004080;
                border-radius: 4px;
                text-align: center;
                background-color: #00264d;
                color: #ffffff;
            }
            QProgressBar::chunk {
                background-color: #39cccc;
                border-radius: 4px;
            }
        """
    
    def set_theme(self, theme):
        """Set application theme - FIXED VERSION"""
        try:
            if theme == "dark":
                self.setStyleSheet(self.get_dark_stylesheet())
                self.log("Theme changed to Dark")
            elif theme == "light":
                self.setStyleSheet(self.get_light_stylesheet())
                self.log("Theme changed to Light")
            elif theme == "blue":
                self.setStyleSheet(self.get_blue_stylesheet())
                self.log("Theme changed to Blue")
            
            # Update status bar
            self.status_bar.setText(f"✅ {theme.capitalize()} theme applied")
            
        except Exception as e:
            self.log(f"Theme error: {str(e)}")
            self.status_bar.setText("❌ Theme change failed")
    
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        # Keep log manageable
        if self.log_text.toPlainText().count('\n') > 50:
            lines = self.log_text.toPlainText().split('\n')
            self.log_text.setPlainText('\n'.join(lines[-40:]))
    
    def closeEvent(self, event):
        """Handle window close event"""
        if self.camera_thread and self.camera_thread.isRunning():
            self.camera_thread.stop()
        self.log("Application closing...")
        event.accept()