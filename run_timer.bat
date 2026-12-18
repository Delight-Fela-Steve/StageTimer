@echo off
setlocal
title Stage Countdown launcher
cd /d "%~dp0"

set "VENV_PY=.venv\Scripts\python.exe"
set "VENV_PYW=.venv\Scripts\pythonw.exe"
set "STAMP=.venv\requirements.installed"

rem ---- 1. Virtual environment ------------------------------------------
if exist "%VENV_PY%" (
    echo [OK] Virtual environment found.
    goto check_reqs
)

set "PYTHON="
py -3 --version >nul 2>&1 && set "PYTHON=py -3"
if not defined PYTHON (
    python --version >nul 2>&1 && set "PYTHON=python"
)
if not defined PYTHON (
    echo [ERROR] Python 3 was not found.
    echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
    goto fail
)

echo Creating virtual environment...
%PYTHON% -m venv .venv
if errorlevel 1 (
    echo [ERROR] Could not create the virtual environment.
    goto fail
)

rem ---- 2. Requirements ---------------------------------------------------
:check_reqs
if not exist "%STAMP%" goto install
fc /b "requirements.txt" "%STAMP%" >nul 2>&1
if errorlevel 1 goto install
"%VENV_PY%" -c "import PySide6" >nul 2>&1
if errorlevel 1 goto install
echo [OK] Requirements already installed.
goto start_app

:install
echo Installing requirements (first run can take a few minutes)...
"%VENV_PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Installing requirements failed. See the messages above.
    goto fail
)
copy /y "requirements.txt" "%STAMP%" >nul
echo [OK] Requirements installed.

rem ---- 3. Start the app --------------------------------------------------
:start_app
echo Starting Stage Countdown...
start "" "%VENV_PYW%" main.py
exit /b 0

:fail
echo.
pause
exit /b 1
