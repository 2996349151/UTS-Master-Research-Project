# Run script for Doctor Agent project
# Usage: powershell -ExecutionPolicy Bypass -File run.ps1

# 1. Activate virtual environment if exists
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..."
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host "No virtual environment found. Skipping activation."
}

# 2. Install requirements
if (Test-Path ".\requirements.txt") {
    Write-Host "Installing requirements..."
    pip install -r .\requirements.txt
} else {
    Write-Host "No requirements.txt found. Skipping pip install."
}

# 3. Run main.py
Write-Host "Running main.py..."
python .\main.py
