import sys
from PyQt5.QtWidgets import QApplication
from core.config import Config
from ui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    config = Config()
    window = MainWindow(config)
    window.show()
    sys.exit(app.exec_())