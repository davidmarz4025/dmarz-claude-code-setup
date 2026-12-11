@echo off
REM Weekly full set: rebuild every car's work order fresh, one folder per week.
setlocal
cd /d "%~dp0"
python wo_generator.py --mode weekly --cars Cars.txt
exit /b %errorlevel%
