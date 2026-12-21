@echo off
cd /d "%~dp0"
python optimize.py
python build.py
if errorlevel 1 pause & exit /b 1
echo.
set /p MSG=Commit message (Enter = "Update portfolio"):
if "%MSG%"=="" set MSG=Update portfolio
git add -A
git commit -m "%MSG%"
git push
pause
