Write-Host "🚀 Starting AegisEHR System..." -ForegroundColor Cyan

$backendPath = Join-Path $PSScriptRoot "backend"
$frontendPath = Join-Path $PSScriptRoot "frontend"

# Check if Backend Exists
if (!(Test-Path $backendPath)) {
    Write-Error "Backend directory not found!"
    exit 1
}

# Start Backend
Write-Host "Starting Backend Server (Flask)..." -ForegroundColor Green
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; if (Test-Path 'venv') { .\venv\Scripts\activate }; python main.py" -WindowStyle Minimized

# Start Frontend
Write-Host "Starting Frontend Server..." -ForegroundColor Green
Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; python -m http.server 8000" -WindowStyle Minimized

# Open Browser
Write-Host "Opening Application in Browser..." -ForegroundColor Yellow
Start-Process "http://localhost:8000"

Write-Host "✅ System Started!" -ForegroundColor Cyan
Write-Host "Backend running on http://localhost:5000"
Write-Host "Frontend running on http://localhost:8000"
