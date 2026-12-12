# ardu-sim

Windows'ta ArduCopter SITL + MAVProxy + Python ile drone yazılımı geliştirme ortamı.
Simülasyonu tek tıkla başlatır; aracı Python'dan (pymavlink, DroneKit, MAVSDK) kontrol etmek
için denenmiş örnek betikler içerir. Her şey bu klasörün içinde durur: bilgisayara Python ya da
MAVProxy kurmak gerekmez.

Gereksinim: 64 bit Windows 10/11 ve (kurulum ile güncelleme için) internet.

## Kurulum

1. Depoyu indirin (`Code > Download ZIP` ya da `git clone`).
2. `Kur.bat` dosyasına çift tıklayın. Python'u `python` klasörüne indirir, Python paketlerini
   ve ArduPilot SITL dosyalarını kurar. Yaklaşık 1 GB yer kaplar, birkaç dakika sürer.

Kurulumdan sonra klasör taşınabilirdir: başka bir bilgisayara kopyalanınca yeniden kurmadan çalışır.

## Kullanım

| Dosya | Ne yapar |
|---|---|
| `Simulasyonu Baslat.bat` | ArduCopter SITL, MAVProxy komut satırı, Console ve Map pencerelerini açar |
| `Simulasyonu Baslat - Konsolsuz Haritasiz.bat` | Aynısı, Console ve Map pencereleri olmadan: yalnızca ArduCopter SITL ve MAVProxy komut satırı açılır |
| `FlightGear Goruntusu.bat` | Çalışan simülasyonu FlightGear'da 3 boyutlu gösterir (FlightGear ayrıca kurulmalıdır) |
| `Betik Konsolu.bat` | `scripts` klasöründe, `python` komutu bu klasördeki Python olan bir pencere açar |
| `Guncelle.bat` | SITL dosyalarını ve Python paketlerini denetler, yeni sürümü olanları kurar |

### Aracı Python'dan uçurmak

Simülasyonu başlatın, sonra `Betik Konsolu.bat` penceresinde:

```
python kontrol.py           (pymavlink)
python dronekit_ornek.py    (DroneKit)
python mavsdk_ornek.py      (MAVSDK)
```

Kendi betiklerinizi `scripts` klasörüne yazın. `kontrol.py` içindeki `set_mode`, `arm`, `takeoff`,
`goto`, `land` fonksiyonları başlangıç için yeterlidir.

| Kütüphane | Bağlantı adresi |
|---|---|
| pymavlink, DroneKit | `udpin:127.0.0.1:14560` |
| MAVSDK | `udpin://127.0.0.1:14560` |

Aynı anda yalnızca bir betik çalıştırılabilir (hepsi 14560 portunu kullanır).

Kod düzenleyicide (Zed, VS Code vb.) `scripts` klasörünü ya da bu klasörün tamamını açın.
`pyrightconfig.json` dosyaları Pyright/basedpyright tabanlı dil sunucularını bu klasördeki
Python'a yönlendirir; böylece `dronekit`, `pymavlink` ve `mavsdk` içe aktarmaları tanınır ve
otomatik tamamlama çalışır. Betikleri çalıştırmak için yine `Betik Konsolu.bat` kullanın.

### MAVProxy komut satırı

"MAVProxy" başlıklı pencereye yazılır:

```
mode guided
arm throttle
takeoff 10
mode land
```

### 3 boyutlu görüntü (FlightGear)

İsteğe bağlıdır. [FlightGear](https://www.flightgear.org)'ı kurun ve bir kez açıp veri dosyalarını
indirmesine izin verin. Sonra simülasyonu başlatıp `FlightGear Goruntusu.bat` dosyasına çift
tıklayın. Uçuş fiziğini yine ArduCopter SITL hesaplar, FlightGear yalnızca aracı çizer; görüntü
yavaşlasa da simülasyon ve betikler etkilenmez. İlk açılışta bulunulan bölgenin arazisi internetten
iner. Araç modeli `flightgear/arducopter` klasöründedir.

### Yer istasyonu (Mission Planner vb.)

TCP, `127.0.0.1`, port `5763` ile bağlanın. UDP 14550 aynı bilgisayarda çalışmaz.

## Güncelleme

Simülasyonu ve açık betikleri kapatıp `Guncelle.bat` dosyasına çift tıklayın. Güncelleme sonrası
sınama başarısız olursa eski sürüme döner; bir önceki sürüm `yedek` klasöründe saklanır.
Yalnızca denetlemek için: `Guncelle.bat --kontrol`. SITL kanalı ve paket listesi
`araclar/guncelle.py` dosyasının başındadır.

## Bilinmesi gerekenler

- İlk çalıştırmada Windows Güvenlik Duvarı izin sorabilir; "İzin ver" deyin.
- Açılıştan sonraki ilk yarım dakikada arm reddedilebilir; araç konum kestirimini bekliyordur.
- MAVProxy penceresini kapatınca ArduCopter SITL de durur; ikisini birlikte yeniden başlatın.
- Harita görüntüleri internetten iner; internet yoksa harita boş görünür.
- Betikler aracın telemetrisini MAVProxy üzerinden değil, SITL'den doğrudan alır
  (`--serial1 udpclient:127.0.0.1:14560`). Windows'ta pymavlink UDP çıkış portunu kendisi bağladığı
  için, MAVProxy'nin `--out` portunu dinleyen bir betiğin komutları araca ulaşmaz.
- DroneKit 2.9.2 Python 3.10 ve sonrasında açılmaz; kurulum ve güncelleme tek satırlık düzeltmeyi
  kendisi uygular. DroneKit'i pip ile elle yeniden kurarsanız `Guncelle.bat` çalıştırın.
- MAVSDK 4.x'in API'si eski MAVSDK-Python'dan (`System().connect()`) farklıdır; `mavsdk_ornek.py`
  yeni kalıbı gösterir. ArduCopter'da `arm()` öncesinde `modes.set_mode("Guided")` gerekir.
- Kısayol (.lnk) dosyaları klasörle birlikte taşınmaz; masaüstü kısayolunu her bilgisayarda
  `.bat` dosyasına sağ tıklayıp "Gönder > Masaüstü" ile yeniden oluşturun.

## Lisans

Bu depodaki dosyalar [GNU GPL v3](LICENSE) ile lisanslanmıştır. `Kur.bat` ve `Guncelle.bat`
ile indirilen bileşenler (Python, ArduPilot SITL, MAVProxy ve diğer paketler) kendi
lisanslarına tabidir.

## Kaynaklar

- SITL ikilileri: <https://firmware.ardupilot.org/Tools/MissionPlanner/sitl/>
- `parameters/copter.parm`: ArduPilot deposundaki `Tools/autotest/default_params/copter.parm`
  dosyası (GPLv3), sonuna betik bağlantısı için `MAV2_*` telemetri hızları eklenmiştir
- [ArduPilot](https://ardupilot.org), [MAVProxy](https://ardupilot.org/mavproxy/),
  [pymavlink](https://github.com/ArduPilot/pymavlink), [DroneKit-Python](https://github.com/dronekit/dronekit-python),
  [MAVSDK](https://mavsdk.mavlink.io)
