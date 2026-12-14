import os
from datetime import datetime

ZAYIF_SIFRELER = {"admin", "1234", "12345", "123456", "0000", "password", "sifre"}


def zayif_mi(sifre):
    return (len(sifre) < 8 or sifre.lower() in ZAYIF_SIFRELER
            or sifre.isdigit() or sifre.isalpha())


# ---------- 1) CİHAZ SINIFLARI ----------
class AkilliCihaz:
    def __init__(self, ad, tur, sifre, surum, guncel_surum, ag="ana_ag"):
        self.ad = ad
        self.tur = tur
        self.sifre = sifre
        self.surum = surum
        self.guncel_surum = guncel_surum
        self.ag = ag


class Isik(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="iot_ag"):
        super().__init__(ad, "Işık", sifre, surum, guncel, ag)
        self.acik = False
        self.parlaklik = 100

    def ac(self):
        self.acik = True
        print(f"💡 {self.ad} açıldı (parlaklık %{self.parlaklik})")

    def kapat(self):
        self.acik = False
        print(f"🌑 {self.ad} kapatıldı")

    def parlaklik_ayarla(self, deger):
        self.parlaklik = max(0, min(100, deger))
        print(f"💡 {self.ad} parlaklığı %{self.parlaklik}")


class Termostat(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="iot_ag"):
        super().__init__(ad, "Termostat", sifre, surum, guncel, ag)
        self.mevcut = 21
        self.hedef = 21

    def ayarla(self, derece):
        if not 10 <= derece <= 35:
            print("⚠️  Sıcaklık 10-35 °C arasında olmalı.")
            return
        self.hedef = derece
        if derece > self.mevcut:
            print(f"🔥 Isıtılıyor: {self.mevcut}°C → {derece}°C")
        elif derece < self.mevcut:
            print(f"❄️  Soğutuluyor: {self.mevcut}°C → {derece}°C")
        else:
            print("Sıcaklık zaten istenen değerde.")
        self.mevcut = derece


class Perde(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="iot_ag"):
        super().__init__(ad, "Perde", sifre, surum, guncel, ag)
        self.aciklik = 0  # 0 = kapalı, 100 = tamamen açık

    def ayarla(self, yuzde):
        self.aciklik = max(0, min(100, yuzde))
        print(f"🪟 {self.ad} %{self.aciklik} açık")


class Priz(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="ana_ag"):
        super().__init__(ad, "Priz", sifre, surum, guncel, ag)
        self.elektrik_var = True

    def degistir(self):
        self.elektrik_var = not self.elektrik_var
        durum = "AÇIK ⚡" if self.elektrik_var else "KAPALI (elektrik kesildi)"
        print(f"{self.ad}: {durum}")


class Sensor(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="iot_ag"):
        super().__init__(ad, "Sensör", sifre, surum, guncel, ag)
        self.tetiklendi = False


class Kamera(AkilliCihaz):
    def __init__(self, ad, sifre, surum, guncel, ag="iot_ag"):
        super().__init__(ad, "Kamera", sifre, surum, guncel, ag)
        self.kayitlar = []

    def foto_cek(self, neden):
        # Simülasyon: gerçek fotoğraf yerine kayitlar klasörüne bir kayıt dosyası yazılır
        zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("kayitlar", exist_ok=True)
        yol = os.path.join("kayitlar", f"foto_{zaman}_{len(self.kayitlar) + 1}.txt")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f"Kamera: {self.ad}\nZaman: {zaman}\nNeden: {neden}\n")
        self.kayitlar.append(yol)
        print(f"📸 {self.ad} fotoğraf çekti → {yol}")

    def canli_baglan(self, girilen_sifre):
        if girilen_sifre == self.sifre:
            print(f"🎥 {self.ad} canlı yayına bağlanıldı.")
        else:
            print("❌ Kamera şifresi yanlış, bağlantı reddedildi.")
            self.foto_cek("Kamera paneline yetkisiz erişim denemesi")


# ---------- 2) KAPI KİLİDİ ----------
class KapiKilidi:
    def __init__(self, sifre, kamera, max_deneme=3):
        self.sifre = sifre
        self.kamera = kamera
        self.max_deneme = max_deneme
        self.yanlis = 0
        self.sistem_kilitli = True

    def sifre_gir(self, giris):
        if giris == self.sifre:
            self.yanlis = 0
            self.sistem_kilitli = False
            print("🔓 Doğru şifre. Sistem açıldı.")
            return True
        self.yanlis += 1
        print(f"🚨 UYARI: Yanlış kapı şifresi! (Deneme {self.yanlis})")
        if self.kamera:
            self.kamera.foto_cek(f"Yanlış kapı şifresi, deneme #{self.yanlis}")
        if self.yanlis >= self.max_deneme and not self.sistem_kilitli:
            self.sistem_kilitli = True
        if self.yanlis >= self.max_deneme:
            print("🔒 SİSTEM KİLİTLENDİ! Doğru şifre girilene kadar hiçbir cihaz kullanılamaz.")
        return False

    def kilitle(self):
        self.sistem_kilitli = True
        print("🔒 Sistem kilitlendi.")


# ---------- 3) EV ----------
class Ev:
    def __init__(self, ad, kapi_sifresi):
        self.ad = ad
        self.cihazlar = []
        self.kapi_sifresi = kapi_sifresi
        self.kilit = None

    def cihaz_ekle(self, cihaz):
        self.cihazlar.append(cihaz)
        if isinstance(cihaz, Kamera) and self.kilit is None:
            self.kilit = KapiKilidi(self.kapi_sifresi, cihaz)

    def cihazlar_turu(self, sinif):
        return [c for c in self.cihazlar if isinstance(c, sinif)]


