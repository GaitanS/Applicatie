@echo off
echo ==========================================
echo  Work Instructions Web Application
echo ==========================================
echo.

REM Activate Python virtual environment
echo [1/3] Activating Python environment...
call work-instructions-django-env\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate Python environment!
    echo Please ensure work-instructions-django-env folder exists.
    pause
    exit /b 1
)

REM Navigate to application folder
echo [2/3] Navigating to application folder...
cd work_instructions_web
if errorlevel 1 (
    echo ERROR: Failed to navigate to work_instructions_web folder!
    pause
    exit /b 1
)

REM Start Django development server
echo [3/3] Starting Django server...
echo.
echo ==========================================
echo  Server will start on: http://127.0.0.1:8000
echo  Press Ctrl+C to stop the server
echo ==========================================
echo.

python manage.py runserver
if errorlevel 1 (
    echo.
    echo ERROR: Failed to start Django server!
    echo Please check if all dependencies are installed.
    pause
    exit /b 1
)

pause
