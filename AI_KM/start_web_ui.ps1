# Document Intelligence Orchestrator Web UI Launcher
# PowerShell script for Windows users

Write-Host "🚀 Document Intelligence Orchestrator Web UI" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Gray

# Check if we're in the correct directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Check for virtual environment
if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv venv" -ForegroundColor Yellow
    Write-Host "Then: pip install -r requirements.txt" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "🔧 Activating virtual environment..." -ForegroundColor Cyan
& "venv\Scripts\Activate.ps1"

Write-Host "🌐 Starting web server..." -ForegroundColor Cyan
Write-Host "📍 URL: http://localhost:8081" -ForegroundColor Yellow
Write-Host "⚡ Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

try {
    # Start the server
    $job = Start-Job -ScriptBlock {
        param($path)
        Set-Location $path
        & "venv\Scripts\python.exe" -m uvicorn web_app:app --host 0.0.0.0 --port 8081 --reload
    } -ArgumentList $PWD

    # Wait a moment for server to start
    Start-Sleep -Seconds 3

    # Try to open browser
    try {
        Start-Process "http://localhost:8081"
        Write-Host "🌐 Browser opened automatically" -ForegroundColor Green
    }
    catch {
        Write-Host "💡 Please open http://localhost:8081 in your browser" -ForegroundColor Yellow
    }

    # Wait for job to complete or user to stop
    Wait-Job $job | Out-Null
    Receive-Job $job

    # Clean up
    Remove-Job $job -Force
}
catch {
    Write-Host "❌ Error starting server: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "✅ Server stopped" -ForegroundColor Green
Read-Host "Press Enter to exit"