# ---------- 4) GÜVENLİK KONTROLÜ ----------
class GuvenlikKontrol:
    def cihaz_kontrol_et(self, cihaz):
        sorunlar = []
        if zayif_mi(cihaz.sifre):
            sorunlar.append("Çok zayıf şifre kullanılıyor!")
        if cihaz.surum != cihaz.guncel_surum:
            sorunlar.append(f"Yazılım eski ({cihaz.surum}), güncel: {cihaz.guncel_surum}")
        if cihaz.ag != "iot_ag":
            sorunlar.append("Cihaz ana ağda, ayrı IoT ağına alınmalı.")
        return sorunlar

    def ev_tara(self, ev):
        print(f"\n=== {ev.ad} Güvenlik Raporu ===")
        riskli = 0
        for cihaz in ev.cihazlar:
            sorunlar = self.cihaz_kontrol_et(cihaz)
            if sorunlar:
                riskli += 1
                print(f"\n⚠️  {cihaz.ad} ({cihaz.tur}) → RİSKLİ")
                for s in sorunlar:
                    print(f"   - {s}")
            else:
                print(f"\n✅ {cihaz.ad} ({cihaz.tur}) → Güvenli")
        print(f"\nToplam {len(ev.cihazlar)} cihazdan {riskli} tanesi riskli.")


# ---------- 5) MENÜ ----------

def cihaz_sec(liste):
    if not liste:
        print("Bu türde cihaz yok.")
        return None
    for i, c in enumerate(liste, 1):
        print(f"  {i}) {c.ad}")
    try:
        return liste[int(input("Seçim: ")) - 1]
    except (ValueError, IndexError):
        print("Geçersiz seçim.")
        return None


def sayi_al(mesaj):
    try:
        return int(input(mesaj))
    except ValueError:
        print("Lütfen sayı gir.")
        return None


def isik_menu(ev):
    isik = cihaz_sec(ev.cihazlar_turu(Isik))
    if not isik:
        return
    s = input("1) Aç  2) Kapat  3) Parlaklık: ")
    if s == "1":
        isik.ac()
    elif s == "2":
        isik.kapat()
    elif s == "3":
        d = sayi_al("Parlaklık (0-100): ")
        if d is not None:
            isik.parlaklik_ayarla(d)


def isi_menu(ev):
    t = cihaz_sec(ev.cihazlar_turu(Termostat))
    if t:
        print(f"Şu an {t.mevcut}°C")
        d = sayi_al("İstenen sıcaklık: ")
        if d is not None:
            t.ayarla(d)


def perde_menu(ev):
    p = cihaz_sec(ev.cihazlar_turu(Perde))
    if p:
        d = sayi_al("Açıklık yüzdesi (0 kapalı - 100 açık): ")
        if d is not None:
            p.ayarla(d)


def elektrik_menu(ev):
    p = cihaz_sec(ev.cihazlar_turu(Priz))
    if p:
        p.degistir()


def kamera_menu(ev):
    k = cihaz_sec(ev.cihazlar_turu(Kamera))
    if k:
        k.canli_baglan(input("Kamera şifresi: "))


def giris(ev):
    while ev.kilit.sistem_kilitli:
        ev.kilit.sifre_gir(input("\n🚪 Kapı şifresi: "))


def menu(ev):
    kontrol = GuvenlikKontrol()
    giris(ev)
    while True:
        if ev.kilit.sistem_kilitli:
            giris(ev)
        print(f"\n=== {ev.ad} Akıllı Ev Paneli ===")
        print("1) Işıklar\n2) Isı kontrolü\n3) Perdeler\n4) Elektrik/Prizler")
        print("5) Güvenlik kamerası\n6) Güvenlik taraması\n7) Sistemi kilitle\n0) Çıkış")
        s = input("Seçim: ")
        if s == "1": isik_menu(ev)
        elif s == "2": isi_menu(ev)
        elif s == "3": perde_menu(ev)
        elif s == "4": elektrik_menu(ev)
        elif s == "5": kamera_menu(ev)
        elif s == "6": kontrol.ev_tara(ev)
        elif s == "7": ev.kilit.kilitle()
        elif s == "0": break
        else: print("Geçersiz seçim.")


# ---------- 6) ÇALIŞTIR ----------
if __name__ == "__main__":
    ev = Ev("Benim Evim", kapi_sifresi="Kapi!2026Guvenli")
    ev.cihaz_ekle(Kamera("Salon Kamerası", "admin", "1.0", "1.4", "ana_ag"))
    ev.cihaz_ekle(Kamera("Kapı Kamerası", "Kamera#Guclu26", "2.0", "2.0"))
    ev.cihaz_ekle(Isik("Salon Işığı", "Isik#Salon2026", "1.2", "1.2"))
    ev.cihaz_ekle(Isik("Mutfak Işığı", "1234", "0.8", "1.0"))
    ev.cihaz_ekle(Termostat("Salon Termostatı", "Term@Guvenli26", "3.2", "3.2"))
    ev.cihaz_ekle(Perde("Salon Perdesi", "Perde#2026Xy", "1.1", "1.1"))
    ev.cihaz_ekle(Priz("Mutfak Prizi", "1234", "0.9", "1.1", "ana_ag"))
    ev.cihaz_ekle(Sensor("Hareket Sensörü", "Sensor#2026Xy", "2.1", "2.1"))
    ev.cihaz_ekle(Sensor("Kapı Sensörü", "0000", "1.0", "1.3"))
    menu(ev)