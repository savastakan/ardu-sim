# ardu-sim

A drone software development environment for Windows built on ArduCopter SITL, MAVProxy and Python.
It starts the simulation with one click and includes tested example scripts for controlling the
vehicle from Python (pymavlink, DroneKit, MAVSDK). Everything lives inside this folder: there is no
need to install Python or MAVProxy on the computer.

Requirements: 64-bit Windows 10/11 and an internet connection (for setup and updates).

## Setup

1. Download the repository (`Code > Download ZIP` or `git clone`).
2. Double-click `Kur.bat`. It downloads Python into the `python` folder and installs the Python
   packages and the ArduPilot SITL files. This takes about 1 GB of disk space and a few minutes.

After setup the folder is portable: copied to another computer, it works without being set up again.

## Usage

| File | What it does |
|---|---|
| `Simulasyonu Baslat.bat` | Starts the simulation: opens ArduCopter SITL, the MAVProxy command prompt, and the Console and Map windows |
| `Simulasyonu Baslat - Konsolsuz Haritasiz.bat` | The same without the Console and Map windows: only ArduCopter SITL and the MAVProxy command prompt open |
| `FlightGear Goruntusu.bat` | Shows the running simulation in 3D in FlightGear (FlightGear must be installed separately) |
| `Betik Konsolu.bat` | Opens a command prompt in the `scripts` folder where `python` is the Python in this folder |
| `Guncelle.bat` | Checks the SITL files and Python packages and installs any newer versions |

### Flying the vehicle from Python

Start the simulation, then in the `Betik Konsolu.bat` window:

```
python kontrol.py           (pymavlink)
python dronekit_ornek.py    (DroneKit)
python mavsdk_ornek.py      (MAVSDK)
```

Write your own scripts in the `scripts` folder. The `set_mode`, `arm`, `takeoff`, `goto` and `land`
functions in `kontrol.py` are enough to get started.

| Library | Connection address |
|---|---|
| pymavlink, DroneKit | `udpin:127.0.0.1:14560` |
| MAVSDK | `udpin://127.0.0.1:14560` |

Only one script can run at a time (they all use port 14560).

In a code editor (Zed, VS Code, etc.), open either the `scripts` folder or this whole folder. The
`pyrightconfig.json` files point Pyright/basedpyright-based language servers at the Python in this
folder, so the `dronekit`, `pymavlink` and `mavsdk` imports are recognised and autocompletion works.
To run the scripts, still use `Betik Konsolu.bat`.

### MAVProxy command prompt

Type into the window titled "MAVProxy":

```
mode guided
arm throttle
takeoff 10
mode land
```

### 3D view (FlightGear)

Optional. Install [FlightGear](https://www.flightgear.org), open it once and let it download its
data files. Then start the simulation and double-click `FlightGear Goruntusu.bat`. ArduCopter SITL
still computes the flight physics and FlightGear only draws the vehicle, so a slow picture does not
affect the simulation or the scripts. On first start the terrain of the current area is downloaded
from the internet. The vehicle model is in the `flightgear/arducopter` folder.

### Ground station (Mission Planner, etc.)

Connect with TCP, `127.0.0.1`, port `5763`. UDP 14550 does not work on the same computer.

## Updating

Close the simulation and any running scripts, then double-click `Guncelle.bat`. If the check after
an update fails, it rolls back to the old version; the previous version is kept in the `yedek`
folder. To check only: `Guncelle.bat --kontrol`. The SITL channel and the package list are at the
top of `araclar/guncelle.py`.

## Good to know

- On first run Windows Firewall may ask for permission; choose "Allow".
- Arming may be refused during the first half minute after start; the vehicle is waiting for its
  position estimate.
- Closing the MAVProxy window also stops ArduCopter SITL; restart the two together.
- Map tiles are downloaded from the internet; without a connection the map is blank.
- Scripts receive the vehicle's telemetry directly from SITL, not through MAVProxy
  (`--serial1 udpclient:127.0.0.1:14560`). On Windows pymavlink binds the UDP output port itself,
  so the commands of a script listening on MAVProxy's `--out` port never reach the vehicle.
- DroneKit 2.9.2 does not start on Python 3.10 and later; setup and update apply the one-line fix
  themselves. If you reinstall DroneKit by hand with pip, run `Guncelle.bat`.
- The MAVSDK 4.x API differs from the older MAVSDK-Python (`System().connect()`); `mavsdk_ornek.py`
  shows the new pattern. With ArduCopter, `modes.set_mode("Guided")` is needed before `arm()`.
- Shortcut (.lnk) files do not move with the folder; on each computer recreate the desktop shortcut
  by right-clicking the `.bat` file and choosing "Send to > Desktop".
- File names, script comments and the messages printed by the launchers are in Turkish.

## License

The files in this repository are licensed under the [GNU GPL v3](LICENSE). The components
downloaded by `Kur.bat` and `Guncelle.bat` (Python, ArduPilot SITL, MAVProxy and the other
packages) are subject to their own licenses.

## Sources

- SITL binaries: <https://firmware.ardupilot.org/Tools/MissionPlanner/sitl/>
- `parameters/copter.parm`: the `Tools/autotest/default_params/copter.parm` file from the ArduPilot
  repository (GPLv3), with `MAV2_*` telemetry rates appended for the script link
- `flightgear/arducopter`: the FlightGear vehicle model from `Tools/autotest/aircraft` in the
  ArduPilot repository (GPLv3)
- [ArduPilot](https://ardupilot.org), [MAVProxy](https://ardupilot.org/mavproxy/),
  [pymavlink](https://github.com/ArduPilot/pymavlink), [DroneKit-Python](https://github.com/dronekit/dronekit-python),
  [MAVSDK](https://mavsdk.mavlink.io)
