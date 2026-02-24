@echo off
echo 🧠 Document Intelligence Orchestrator - Training Script
echo ======================================================
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo ❌ Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then install dependencies: pip install -r requirements.txt
    pause
    exit /b 1
)

echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo 📋 Training Options:
echo 1. Run demo training (recommended for first time)
echo 2. Train on your documents
echo 3. Create training configuration file
echo 4. Test existing trained model
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo 🚀 Running demo training...
    python demo_training.py
) else if "%choice%"=="2" (
    set /p docpath="Enter path to your documents folder: "
    echo.
    echo 🔧 Training on documents in %docpath%...
    python train_knowledge_base.py "%docpath%" --test
) else if "%choice%"=="3" (
    echo.
    echo 📄 Creating training configuration...
    python train_knowledge_base.py --create-config
    echo ✅ Configuration file created: training_config.json
    echo Edit this file to customize your training settings.
) else if "%choice%"=="4" (
    set /p indexpath="Enter path to trained index (e.g., knowledge_base/index): "
    echo.
    echo 🧪 Testing trained model...
    python train_knowledge_base.py --test-only "%indexpath%"
) else (
    echo ❌ Invalid choice!
)

echo.
pause
