"""
    Starter script: connect to the SITL vehicle and print its mode and altitude.

    Start the simulation first ("SITL + MAVProxy Baslat" shortcut), then run:
        python ornek.py
"""

import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect

# SITL sends telemetry for scripts directly to this port (SERIAL1)
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")

# wait for a heartbeat
vehicle.wait_heartbeat()
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)
print("Flight mode:", vehicle.flightmode)

# print the relative altitude a few times
for _ in range(5):
    message = vehicle.recv_match(type=dialect.MAVLink_global_position_int_message.msgname,
                                 blocking=True, timeout=5)
    if message is None:
        print("No GLOBAL_POSITION_INT message received")
        break
    print("Relative Altitude", message.relative_alt * 1e-3, "meters")
