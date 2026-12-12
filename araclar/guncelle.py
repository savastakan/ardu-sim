"""
    Bilesen guncelleyici: ArduPilot SITL dosyalari + Python paketleri (MAVProxy dahil).

    "Guncelle.bat" ile calistirilir. Her bileseni denetler, yalnizca yeni surumu
    olanlari gunceller, sonra calistigini sinar. Sinama basarisiz olursa eski
    surume geri doner (yedekler "yedek" klasorunde tutulur).

    Secenekler:
        --kontrol      yalnizca denetle, hicbir seyi degistirme
        --zorla-sitl   SITL dosyalarini surum ayni olsa da yeniden indir
"""

import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

# ---------------- AYARLAR ----------------

# SITL kanali: "CopterStable", "Beta" ya da "" (gunluk gelistirme surumu)
SITL_CHANNEL = "CopterStable"
SITL_BASE_URL = "https://firmware.ardupilot.org/Tools/MissionPlanner/sitl/"

# guncellenecek Python paketleri; ust sinirlar, API'si degisen yeni ana surumlerin
# ornek betikleri bozmasini onler (mavsdk 3 -> 4 gecisinde oldugu gibi)
PACKAGES = [
    "pip",
    "MAVProxy",
    "pymavlink<3",
    "mavsdk>=4,<5",
    "dronekit",
    "future",
    "geopy",
    "wxPython",
    "prompt_toolkit",
    "Pillow",
    "requests",
]

# -----------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON = sys.executable
BACKUP = os.path.join(ROOT, "yedek")
ENV = dict(os.environ, PYTHONNOUSERSITE="1", PYTHONIOENCODING="utf-8")


def say(*parts):
    print(*parts, flush=True)


# ---------------- genel yardimcilar ----------------

def folder_processes():
    """bu klasorden calisan (ve dosyalari kilitleyen) diger surecleri dondurur"""
    root = (ROOT.rstrip("\\") + "\\").replace("'", "''")
    command = (
        "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne %d -and $_.ExecutablePath "
        "-and $_.ExecutablePath.StartsWith('%s', 'OrdinalIgnoreCase') } | "
        "ForEach-Object { $_.Name }" % (os.getpid(), root)
    )
    result = subprocess.run(["powershell", "-NoProfile", "-Command", command],
                            capture_output=True, text=True)
    return sorted(set(line.strip() for line in result.stdout.splitlines() if line.strip()))


