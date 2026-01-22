from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QLineEdit, QFrame, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

class LoginScreen(QWidget):
    login_successful = pyqtSignal()
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Face Recognition System - Login")
        self.setFixedSize(400, 500)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)
        
        # Header
        header = QLabel("FACE RECOGNITION SYSTEM")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #007acc;
            margin-bottom: 30px;
        """)
        layout.addWidget(header)
        
        # Login card
        card = QFrame()
        card.setObjectName("card")
        card.setFixedSize(300, 300)
        
        card_layout = QVBoxLayout()
        card_layout.setSpacing(20)
        card_layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Admin Login")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        card_layout.addWidget(title)
        
        # Username
        username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter admin username")
        self.username_input.setText("admin")
        
        # Password
        password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText(self.config.get("admin_password", "admin123"))
        
        # Login button
        login_btn = QPushButton("Login")
        login_btn.setObjectName("primary")
        login_btn.clicked.connect(self.authenticate)
        
        card_layout.addWidget(username_label)
        card_layout.addWidget(self.username_input)
        card_layout.addWidget(password_label)
        card_layout.addWidget(self.password_input)
        card_layout.addWidget(login_btn)
        
        card.setLayout(card_layout)
        layout.addWidget(card)
        
        # Footer
        footer = QLabel("© 2024 Face Recognition System v1.0")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #888; margin-top: 20px;")
        layout.addWidget(footer)
        
        self.setLayout(layout)
        
        # Set enter key to trigger login
        self.password_input.returnPressed.connect(self.authenticate)
    
    def authenticate(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if username == "admin" and password == self.config.get("admin_password", "admin123"):
            self.login_successful.emit()
        else:
            QMessageBox.warning(self, "Login Failed", 
                               "Invalid username or password. Please try again.")
            self.password_input.clear()
            self.password_input.setFocus()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()