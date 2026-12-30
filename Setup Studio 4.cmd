@echo off
cd /d "%~dp0"
where uv >nul 2>nul || (echo Install uv first. & exit /b 1)
if not exist ".venv\Scripts\python.exe" (
 uv venv --python 3.12 .venv || exit /b 1
)
uv pip install --python .venv\Scripts\python.exe -r requirements.txt || exit /b 1
uv pip check --python .venv\Scripts\python.exe || exit /b 1
.venv\Scripts\python.exe scripts\system_health.py || exit /b 1
.venv\Scripts\python.exe -m pytest -q || exit /b 1
