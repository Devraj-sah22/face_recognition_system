from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QFrame, QGridLayout, QTabWidget, QTableWidget,
                             QTableWidgetItem, QComboBox, QLineEdit, QMessageBox,
                             QSpinBox, QDoubleSpinBox, QGroupBox, QCheckBox)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QImage
import cv2
import numpy as np
from datetime import datetime
import pyqtgraph as pg

class Dashboard(QWidget):
    update_stats_signal = pyqtSignal(dict)
    
    def __init__(self, face_system, config):
        super().__init__()
        self.face_system = face_system
        self.config = config
        self.camera = None
        self.is_camera_active = False
        self.setup_ui()
        self.setup_camera()
        self.update_stats_signal.connect(self.update_stats_display)
    
    def setup_ui(self):
        main_layout = QHBoxLayout()
        
        # Left panel - Camera feed and controls
        left_panel = QVBoxLayout()
        
        # Camera feed
        self.camera_label = QLabel()
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setStyleSheet("border: 2px solid #007acc; border-radius: 8px;")
        left_panel.addWidget(self.camera_label)
        
        # Camera controls
        controls_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("Start Camera")
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.toggle_camera)
        controls_layout.addWidget(self.start_btn)
        
        self.register_btn = QPushButton("Register Face")
        self.register_btn.clicked.connect(self.register_face)
        controls_layout.addWidget(self.register_btn)
        
        left_panel.addLayout(controls_layout)
        
        # Right panel - Stats and analytics
        right_panel = QVBoxLayout()
        
        # Stats cards
        stats_grid = QGridLayout()
        
        self.total_card = self.create_stat_card("Total Recognized", "0")
        self.today_card = self.create_stat_card("Today's Attendance", "0")
        self.active_card = self.create_stat_card("Currently Active", "0")
        self.accuracy_card = self.create_stat_card("Accuracy", "0%")
        
        stats_grid.addWidget(self.total_card, 0, 0)
        stats_grid.addWidget(self.today_card, 0, 1)
        stats_grid.addWidget(self.active_card, 1, 0)
        stats_grid.addWidget(self.accuracy_card, 1, 1)
        
        right_panel.addLayout(stats_grid)
        
        # Analytics tabs
        self.tabs = QTabWidget()
        
        # Attendance tab
        attendance_tab = QWidget()
        attendance_layout = QVBoxLayout()
        
        # Chart
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#2a2d3a')
        self.plot_widget.setTitle("Attendance Trend", color='white', size='12pt')
        self.plot_widget.setLabel('left', 'Number of People', color='white')
        self.plot_widget.setLabel('bottom', 'Time', color='white')
        attendance_layout.addWidget(self.plot_widget)
        
        attendance_tab.setLayout(attendance_layout)
        
        # Logs tab
        logs_tab = QWidget()
        logs_layout = QVBoxLayout()
        
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(3)
        self.logs_table.setHorizontalHeaderLabels(["Time", "Name", "Status"])
        self.logs_table.setStyleSheet("""
            QTableWidget {
                background-color: #2a2d3a;
                color: white;
                gridline-color: #3a3d4a;
            }
            QHeaderView::section {
                background-color: #1a1d2a;
                color: white;
                padding: 5px;
            }
        """)
        logs_layout.addWidget(self.logs_table)
        
        logs_tab.setLayout(logs_layout)
        
        # Settings tab
        settings_tab = self.create_settings_tab()
        
        self.tabs.addTab(attendance_tab, "Analytics")
        self.tabs.addTab(logs_tab, "Logs")
        self.tabs.addTab(settings_tab, "Settings")
        
        right_panel.addWidget(self.tabs)
        
        # Add panels to main layout
        main_layout.addLayout(left_panel, 60)
        main_layout.addLayout(right_panel, 40)
        
        self.setLayout(main_layout)
        
        # Setup update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_dashboard)
        self.update_timer.start(1000)  # Update every second
    
    def create_stat_card(self, title: str, value: str) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        card.setFixedHeight(100)
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #888; font-size: 12px;")
        title_label.setAlignment(Qt.AlignCenter)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("color: #007acc; font-size: 24px; font-weight: bold;")
        value_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
    
    def create_settings_tab(self) -> QWidget:
        settings_tab = QWidget()
        layout = QVBoxLayout()
        
        # Theme settings
        theme_group = QGroupBox("Theme Settings")
        theme_layout = QVBoxLayout()
        
        theme_label = QLabel("Select Theme:")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark Blue", "Light Blue", "Dark", "Light"])
        self.theme_combo.setCurrentText(self.config.get_theme().replace('_', ' ').title())
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        
        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_combo)
        theme_group.setLayout(theme_layout)
        
        # Recognition settings
        recog_group = QGroupBox("Recognition Settings")
        recog_layout = QGridLayout()
        
        recog_layout.addWidget(QLabel("Threshold:"), 0, 0)
        self.threshold_spin = QDoubleSpinBox()
        self.threshold_spin.setRange(0.1, 1.0)
        self.threshold_spin.setSingleStep(0.05)
        self.threshold_spin.setValue(self.config.get("recognition_threshold", 0.6))
        self.threshold_spin.valueChanged.connect(
            lambda v: self.config.set("recognition_threshold", v)
        )
        recog_layout.addWidget(self.threshold_spin, 0, 1)
        
        recog_layout.addWidget(QLabel("Camera Index:"), 1, 0)
        self.camera_spin = QSpinBox()
        self.camera_spin.setRange(0, 10)
        self.camera_spin.setValue(self.config.get("camera_index", 0))
        self.camera_spin.valueChanged.connect(
            lambda v: self.config.set("camera_index", v)
        )
        recog_layout.addWidget(self.camera_spin, 1, 1)
        
        recog_group.setLayout(recog_layout)
        
        # Admin settings
        admin_group = QGroupBox("Admin Settings")
        admin_layout = QVBoxLayout()
        
        self.auto_save_check = QCheckBox("Auto-save recognition data")
        self.auto_save_check.setChecked(self.config.get("auto_save", True))
        self.auto_save_check.stateChanged.connect(
            lambda s: self.config.set("auto_save", bool(s))
        )
        
        admin_layout.addWidget(self.auto_save_check)
        admin_group.setLayout(admin_layout)
        
        layout.addWidget(theme_group)
        layout.addWidget(recog_group)
        layout.addWidget(admin_group)
        layout.addStretch()
        
        settings_tab.setLayout(layout)
        return settings_tab
    
    def setup_camera(self):
        self.camera = cv2.VideoCapture(self.config.get("camera_index", 0))
    
    def toggle_camera(self):
        if not self.is_camera_active:
            self.is_camera_active = True
            self.start_btn.setText("Stop Camera")
            self.camera_timer = QTimer()
            self.camera_timer.timeout.connect(self.update_camera_feed)
            self.camera_timer.start(30)  # ~30 FPS
        else:
            self.is_camera_active = False
            self.start_btn.setText("Start Camera")
            if hasattr(self, 'camera_timer'):
                self.camera_timer.stop()
    
    def update_camera_feed(self):
        if self.camera is not None:
            ret, frame = self.camera.read()
            if ret:
                # Process frame for face recognition
                processed_frame, names = self.face_system.recognize_faces(frame)
                
                # Convert to QImage
                rgb_image = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
                
                # Display image
                pixmap = QPixmap.fromImage(qt_image)
                self.camera_label.setPixmap(
                    pixmap.scaled(self.camera_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                )
                
                # Update stats
                stats = self.face_system.get_attendance_stats()
                self.update_stats_signal.emit(stats)
                
                # Update logs
                if names:
                    self.update_logs(names)
    
    def update_dashboard(self):
        # Update chart
        self.update_chart()
    
    def update_chart(self):
        # Sample data - replace with real data
        x = list(range(24))
        y = [np.random.randint(1, 10) for _ in range(24)]
        
        self.plot_widget.clear()
        self.plot_widget.plot(x, y, pen=pg.mkPen(color='#007acc', width=2))
    
    def update_stats_display(self, stats):
        self.total_card.findChild(QLabel, "", Qt.FindDirectChildrenOnly)[1].setText(
            str(stats["total_recognized"])
        )
        self.today_card.findChild(QLabel, "", Qt.FindDirectChildrenOnly)[1].setText(
            str(stats["today_attendance"])
        )
        self.active_card.findChild(QLabel, "", Qt.FindDirectChildrenOnly)[1].setText(
            str(stats["current_active"])
        )
    
    def update_logs(self, names):
        current_time = datetime.now().strftime("%H:%M:%S")
        
        for name in names:
            if name != "Unknown":
                row_count = self.logs_table.rowCount()
                self.logs_table.insertRow(0)
                self.logs_table.setItem(0, 0, QTableWidgetItem(current_time))
                self.logs_table.setItem(0, 1, QTableWidgetItem(name))
                self.logs_table.setItem(0, 2, QTableWidgetItem("Recognized"))
    
    def register_face(self):
        if self.camera is not None and self.is_camera_active:
            ret, frame = self.camera.read()
            if ret:
                name, ok = QLineEdit.getText(self, "Register Face", "Enter name:")
                if ok and name:
                    if self.face_system.register_face(frame, name):
                        QMessageBox.information(self, "Success", f"Face registered for {name}")
                    else:
                        QMessageBox.warning(self, "Error", "Failed to register face")
    
    def change_theme(self, theme_name):
        theme_map = {
            "Dark Blue": "dark_blue",
            "Light Blue": "light_blue",
            "Dark": "dark",
            "Light": "light"
        }
        self.config.set_theme(theme_map.get(theme_name, "dark_blue"))
    
    def closeEvent(self, event):
        if self.camera is not None:
            self.camera.release()
        event.accept()