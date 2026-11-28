@echo off
chcp 65001 >nul
title SiberLab .EXE Olusturucu
echo ========================================================
echo   SiberLab Masaustu Uygulamasini .EXE Dosyasina Cevir
echo ========================================================
echo.

set "PYCMD="
where py >nul 2>nul && set "PYCMD=py"
if "%PYCMD%"=="" (
    where python >nul 2>nul && set "PYCMD=python"
)
if "%PYCMD%"=="" (
    echo [HATA] Python 3 bulunamadi. Lutfen https://www.python.org adresinden kurun.
    pause
    exit /b 1
)

%PYCMD% -m pip show pyinstaller >nul 2>nul
if %errorlevel% neq 0 (
    echo PyInstaller kuruluyor...
    %PYCMD% -m pip install pyinstaller
)

echo.
echo SiberLab.exe derleniyor, lutfen bekleyin...
%PYCMD% -m PyInstaller --noconfirm --onefile --windowed --name "SiberLab" "%~dp0siber_lab_app.py"
echo.
if exist "%~dp0dist\SiberLab.exe" (
    echo [BASARILI] Uygulamaniz hazir: dist\SiberLab.exe
) else (
    echo [HATA] Derleme sirasinda sorun olustu.
)
pause
