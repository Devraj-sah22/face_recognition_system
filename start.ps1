# start.ps1

# Check if virtual environment exists
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run install.ps1 first" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the application
python main.py