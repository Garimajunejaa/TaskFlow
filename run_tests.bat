@echo off
echo 🧪 Running CareerConnect Tests
echo ================================

echo 📊 Running backend tests...
cd backend
python -m pytest tests/ -v
set BACKEND_EXIT_CODE=%ERRORLEVEL%

echo 🎨 Running frontend tests...
cd ..\frontend
npm test -- --watchAll=false
set FRONTEND_EXIT_CODE=%ERRORLEVEL%

echo.
echo ================================
echo Test Results:
if %BACKEND_EXIT_CODE% equ 0 (
    echo Backend: ✅ PASSED
) else (
    echo Backend: ❌ FAILED
)

if %FRONTEND_EXIT_CODE% equ 0 (
    echo Frontend: ✅ PASSED
) else (
    echo Frontend: ❌ FAILED
)

if %BACKEND_EXIT_CODE% equ 0 if %FRONTEND_EXIT_CODE% equ 0 (
    echo 🎉 All tests passed!
    exit /b 0
) else (
    echo 💥 Some tests failed!
    exit /b 1
)
