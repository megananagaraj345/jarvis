@echo off
title Installing JARVIS
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Installing Python 3.12...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo Python installed. CLOSE this window and run INSTALL_WINDOWS.bat again.
  pause & exit /b
)
python -m venv venv
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 ( echo PACKAGE INSTALL FAILED - send me the red text. & pause & exit /b )
set "OLL=ollama"
where ollama >nul 2>nul
if errorlevel 1 (
  echo Installing Ollama...
  winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
  set "OLL=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
)
start "" /min "%OLL%" serve
timeout /t 6 >nul
echo Downloading AI model (about 2 GB, one time)...
"%OLL%" pull llama3.2:3b
echo ===== DONE! Double-click START_JARVIS.bat =====
pause
