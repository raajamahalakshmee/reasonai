@echo off
echo Starting Reasona Backend Server...
echo Server will be available at: http://localhost:8000
echo Press Ctrl+C to stop the server
echo.

cd /d "%~dp0"
uvicorn app:app --host 0.0.0.0 --port 8000 --reload