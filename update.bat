@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
python optimize.py
python build.py
if errorlevel 1 (
  pause
  exit /b 1
)
echo.
set "MSG="
set /p "MSG=Commit message (Enter = Update portfolio): "
if not defined MSG set "MSG=Update portfolio"
set "MSG=!MSG:"=!"
git add -A
git commit -m "!MSG!"
git push
pause
