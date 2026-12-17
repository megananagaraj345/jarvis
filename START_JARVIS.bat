@echo off
title JARVIS
cd /d "%~dp0"
if not exist venv\Scripts\activate.bat ( echo Run INSTALL_WINDOWS.bat first. & pause & exit /b )
start "" /min ollama serve >nul 2>nul
call venv\Scripts\activate.bat
python server.py
pause
