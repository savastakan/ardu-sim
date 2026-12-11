@echo off
rem Checks every component (ArduPilot SITL files, MAVProxy and the other Python packages)
rem and updates the ones that have a newer version. Close the simulation first.
rem   Guncelle.bat --kontrol     only check, change nothing
rem Portable: everything is resolved relative to this file's folder.
title Guncelle
if exist "%~dp0python\python.exe" goto installed
echo Python bulunamadi. Once Kur.bat dosyasini calistirin.
pause
exit /b 1
:installed
set PYTHONNOUSERSITE=1
"%~dp0python\python.exe" "%~dp0araclar\guncelle.py" %*
echo.
pause