def http_get(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "ardu-sim-updater"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def download(url, path, timeout=60):
    """dosyayi indirir; boyut sunucunun bildirdigiyle uyusmazsa hata verir"""
    request = urllib.request.Request(url, headers={"User-Agent": "ardu-sim-updater"})
    with urllib.request.urlopen(request, timeout=timeout) as response, open(path, "wb") as file:
        expected = response.headers.get("Content-Length")
        shutil.copyfileobj(response, file)
    size = os.path.getsize(path)
    if expected is not None and size != int(expected):
        raise IOError("%s eksik indi (%d / %s bayt)" % (os.path.basename(path), size, expected))


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as file:
        return file.read()


# ---------------- 1) ArduPilot SITL ----------------

def commit_of(git_text):
    match = re.search(r"commit\s+([0-9a-f]{40})", git_text)
    return match.group(1) if match else None


def title_of(git_text):
    lines = [line.strip() for line in git_text.splitlines() if line.strip()]
    return lines[-1] if lines else "?"


def sitl_smoke_test():
    """yeni ArduCopter.exe calisiyor mu?"""
    try:
        result = subprocess.run([os.path.join(ROOT, "ArduCopter.exe"), "--help"], cwd=ROOT,
                                capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and "Options" in result.stdout + result.stderr


def update_sitl(check_only, force):
    say("\n[1/2] ArduPilot SITL  (kanal: %s)" % (SITL_CHANNEL or "gelistirme"))
    url = SITL_BASE_URL + (SITL_CHANNEL + "/" if SITL_CHANNEL else "")
    local_git = read_text(os.path.join(ROOT, "git.txt")) if os.path.exists(os.path.join(ROOT, "git.txt")) else ""
    local_commit = commit_of(local_git)
    try:
        remote_git = http_get(url + "git.txt").decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as error:
        say("      Denetlenemedi, sunucuya ulasilamadi:", error)
        return "denetlenemedi"
    remote_commit = commit_of(remote_git)
    if remote_commit is None:
        say("      Denetlenemedi, sunucudaki git.txt okunamadi")
        return "denetlenemedi"

    say("      Kurulu : %s  (%s)" % ((local_commit or "?")[:8], title_of(local_git)))
    say("      Sunucu : %s  (%s)" % (remote_commit[:8], title_of(remote_git)))
    if remote_commit == local_commit and not force:
        say("      Guncel.")
        return "guncel"
    if check_only:
        say("      Guncelleme VAR (--kontrol: indirilmedi).")
        return "guncelleme var"

    # sunucudaki dosya listesi
    listing = http_get(url).decode("utf-8", "replace")
    names = set()
    for href in re.findall(r'href="([^"?]+)"', listing):
        name = urllib.parse.unquote(href.rstrip("/").split("/")[-1])
        if re.fullmatch(r"[\w.+-]+\.(elf|dll|txt)", name):
            names.add(name)
    if "ArduCopter.elf" not in names or "git.txt" not in names:
        say("      HATA: sunucudaki dosya listesi beklenen gibi degil, guncelleme yapilmadi")
        return "HATA"

    # once hepsini gecici klasore indir ve dogrula
    staging = os.path.join(BACKUP, "_indirilen")
    shutil.rmtree(staging, ignore_errors=True)
    os.makedirs(staging)
    try:
        for index, name in enumerate(sorted(names), 1):
            say("      indiriliyor %2d/%d  %s" % (index, len(names), name))
            path = os.path.join(staging, name)
            download(url + urllib.parse.quote(name), path)
            if name.endswith((".elf", ".dll")):
                with open(path, "rb") as file:
                    if file.read(2) != b"MZ":
                        raise IOError(name + " gecerli bir program dosyasi degil")
        if commit_of(read_text(os.path.join(staging, "git.txt"))) != remote_commit:
            raise IOError("sunucu indirme sirasinda degisti, daha sonra yeniden deneyin")
    except (urllib.error.URLError, OSError) as error:
        say("      HATA: indirme basarisiz, kurulu surume dokunulmadi:", error)
        shutil.rmtree(staging, ignore_errors=True)
        return "HATA"

    # eski dosyalari yedekle (yalnizca bir onceki surum saklanir)
    for old in os.listdir(BACKUP):
        if old.startswith("sitl-"):
            shutil.rmtree(os.path.join(BACKUP, old), ignore_errors=True)
    backup = os.path.join(BACKUP, "sitl-" + (local_commit or "bilinmiyor")[:8])
    os.makedirs(backup, exist_ok=True)
    targets = sorted(names | {"ArduCopter.exe"})
    for name in targets:
        if os.path.exists(os.path.join(ROOT, name)):
            shutil.copy2(os.path.join(ROOT, name), os.path.join(backup, name))

    def restore():
        for name in os.listdir(backup):
            shutil.copy2(os.path.join(backup, name), os.path.join(ROOT, name))

    # yeni dosyalari yerlestir
    try:
        for name in sorted(names):
            shutil.copy2(os.path.join(staging, name), os.path.join(ROOT, name))
        shutil.copy2(os.path.join(ROOT, "ArduCopter.elf"), os.path.join(ROOT, "ArduCopter.exe"))
    except OSError as error:
        say("      HATA: dosyalar yerlestirilemedi, eski surume donuluyor:", error)
        restore()
        return "HATA"
    shutil.rmtree(staging, ignore_errors=True)

    if not sitl_smoke_test():
        say("      HATA: yeni ArduCopter.exe calismadi, eski surume donuluyor")
        restore()
        return "HATA (eski surume donuldu)"
    say("      Guncellendi: %s -> %s   (eski surum: %s)" % ((local_commit or "?")[:8], remote_commit[:8], backup))
    return "guncellendi"


# ---------------- 2) Python paketleri ----------------

def pip(*arguments):
    return subprocess.run([PYTHON, "-m", "pip", "--disable-pip-version-check", *arguments],
                          env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace")


def installed_versions():
    result = pip("list", "--format=json")
    return {item["name"].lower().replace("_", "-"): item["version"] for item in json.loads(result.stdout)}


def patch_dronekit():
    """DroneKit 2.9.2, Python 3.10+ ile acilmaz; tek satirlik duzeltmeyi (yeniden) uygular"""
    path = os.path.join(os.path.dirname(PYTHON), "Lib", "site-packages", "dronekit", "__init__.py")
    if not os.path.exists(path):
        return
    text = read_text(path)
    if "collections.MutableMapping" not in text:
        return
    text = text.replace("collections.MutableMapping", "collections.abc.MutableMapping")
    if "import collections.abc" not in text:
        text = text.replace("import collections\n", "import collections\nimport collections.abc\n", 1)
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    say("      DroneKit duzeltmesi yeniden uygulandi")


def packages_smoke_test():
    """paketler aciliyor ve MAVProxy calisiyor mu?"""
    imports = subprocess.run(
        [PYTHON, "-c", "import pymavlink.mavutil, dronekit, mavsdk, mavsdk.asyncio, MAVProxy, wx, prompt_toolkit"],
        env=ENV, capture_output=True, text=True)
    if imports.returncode != 0:
        say(imports.stderr.strip().splitlines()[-1] if imports.stderr.strip() else "import hatasi")
        return False
    mavproxy = subprocess.run(
        [PYTHON, os.path.join(os.path.dirname(PYTHON), "Scripts", "mavproxy.py"), "--version"],
        env=ENV, capture_output=True, text=True)
    return mavproxy.returncode == 0 and "MAVProxy Version" in mavproxy.stdout + mavproxy.stderr


def update_packages(check_only):
    say("\n[2/2] Python paketleri  (MAVProxy, pymavlink, mavsdk, dronekit ...)")
    before = installed_versions()

    # pip'e ne yapacagini sor (hicbir sey kurmadan)
    plan = pip("install", "--dry-run", "--quiet", "--upgrade", "--report", "-", *PACKAGES)
    if plan.returncode != 0:
        say("      Denetlenemedi (internet baglantisi?):")
        say("      " + (plan.stderr.strip().splitlines() or ["bilinmeyen hata"])[-1])
        return "denetlenemedi"
    try:
        report = json.loads(plan.stdout[plan.stdout.index("{"):])
    except ValueError:
        say("      Denetlenemedi, pip'in yaniti okunamadi")
        return "denetlenemedi"
    changes = []
    for item in report.get("install", []):
        name, version = item["metadata"]["name"], item["metadata"]["version"]
        changes.append((name, before.get(name.lower().replace("_", "-"), "-"), version))

    for name in ("mavproxy", "pymavlink", "mavsdk", "dronekit"):
        say("      %-10s %s" % (name, before.get(name, "kurulu degil")))
    if not changes:
        say("      Guncel.")
        return "guncel"
    say("      Guncelleme VAR:")
    for name, old, new in changes:
        say("        %-22s %s -> %s" % (name, old, new))
    if check_only:
        say("      (--kontrol: kurulmadi)")
        return "guncelleme var"

    # geri donus icin mevcut surumleri kaydet
    os.makedirs(BACKUP, exist_ok=True)
    freeze_path = os.path.join(BACKUP, "paketler-onceki.txt")
    with open(freeze_path, "w", encoding="utf-8") as file:
        file.write(pip("freeze").stdout)

    say("      kuruluyor...")
    upgrade = pip("install", "--upgrade", "--no-warn-script-location", *PACKAGES)
    patch_dronekit()
    healthy = upgrade.returncode == 0 and pip("check").returncode == 0 and packages_smoke_test()
    if healthy:
        say("      Guncellendi.")
        return "guncellendi"

    say("      HATA: guncelleme sonrasi sinama basarisiz, onceki surumlere donuluyor")
    if upgrade.returncode != 0:
        say("      " + (upgrade.stderr.strip().splitlines() or ["pip hatasi"])[-1])
    pip("install", "--no-warn-script-location", "-r", freeze_path)
    patch_dronekit()
    if packages_smoke_test():
        return "HATA (onceki surumlere donuldu)"
    return "HATA (geri donus de basarisiz; %s dosyasina bakin)" % freeze_path


# ---------------- ana akis ----------------

def main():
    check_only = "--kontrol" in sys.argv
    force_sitl = "--zorla-sitl" in sys.argv
    say("Bilesen guncelleyici   klasor:", ROOT)
    say("Python %s (yorumlayicinin kendisi guncellenmez)" % sys.version.split()[0])

    if not check_only:
        busy = folder_processes()
        if busy:
            say("\nBu klasorden calisan programlar var:", ", ".join(busy))
            say("Once simulasyonu ve acik betikleri kapatin, sonra yeniden calistirin.")
            return 2

    os.makedirs(BACKUP, exist_ok=True)
    results = [
        ("ArduPilot SITL", update_sitl(check_only, force_sitl)),
        ("Python paketleri", update_packages(check_only)),
    ]

    say("\n===== OZET =====")
    for name, result in results:
        say("  %-18s %s" % (name, result))
    return 1 if any(result.startswith("HATA") for _, result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
