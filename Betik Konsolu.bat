@echo off
rem Opens a command prompt in the scripts folder where "python" is the Python bundled
rem in this folder (pymavlink, dronekit and mavsdk are already installed in it).
rem Portable: everything is resolved relative to this file's folder.
title Betik Konsolu
if exist "%~dp0python\python.exe" goto installed
echo Python bulunamadi. Once Kur.bat dosyasini calistirin.
pause
exit /b 1
:installed
set "PATH=%~dp0python;%PATH%"
set PYTHONNOUSERSITE=1
cd /d "%~dp0scripts"
echo Bu pencerede "python" klasordeki Python'dur. Ornek:  python kontrol.py
echo Paket eklemek icin:  python -m pip install paket_adi
echo.
cmd /k
