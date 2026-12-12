@echo off
rem Opens FlightGear as a 3D viewer for the running simulation.
rem The flight physics stay in ArduCopter SITL; FlightGear only draws the vehicle,
rem so a slow picture never slows the simulation down.
rem   SITL -> UDP 127.0.0.1:5503  (--enable-fgview in "Simulasyonu Baslat.bat")
rem Optional argument: UDP port (default 5503; SITL instance -I1 sends to 5513).
rem Extra fgfs options can be passed in the FG_EXTRA environment variable.
rem Portable: the vehicle model is in the "flightgear" folder next to this file.
rem FlightGear itself is installed separately: https://www.flightgear.org
setlocal
title FlightGear goruntusu
set "PORT=%~1"
if not defined PORT set "PORT=5503"

set "FGFS="
for /d %%D in ("%ProgramFiles%\FlightGear*") do if exist "%%D\bin\fgfs.exe" set "FGFS=%%D\bin\fgfs.exe"
if not defined FGFS goto no_fg
set "MODELS=%~dp0flightgear"
if not exist "%MODELS%\arducopter\arducopter-set.xml" goto no_model

echo FlightGear aciliyor: %FGFS%
echo Ilk acilista arazi verisi indigi icin goruntunun gelmesi birkac dakika surebilir.
start "FlightGear" "%FGFS%" ^
  --native-fdm=socket,in,10,,%PORT%,udp ^
  --fdm=external ^
  --aircraft=arducopter ^
  "--fg-aircraft=%MODELS%" ^
  --lat=-35.363262 --lon=149.165237 ^
  --enable-terrasync ^
  --geometry=800x600 ^
  --disable-fullscreen ^
  --timeofday=noon ^
  --disable-sound ^
  --disable-ai-models ^
  --disable-ai-traffic ^
  --disable-real-weather-fetch ^
  --disable-clouds ^
  --disable-clouds3d ^
  --disable-random-objects ^
  --disable-hud-3d ^
  --wind=0@0 ^
  --prop:/sim/frame-rate-throttle-hz=30 ^
  --prop:/sim/current-view/view-number=1 %FG_EXTRA%
timeout /t 3 >nul
exit /b 0

:no_fg
echo FlightGear bulunamadi ("%ProgramFiles%\FlightGear ...").
echo https://www.flightgear.org adresinden kurun, bir kez acip veri dosyalarini indirin.
pause
exit /b 1

:no_model
echo Arac modeli bulunamadi: "%MODELS%\arducopter"
pause
exit /b 1
