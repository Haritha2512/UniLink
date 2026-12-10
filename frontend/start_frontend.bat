@echo off
cd /d "%~dp0"
echo Starting UniLink Web Frontend (Vite)...
if exist "%USERPROFILE%\nodejs\npm.cmd" (
    "%USERPROFILE%\nodejs\npm.cmd" run dev
) else (
    npm run dev
)
