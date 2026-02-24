#!/usr/bin/env python3
"""
Launch script for Document Intelligence Orchestrator Web UI
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def main():
    """Launch the web UI application"""
    
    # Ensure we're in the right directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Check if virtual environment is activated
    if not os.environ.get('VIRTUAL_ENV'):
        venv_python = script_dir / 'venv' / 'Scripts' / 'python.exe'
        if venv_python.exists():
            print("🔄 Activating virtual environment...")
            os.environ['VIRTUAL_ENV'] = str(script_dir / 'venv')
            os.environ['PATH'] = f"{script_dir / 'venv' / 'Scripts'}{os.pathsep}{os.environ['PATH']}"
        else:
            print("❌ Virtual environment not found. Please run 'python -m venv venv' first.")
            return 1
    
    print("🚀 Starting Document Intelligence Orchestrator Web UI...")
    print("📍 URL: http://localhost:8080")
    print("⚡ Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Start the web application
        process = subprocess.Popen([
            sys.executable, '-m', 'uvicorn',
            'web_app:app',
            '--host', '0.0.0.0',
            '--port', '8080',
            '--reload',
            '--log-level', 'info'
        ])
        
        # Wait a bit for the server to start
        time.sleep(2)
        
        # Open browser automatically
        try:
            webbrowser.open('http://localhost:8080')
            print("🌐 Browser opened automatically")
        except:
            print("💡 Please open http://localhost:8080 in your browser")
        
        # Wait for the process to complete
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down server...")
        process.terminate()
        process.wait()
        print("✅ Server stopped successfully")
        
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
