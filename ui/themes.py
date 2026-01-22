from PyQt5.QtGui import QPalette, QColor, QFont
from PyQt5.QtCore import Qt
import qdarkstyle

class ThemeManager:
    def __init__(self):
        self.themes = {
            "dark_blue": self.dark_blue_theme,
            "light_blue": self.light_blue_theme,
            "dark": self.dark_theme,
            "light": self.light_theme
        }
    
    def apply_theme(self, app, theme_name):
        if theme_name in self.themes:
            self.themes[theme_name](app)
    
    def dark_blue_theme(self, app):
        """Dark theme with blue accents"""
        dark_palette = QPalette()
        
        # Base colors
        dark_palette.setColor(QPalette.Window, QColor(30, 34, 45))
        dark_palette.setColor(QPalette.WindowText, Qt.white)
        dark_palette.setColor(QPalette.Base, QColor(25, 29, 35))
        dark_palette.setColor(QPalette.AlternateBase, QColor(30, 34, 45))
        dark_palette.setColor(QPalette.ToolTipBase, QColor(40, 44, 52))
        dark_palette.setColor(QPalette.ToolTipText, Qt.white)
        dark_palette.setColor(QPalette.Text, Qt.white)
        dark_palette.setColor(QPalette.Button, QColor(40, 44, 52))
        dark_palette.setColor(QPalette.ButtonText, Qt.white)
        
        # Blue accents
        dark_palette.setColor(QPalette.Highlight, QColor(0, 122, 204))
        dark_palette.setColor(QPalette.HighlightedText, Qt.black)
        
        # Disabled colors
        dark_palette.setColor(QPalette.Disabled, QPalette.Text, QColor(127, 127, 127))
        dark_palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(127, 127, 127))
        
        app.setPalette(dark_palette)
        
        # Apply QDarkStyle for additional styling
        app.setStyleSheet(qdarkstyle.load_stylesheet_pyqt5() + """
            QPushButton {
                background-color: #2a2d3a;
                border: 1px solid #3a3d4a;
                border-radius: 4px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a3d4a;
                border: 1px solid #007acc;
            }
            QPushButton:pressed {
                background-color: #1a1d2a;
            }
            QPushButton#primary {
                background-color: #007acc;
                color: white;
            }
            QLabel#title {
                font-size: 18px;
                font-weight: bold;
                color: #007acc;
            }
            QFrame#card {
                background-color: #2a2d3a;
                border-radius: 8px;
                border: 1px solid #3a3d4a;
            }
        """)
    
    def light_blue_theme(self, app):
        """Light theme with blue accents"""
        light_palette = QPalette()
        
        light_palette.setColor(QPalette.Window, QColor(240, 244, 248))
        light_palette.setColor(QPalette.WindowText, Qt.black)
        light_palette.setColor(QPalette.Base, Qt.white)
        light_palette.setColor(QPalette.AlternateBase, QColor(240, 244, 248))
        light_palette.setColor(QPalette.Text, Qt.black)
        light_palette.setColor(QPalette.Button, QColor(240, 244, 248))
        light_palette.setColor(QPalette.ButtonText, Qt.black)
        light_palette.setColor(QPalette.Highlight, QColor(0, 122, 204))
        light_palette.setColor(QPalette.HighlightedText, Qt.white)
        
        app.setPalette(light_palette)
        app.setStyleSheet("""
            QPushButton {
                background-color: #e1e5eb;
                border: 1px solid #d1d5db;
                border-radius: 4px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d1d5db;
                border: 1px solid #007acc;
            }
            QPushButton#primary {
                background-color: #007acc;
                color: white;
            }
        """)
    
    def dark_theme(self, app):
        app.setStyleSheet(qdarkstyle.load_stylesheet_pyqt5())
    
    def light_theme(self, app):
        app.setStyleSheet("")