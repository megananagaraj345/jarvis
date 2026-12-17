@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --onefile --name JARVIS --add-data "hud;hud" --collect-all yt_dlp --hidden-import skills --hidden-import sysctl --hidden-import brain --hidden-import config server.py
echo Done: dist\JARVIS.exe
pause
