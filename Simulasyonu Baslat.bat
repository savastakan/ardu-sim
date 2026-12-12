@echo off
rem Starts the vehicle (ArduCopter SITL) and then the proxy (MAVProxy), each in its own window.
rem   scripts        -> udpin:127.0.0.1:14560  (direct link from SITL, SERIAL1)
rem   ground station -> 127.0.0.1:14550        (MAVProxy output)
rem   3D view        -> 127.0.0.1:5503         (--enable-fgview; open "FlightGear Goruntusu.bat")
rem Portable: everything is resolved relative to this file's folder.
rem Optional argument "sade": MAVProxy starts without its Console and Map windows
rem   (used by "Simulasyonu Baslat - Konsolsuz Haritasiz.bat").
setlocal
set "MAVPROXY_UI=--console --map"
if /i "%~1"=="sade" set "MAVPROXY_UI="
title SITL + MAVProxy baslatici
cd /d "%~dp0"

rem MAVProxy runs from the Python bundled in this folder (installed with pip, so Guncelle.bat can update it)
set "PYTHON=%~dp0python\python.exe"
set PYTHONNOUSERSITE=1
if not exist "%PYTHON%" goto not_installed
if not exist "%~dp0ArduCopter.exe" goto not_installed
goto installed
:not_installed
echo Kurulum eksik. Once Kur.bat dosyasini calistirin.
pause
exit /b 1
:installed

rem ---- 1) vehicle: ArduCopter SITL ----
tasklist /fi "imagename eq ArduCopter.exe" 2>nul | find /i "ArduCopter.exe" >nul
if not errorlevel 1 goto sitl_running
echo [1/2] Arac baslatiliyor: ArduCopter SITL
start "ArduCopter SITL" cmd /k ""%~dp0ArduCopter.exe" -w --model + --speedup 1 --defaults parameters/copter.parm -I0 --serial1 udpclient:127.0.0.1:14560 --enable-fgview"
goto sitl_done
:sitl_running
echo [1/2] ArduCopter SITL zaten calisiyor, yeniden baslatilmadi.
:sitl_done

rem ---- 2) proxy: MAVProxy ----
powershell -NoProfile -Command "if (Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'mavproxy.exe' -or ($_.Name -eq 'python.exe' -and $_.CommandLine -like '*mavproxy.py*') }) { exit 0 } else { exit 1 }"
if not errorlevel 1 goto proxy_running

rem MAVProxy must connect only after SITL listens on TCP 5760
echo       SITL'in TCP 5760 portunu acmasi bekleniyor...
powershell -NoProfile -Command "$t=(Get-Date).AddSeconds(60); while((Get-Date) -lt $t){ if(Get-NetTCPConnection -LocalPort 5760 -State Listen -ErrorAction SilentlyContinue){exit 0}; Start-Sleep -Milliseconds 500 }; exit 1"
if errorlevel 1 goto sitl_failed

echo [2/2] Proxy baslatiliyor: MAVProxy
rem interactive: type commands (mode guided, arm throttle, takeoff 10 ...) in the MAVProxy window
start "MAVProxy" cmd /k ""%PYTHON%" "%~dp0python\Scripts\mavproxy.py" --master tcp:127.0.0.1:5760 --out 127.0.0.1:14550 %MAVPROXY_UI%"
goto done
:proxy_running
echo [2/2] MAVProxy zaten calisiyor, yeniden baslatilmadi.
goto done

:sitl_failed
echo.
echo HATA: SITL 60 saniye icinde TCP 5760 portunu acmadi.
echo "ArduCopter SITL" penceresindeki mesaja bakin.
pause
exit /b 1

:done
echo.
echo Hazir. Betikler: udpin:127.0.0.1:14560   Yer istasyonu: 127.0.0.1:14550
timeout /t 4 >nul
exit /b 0
