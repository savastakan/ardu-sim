"""
    DroneKit ile araci kontrol etme ornegi (ArduCopter SITL).

    Once simulasyonu baslatin ("SITL + MAVProxy Baslat" kisayolu), sonra:
        python dronekit_ornek.py
"""

import time
from dronekit import connect, VehicleMode, LocationGlobalRelative

# SITL, betikler icin telemetriyi dogrudan bu porta gonderir (SERIAL1)
vehicle = connect("udpin:127.0.0.1:14560", wait_ready=True, timeout=60)
print("Araca baglanildi. Mod:", vehicle.mode.name, "| Batarya:", vehicle.battery.level, "%")

# EKF konum bulana kadar bekle
while not vehicle.is_armable:
    print("Arac henuz arm edilemez, bekleniyor...")
    time.sleep(2)

# GUIDED moda gec ve arm et
vehicle.mode = VehicleMode("GUIDED")
vehicle.armed = True
while not vehicle.armed:
    print("Arm bekleniyor...")
    time.sleep(1)
print("Arac arm edildi")

# 10 metreye kalk
TARGET_ALTITUDE = 10
vehicle.simple_takeoff(TARGET_ALTITUDE)
while vehicle.location.global_relative_frame.alt < TARGET_ALTITUDE - 1:
    print("Irtifa:", round(vehicle.location.global_relative_frame.alt, 1), "m")
    time.sleep(1)
print("Irtifaya ulasildi")

# kalkis noktasinin yaklasik 20 m kuzeyine git (1 derece enlem ~ 111 km)
home = vehicle.location.global_relative_frame
target = LocationGlobalRelative(home.lat + 20 / 111320.0, home.lon, TARGET_ALTITUDE)
vehicle.simple_goto(target)
print("Hedefe gidiliyor...")
time.sleep(15)

# in ve motorlar durana kadar bekle
vehicle.mode = VehicleMode("LAND")
while vehicle.armed:
    print("Iniyor, irtifa:", round(vehicle.location.global_relative_frame.alt, 1), "m")
    time.sleep(2)
print("Arac indi, motorlar durdu")

vehicle.close()
