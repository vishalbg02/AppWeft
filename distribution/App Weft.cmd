@echo off
setlocal
cd /d "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (
  echo Install uv from https://docs.astral.sh/uv/ and open App Weft again.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
uv run --no-project --python 3.12 --no-config start.py %*
if /i "%~1"=="--check" exit /b %errorlevel%
if errorlevel 1 (
  pause
  exit /b 1
)
