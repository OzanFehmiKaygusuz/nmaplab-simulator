@echo off
title SiberLab Masaustu Baslatiliyor...
where pyw >nul 2>nul
if %errorlevel%==0 (
    start "" pyw "%~dp0siber_lab_app.py"
    exit /b
)
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw "%~dp0siber_lab_app.py"
    exit /b
)
where py >nul 2>nul
if %errorlevel%==0 (
    py "%~dp0siber_lab_app.py"
    exit /b
)
python "%~dp0siber_lab_app.py"
if %errorlevel% neq 0 (
    echo.
    echo [HATA] Python 3 bulunamadi. Lutfen https://www.python.org adresinden Python 3 kurun.
    pause
)
