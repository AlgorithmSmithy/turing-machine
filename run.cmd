@echo off
cd /d "%~dp0"
if exist "%LocalAppData%\Programs\Python\Python312\pythonw.exe" (
    start "" "%LocalAppData%\Programs\Python\Python312\pythonw.exe" "%~dp0gui.py"
    exit /b
)
python gui.py
