@echo off
cd /d "%~dp0"
set /p T=New project title:
python new_project.py "%T%"
pause
