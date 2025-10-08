# SMARTI&E Financial Chatbot- Windows Setup Script
# Save this as setup.ps1 and run: powershell -ExecutionPolicy Bypass -File setup.ps1

Write-Host "SMARTI&E Financial ChatbotSetup" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ first." -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "`n📦 Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists." -ForegroundColor Gray
} else {
    python -m venv venv
    Write-Host " Virtual environment created." -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`n🔧 Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "`n Installing dependencies..." -ForegroundColor Yellow
pip install -r backend\requirements.txt

# Initialize database
Write-Host "`n🗄️ Initializing database..." -ForegroundColor Yellow
cd backend
python database.py
cd ..

# Train Rasa model
Write-Host "`n Training Rasa model..." -ForegroundColor Yellow
cd rasa_bot
rasa train
cd ..

Write-Host "`nSetup complete!" -ForegroundColor Green
Write-Host "`nTo start the services, run these commands in separate terminals:" -ForegroundColor Cyan
Write-Host "1. cd rasa_bot; rasa run actions --port 5055" -ForegroundColor White
Write-Host "2. cd rasa_bot; rasa run --enable-api --cors '*' --port 5005" -ForegroundColor White
Write-Host "3. cd backend; python app.py" -ForegroundColor White
Write-Host "`n4. Open frontend\index.html in your browser" -ForegroundColor White

Write-Host "`nDemo credentials:" -ForegroundColor Cyan
Write-Host "Username: demo_user" -ForegroundColor White
Write-Host "Password: password123" -ForegroundColor White

# Create batch files for easy service startup
Write-Host "`n Creating startup batch files..." -ForegroundColor Yellow

# Action server batch file
@"
@echo off
title Rasa Action Server
cd /d "%~dp0rasa_bot"
call ..\venv\Scripts\activate.bat
rasa run actions --port 5055
pause
"@ | Out-File -FilePath "start_actions.bat" -Encoding ASCII

# Rasa server batch file
@"
@echo off
title Rasa Core Server
cd /d "%~dp0rasa_bot"
call ..\venv\Scripts\activate.bat
rasa run --enable-api --cors "*" --port 5005
pause
"@ | Out-File -FilePath "start_rasa.bat" -Encoding ASCII

# Flask backend batch file
@"
@echo off
title Flask Backend
cd /d "%~dp0backend"
call ..\venv\Scripts\activate.bat
python app.py
pause
"@ | Out-File -FilePath "start_backend.bat" -Encoding ASCII

Write-Host " Created startup batch files:" -ForegroundColor Green
Write-Host "- start_actions.bat (Rasa Action Server)" -ForegroundColor White
Write-Host "- start_rasa.bat (Rasa Core Server)" -ForegroundColor White
Write-Host "- start_backend.bat (Flask Backend)" -ForegroundColor White

Write-Host "`nYou can now double-click these .bat files to start each service!" -ForegroundColor Cyan