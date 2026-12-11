@echo off
REM Daily revision run: reissue only cars that gained BOM lines overnight.
REM Registered in Windows Task Scheduler (logged-on) to run each morning.
setlocal
cd /d "%~dp0"
python wo_generator.py --mode daily --cars Cars.txt
if errorlevel 1 (
  echo WO daily run failed - check _logs. 1>&2
  exit /b 1
)
exit /b 0
