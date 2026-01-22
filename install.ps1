# install.ps1

Write-Host "Setting up Face Recognition System..." -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan

# 1. Create and activate virtual environment
Write-Host "`n1. Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    .\venv\Scripts\Activate.ps1
    Write-Host "Virtual environment activated!" -ForegroundColor Green
} else {
    Write-Host "Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# 2. Upgrade pip
Write-Host "`n2. Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# 3. Install basic requirements
Write-Host "`n3. Installing basic packages..." -ForegroundColor Yellow
pip install PyQt5 PyQt5-sip numpy Pillow pyqtgraph qdarkstyle

# 4. Install OpenCV
Write-Host "`n4. Installing OpenCV..." -ForegroundColor Yellow
pip install opencv-python opencv-contrib-python

# 5. Install face-recognition dependencies
Write-Host "`n5. Installing face recognition dependencies..." -ForegroundColor Yellow
pip install cmake scikit-learn

# 6. Install dlib (Windows wheel)
Write-Host "`n6. Installing dlib..." -ForegroundColor Yellow
$python_version = (python -c "import sys; print(f'{sys.version_info.major}{sys.version_info.minor}')")
Write-Host "Python version: $python_version" -ForegroundColor Cyan

# Try to download appropriate dlib wheel
$dlib_url = "https://github.com/sachadee/Dlib-windows-wheel/raw/master/dlib-19.24.2-cp$python_version-cp$python_version-win_amd64.whl"
Write-Host "Downloading dlib from: $dlib_url" -ForegroundColor Cyan

try {
    pip install $dlib_url
    Write-Host "dlib installed successfully!" -ForegroundColor Green
} catch {
    Write-Host "Failed to install dlib from URL, trying alternative..." -ForegroundColor Yellow
    # Try alternative approach with face-recognition
    pip install face-recognition
}

# 7. Install remaining packages
Write-Host "`n7. Installing remaining packages..." -ForegroundColor Yellow
pip install scikit-learn pyqtgraph qdarkstyle

# 8. Create necessary directories
Write-Host "`n8. Creating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data\faces"
New-Item -ItemType Directory -Force -Path "assets\icons"
New-Item -ItemType Directory -Force -Path "assets\styles"
New-Item -ItemType Directory -Force -Path "utils"
New-Item -ItemType Directory -Force -Path "core"
New-Item -ItemType Directory -Force -Path "ui"

# 9. Create empty __init__.py files
Write-Host "`n9. Creating package files..." -ForegroundColor Yellow
New-Item -ItemType File -Force -Path "utils\__init__.py"
New-Item -ItemType File -Force -Path "core\__init__.py"
New-Item -ItemType File -Force -Path "ui\__init__.py"

Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host "Installation completed successfully!" -ForegroundColor Green
Write-Host "To run the application:" -ForegroundColor Yellow
Write-Host "1. Activate virtual environment: .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "2. Run the app: python main.py" -ForegroundColor Cyan
Write-Host "`n" -ForegroundColor White