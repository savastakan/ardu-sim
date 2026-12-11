@echo off
rem First-time setup after downloading this repository: fetches Python into .\python, then
rem installs the Python packages and the ArduPilot SITL files (through araclar\guncelle.py).
rem Needs internet and 64-bit Windows 10/11. Safe to run again.
setlocal
title Kur
cd /d "%~dp0"
set "PYVER=3.11.9"
set "PYTHON=%~dp0python\python.exe"
set PYTHONNOUSERSITE=1

if exist "%PYTHON%" goto have_python
echo [1/3] Python %PYVER% indiriliyor (nuget.org)...
set "KURTMP=%TEMP%\ardu-sim-kur-%RANDOM%"
mkdir "%KURTMP%"
if errorlevel 1 goto fail
curl.exe -L --fail --silent --show-error -o "%KURTMP%\python.zip" "https://www.nuget.org/api/v2/package/python/%PYVER%"
if errorlevel 1 goto fail
tar.exe -xf "%KURTMP%\python.zip" -C "%KURTMP%" tools
if errorlevel 1 goto fail
robocopy "%KURTMP%\tools" "%~dp0python" /E /MOVE /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto fail
rmdir /s /q "%KURTMP%" 2>nul
if not exist "%PYTHON%" goto fail
goto python_ready
:have_python
echo [1/3] Python zaten var, indirilmedi.
:python_ready

echo [2/3] pip hazirlaniyor...
"%PYTHON%" -m ensurepip --upgrade >nul
if errorlevel 1 goto fail
rem MAVSDK needs the MSVC C++ runtime next to python.exe
if not exist "%~dp0python\msvcp140.dll" if exist "%SystemRoot%\System32\msvcp140.dll" copy /y "%SystemRoot%\System32\msvcp140.dll" "%~dp0python\" >nul
if not exist "%~dp0python\msvcp140.dll" echo UYARI: msvcp140.dll bulunamadi; MAVSDK icin "Microsoft Visual C++ Redistributable" kurun.

echo [3/3] SITL dosyalari ve Python paketleri kuruluyor (birkac dakika surebilir)...
"%PYTHON%" "%~dp0araclar\guncelle.py"
if errorlevel 1 goto fail
echo.
echo Kurulum tamam. "Simulasyonu Baslat.bat" ile baslayabilirsiniz.
pause
exit /b 0

:fail
echo.
echo HATA: kurulum tamamlanamadi. Internet baglantisini kontrol edip Kur.bat dosyasini yeniden calistirin.
pause
exit /b 1
