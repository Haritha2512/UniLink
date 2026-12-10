@echo off
cd /d "%~dp0"
echo ========================================================
echo   Starting UniLink (FastAPI Backend + Vite Frontend)
echo ========================================================

start "UniLink Backend (FastAPI - Port 8000)" cmd /k "cd /d "%~dp0backend" && start_backend.bat"
start "UniLink Frontend (Vite - Port 5173)" cmd /k "cd /d "%~dp0frontend" && start_frontend.bat"

echo.
echo UniLink services launched:
echo  - Backend API: http://localhost:8000/docs
echo  - Web Frontend: http://localhost:5173
echo ========================================================
