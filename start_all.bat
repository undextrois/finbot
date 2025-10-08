REM Save as start_all.bat in your finbot directory
REM This will start all services in separate windows

@echo off
echo Starting Financial Chatbot Services...

REM Start backend
start "Flask Backend" cmd /k "cd backend && python app.py"

REM Wait a moment
timeout /t 3 /nobreak

REM Start Rasa actions
start "Rasa Actions" cmd /k "cd rasa_bot && rasa run actions --port 5055"

REM Wait a moment
timeout /t 3 /nobreak

REM Start Rasa core
start "Rasa Core" cmd /k "cd rasa_bot && rasa run --enable-api --cors '*' --port 5005"

REM Wait a moment
timeout /t 3 /nobreak

REM Start frontend server
start "Frontend Server" cmd /k "cd frontend && python -m http.server 8000"

REM Wait a moment
timeout /t 2 /nobreak

REM Open browser
start http://localhost:8000

echo All services started! Check the opened windows for status.
echo Frontend: http://localhost:8000
echo Backend API: http://localhost:5000
echo Demo credentials: demo_user / password123
pause