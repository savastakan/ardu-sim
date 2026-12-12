import dronekit

print("Trying to connect the vehicle...")
vehicle = dronekit.connect("udpin:127.0.0.1:14560", wait_ready=True)
print("Connected to the vehicle")
vehicle.close()
