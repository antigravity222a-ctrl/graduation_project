@echo off
title Aseel Senior Server

echo ========================================================
echo       Aseel Senior - Graduation Products Server
echo ========================================================
echo.

if exist "%~dp0manage.py" (
    cd /d "%~dp0"
) else if exist "%~dp0back-end\manage.py" (
    cd /d "%~dp0back-end"
)

echo [1/2] Opening browser at http://127.0.0.1:8000/ ...
start "" cmd /c "timeout /t 2 /nobreak > nul & start http://127.0.0.1:8000/"

echo [2/2] Starting Django server with Virtual Environment...
echo (Press Ctrl + C to stop the server)
echo.

:: 1. Prioritize Virtual Environment
if exist "%~dp0back-end\venv\Scripts\python.exe" (
    echo [OK] Using Virtual Environment: %~dp0back-end\venv
    "%~dp0back-end\venv\Scripts\python.exe" manage.py runserver 8000
    goto end
)

if exist "%~dp0venv\Scripts\python.exe" (
    echo [OK] Using Virtual Environment: %~dp0venv
    "%~dp0venv\Scripts\python.exe" manage.py runserver 8000
    goto end
)

:: 2. Fallback to py launcher
where py >nul 2>nul
if %errorlevel% equ 0 (
    echo Using py launcher...
    py manage.py runserver 8000
    goto end
)

:: 3. Fallback to system python
if exist "%LOCALAPPDATA%\Programs\Python\Python315\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python315\python.exe" manage.py runserver 8000
    goto end
)

where python >nul 2>nul
if %errorlevel% equ 0 (
    python manage.py runserver 8000
    goto end
)

echo Error: Python was not found. Please make sure Python is installed.

:end
pause
