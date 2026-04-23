@echo off
echo Setting up CareerConnect Task Management System...

echo.
echo === Frontend Setup ===
cd frontend
echo Installing frontend dependencies...
npm install --legacy-peer-deps
echo Frontend setup complete!

echo.
echo === Backend Setup ===
cd ..\backend
echo Creating Python virtual environment...
python -m venv venv
echo Activating virtual environment...
call venv\Scripts\activate
echo Installing backend dependencies...
pip install -r requirements.txt
echo Backend setup complete!

echo.
echo === Database Setup ===
echo Setting up database...
flask db upgrade
echo Database setup complete!

echo.
echo === Starting Services ===
echo Starting backend server...
start "Backend Server" cmd /k "cd backend && venv\Scripts\activate && python run.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak

echo Starting frontend server...
start "Frontend Server" cmd /k "cd frontend && npm start"

echo.
echo === Setup Complete! ===
echo Frontend: http://localhost:3000
echo Backend: http://localhost:5000
echo.
echo Press any key to exit...
pause >nul
