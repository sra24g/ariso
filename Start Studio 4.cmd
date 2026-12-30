@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  call "Setup Studio 4.cmd" || goto fail
)
.venv\Scripts\python.exe -X utf8 backend\studio4_server.py || goto fail
exit /b 0
:fail
echo Check Setup Studio 4.cmd and docs\studio4.md.
pause
exit /b 1
