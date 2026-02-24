@echo off
echo Starting Document Intelligence Orchestrator Web UI...
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Error: Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then install dependencies: pip install -r requirements.txt
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting web server...
echo Open your browser to: http://localhost:8080
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn web_app:app --host 0.0.0.0 --port 8080 --reload

pause
