"""
    MAVSDK (4.x, asyncio) ile araci kontrol etme ornegi (ArduCopter SITL).

    Once simulasyonu baslatin ("SITL + MAVProxy Baslat" kisayolu), sonra:
        python mavsdk_ornek.py

    Not: mavsdk 4.x'in API'si eski MAVSDK-Python'dan (mavsdk 3.x, "System().connect()") farklidir.
"""

import asyncio
import math

from mavsdk.asyncio import ComponentType, Configuration, Mavsdk
from mavsdk.asyncio.plugins.action import ActionAsync, ActionError
from mavsdk.asyncio.plugins.modes import ModesAsync
from mavsdk.asyncio.plugins.telemetry import TelemetryAsync

TARGET_ALTITUDE = 10    # metre
NORTH_DISTANCE = 20     # metre


async def main():
    config = Configuration.create_with_component_type(ComponentType.GROUND_STATION)
    async with Mavsdk(config) as sdk:

        # SITL, betikler icin telemetriyi dogrudan bu porta gonderir (SERIAL1)
        await sdk.add_any_connection("udpin://127.0.0.1:14560")
        system = await sdk.first_autopilot(timeout_s=30.0)
        if system is None:
            print("Arac bulunamadi. Simulasyon acik mi?")
            return
        print("Araca baglanildi. Sistem:", await system.get_system_id())

        action = ActionAsync(system)
        modes = ModesAsync(system)
        telemetry = TelemetryAsync(system)

        # EKF konum bulana kadar bekle
        while not (await telemetry.health()).is_armable:
            print("Arac henuz arm edilemez, bekleniyor...")
            await asyncio.sleep(2)

        # ArduCopter yalnizca GUIDED modda arm edilip kaldirilabilir;
        # action.arm() modu kendisi degistirmez, bu yuzden once moda gec
        await modes.set_mode("Guided")
        print("Mod: Guided")

        # arm et ve kalk
        await action.set_takeoff_altitude(TARGET_ALTITUDE)
        while True:
            try:
                await action.arm()
                break
            except ActionError as error:
                print("Arm reddedildi, yeniden deneniyor...", error)
                await asyncio.sleep(2)
        print("Arac arm edildi")

        await action.takeoff()
        print("Kalkis:", TARGET_ALTITUDE, "m")
        while True:
            position = await telemetry.position()
            if position.relative_altitude_m >= TARGET_ALTITUDE - 1:
                break
            await asyncio.sleep(1)
        print("Irtifaya ulasildi:", round(position.relative_altitude_m, 1), "m")

        # bulundugu yerin 20 m kuzeyine git (irtifa deniz seviyesine gore verilir)
        target_latitude = position.latitude_deg + NORTH_DISTANCE / 111320.0
        await action.goto_location(target_latitude, position.longitude_deg,
                                   position.absolute_altitude_m, 0)
        print("Hedefe gidiliyor...")
        while True:
            current = await telemetry.position()
            remaining = abs(target_latitude - current.latitude_deg) * 111320.0
            if remaining < 1:
                break
            await asyncio.sleep(1)
        print("Hedefe ulasildi")

        # in ve motorlar durana kadar bekle
        await action.land()
        print("Inis basladi")
        while await telemetry.armed():
            await asyncio.sleep(2)
        print("Arac indi, motorlar durdu")


if __name__ == "__main__":
    asyncio.run(main())
