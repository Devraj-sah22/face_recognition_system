@echo off
echo Installing Face Recognition System...
echo ======================================

REM Create virtual environment
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
python -m pip install --upgrade pip

REM Install packages
echo Installing PyQt5...
pip install PyQt5

echo Installing OpenCV...
pip install opencv-python

echo Installing other dependencies...
pip install numpy Pillow pyqtgraph qdarkstyle scikit-learn

REM Create directories
mkdir data\faces 2>nul
mkdir data\models 2>nul
mkdir assets 2>nul
mkdir utils 2>nul
mkdir core 2>nul
mkdir ui 2>nul

REM Create __init__.py files
echo. > utils\__init__.py
echo. > core\__init__.py
echo. > ui\__init__.py

echo.
echo ======================================
echo Installation completed!
echo.
echo To run the application:
echo 1. Activate virtual environment: venv\Scripts\activate.bat
echo 2. Run: python main.py
echo.
pause