# Moodify Quick Start Script
# Run this after setting up .env

# Check if Python is installed
python --version

if ($LASTEXITCODE -ne 0) {
    Write-Host "Python is not installed. Please install Python 3.9+ first." -ForegroundColor Red
    exit 1
}

# Check if Node is installed
node --version

if ($LASTEXITCODE -ne 0) {
    Write-Host "Node.js is not installed. Please install Node.js 18+ first." -ForegroundColor Red
    exit 1
}

Write-Host "=== Moodify Quick Start ===" -ForegroundColor Green
Write-Host ""

# Backend setup
Write-Host "Setting up backend..." -ForegroundColor Cyan
cd backend

if (-not (Test-Path ".env")) {
    Write-Host "ERROR: .env file not found in backend/" -ForegroundColor Red
    Write-Host "Please copy .env.example to .env and add your Spotify credentials" -ForegroundColor Yellow
    exit 1
}

Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install Python dependencies" -ForegroundColor Red
    exit 1
}

Write-Host "Backend setup complete!" -ForegroundColor Green
Write-Host ""

# Frontend setup
Write-Host "Setting up frontend..." -ForegroundColor Cyan
cd ..\frontend

if (-not (Test-Path "package.json")) {
    Write-Host "ERROR: package.json not found in frontend/" -ForegroundColor Red
    exit 1
}

Write-Host "Installing Node dependencies..." -ForegroundColor Yellow
npm install

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install Node dependencies" -ForegroundColor Red
    exit 1
}

Write-Host "Frontend setup complete!" -ForegroundColor Green
Write-Host ""

# Success message
Write-Host "=== Setup Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "To start the application:" -ForegroundColor Yellow
Write-Host "  1. Open a terminal and run: cd backend && python main.py" -ForegroundColor White
Write-Host "  2. Open another terminal and run: cd frontend && npm run dev" -ForegroundColor White
Write-Host "  3. Open http://localhost:3000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "Happy Moodifying! 🎵" -ForegroundColor Magenta
