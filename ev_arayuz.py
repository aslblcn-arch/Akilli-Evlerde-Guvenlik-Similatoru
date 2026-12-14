import sys
from tkinter import messagebox

import customtkinter as ctk

from Proje import (Ev, Kamera, Isik, Termostat, Perde, Priz, Sensor,
                   GuvenlikKontrol)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0f172a"
KART = "#1e293b"
KART2 = "#334155"
ANA = "#3b82f6"
YESIL = "#22c55e"
KIRMIZI = "#ef4444"
SARI = "#f59e0b"
GRI = "#94a3b8"


def ev_olustur():
    ev = Ev("Benim Evim", kapi_sifresi="Asli.147")
    ev.cihaz_ekle(Kamera("Salon Kamerası", "admin", "1.0", "1.4", "ana_ag"))
    ev.cihaz_ekle(Kamera("Kapı Kamerası", "Kamera#Guclu26", "2.0", "2.0"))
    ev.cihaz_ekle(Isik("Salon Işığı", "Isik#Salon2026", "1.2", "1.2"))
    ev.cihaz_ekle(Isik("Mutfak Işığı", "1234", "0.8", "1.0"))
    ev.cihaz_ekle(Termostat("Salon Termostatı", "Term@Guvenli26", "3.2", "3.2"))
    ev.cihaz_ekle(Perde("Salon Perdesi", "Perde#2026Xy", "1.1", "1.1"))
    ev.cihaz_ekle(Priz("Mutfak Prizi", "1234", "0.9", "1.1", "ana_ag"))
    ev.cihaz_ekle(Sensor("Hareket Sensörü", "Sensor#2026Xy", "2.1", "2.1"))
    ev.cihaz_ekle(Sensor("Kapı Sensörü", "0000", "1.0", "1.3"))
    return ev


class LogYazici:
    """print() çıktılarını olay günlüğüne yönlendirir."""

    def __init__(self, kutu):
        self.kutu = kutu

    def write(self, mesaj):
        if mesaj:
            self.kutu.insert("end", mesaj)
            self.kutu.see("end")

    def flush(self):
        pass


def yazi(boyut=14, kalin=False):
    return ctk.CTkFont(size=boyut, weight="bold" if kalin else "normal")


class Uygulama(ctk.CTk):
    SAYFALAR = [("Genel Bakış", "🏠", "genel"), ("Işıklar", "💡", "isik"),
                ("İklim", "🌡️", "isi"), ("Perdeler", "🪟", "perde"),
                ("Elektrik", "⚡", "elektrik"), ("Kameralar", "📹", "kamera"),
                ("Güvenlik", "🛡️", "guvenlik")]

    def __init__(self):
        super().__init__()
        self.ev = ev_olustur()
        self.title("Akıllı Ev Kontrol Paneli")
        self.geometry("1120x700")
        self.minsize(1000, 640)
        self.configure(fg_color=BG)

        self.giris_frame = ctk.CTkFrame(self, fg_color=BG)
        self.ana_frame = ctk.CTkFrame(self, fg_color=BG)
        self.giris_kur()
        self.ana_kur()
        self.giris_goster()

    # ================= GİRİŞ EKRANI =================
    def giris_kur(self):
        f = self.giris_frame
        kart = ctk.CTkFrame(f, fg_color=KART, corner_radius=20, width=420, height=440)
        kart.place(relx=0.5, rely=0.5, anchor="center")
        kart.pack_propagate(False)

        ctk.CTkLabel(kart, text="🏠", font=yazi(56)).pack(pady=(40, 0))
        ctk.CTkLabel(kart, text="Akıllı Ev", font=yazi(28, True)).pack()
        ctk.CTkLabel(kart, text="Devam etmek için kapı şifresini gir",
                     text_color=GRI).pack(pady=(0, 20))

        self.sifre_kutusu = ctk.CTkEntry(kart, show="•", width=300, height=44,
                                         placeholder_text="Kapı şifresi",
                                         font=yazi(15), justify="center")
        self.sifre_kutusu.pack(pady=8)
        self.sifre_kutusu.bind("<Return>", lambda e: self.giris_yap())

        ctk.CTkButton(kart, text="Giriş Yap", width=300, height=44,
                      font=yazi(15, True), command=self.giris_yap).pack(pady=12)

        self.durum = ctk.CTkLabel(kart, text="", font=yazi(14, True), text_color=KIRMIZI)
        self.durum.pack(pady=6)

    def giris_yap(self):
        kilit = self.ev.kilit
        dogru = kilit.sifre_gir(self.sifre_kutusu.get())
        self.sifre_kutusu.delete(0, "end")
        if dogru:
            self.ana_goster()
            return
        mesaj = (f"Yanlış şifre! Deneme sayısı: {kilit.yanlis}\n"
                 "Güvenlik kamerası fotoğrafını çekti.")
        if kilit.yanlis >= kilit.max_deneme:
            mesaj += "\n\nSİSTEM KİLİTLENDİ! Doğru şifre girilene kadar açılmaz."
            self.durum.configure(text="🔒 SİSTEM KİLİTLİ")
        else:
            self.durum.configure(text=f"⚠️ Yanlış deneme: {kilit.yanlis}")
        messagebox.showwarning("GÜVENLİK UYARISI", mesaj)

    def giris_goster(self):
        self.ana_frame.pack_forget()
        self.giris_frame.pack(fill="both", expand=True)
        self.sifre_kutusu.focus_set()

    def ana_goster(self):
        self.giris_frame.pack_forget()
        self.durum.configure(text="")
        self.ana_frame.pack(fill="both", expand=True)
        self.sayfa_ac("genel")

    def kilitle(self):
        self.ev.kilit.kilitle()
        self.giris_goster()

    # ================= ANA ÇERÇEVE =================
    def ana_kur(self):
        f = self.ana_frame
        f.grid_columnconfigure(1, weight=1)
        f.grid_rowconfigure(0, weight=1)

        # Yan menü
        yan = ctk.CTkFrame(f, width=230, corner_radius=0, fg_color=KART)
        yan.grid(row=0, column=0, rowspan=2, sticky="nsew")
        yan.grid_propagate(False)
        ctk.CTkLabel(yan, text="🏠 Akıllı Ev", font=yazi(22, True)).pack(pady=(28, 4), padx=20, anchor="w")
        ctk.CTkLabel(yan, text=self.ev.ad, text_color=GRI).pack(padx=22, anchor="w", pady=(0, 20))

        self.nav = {}
        for ad, ikon, anahtar in self.SAYFALAR:
            b = ctk.CTkButton(yan, text=f"  {ikon}   {ad}", anchor="w", height=42,
                              corner_radius=10, fg_color="transparent",
                              hover_color=KART2, font=yazi(14),
                              command=lambda k=anahtar: self.sayfa_ac(k))
            b.pack(fill="x", padx=14, pady=3)
            self.nav[anahtar] = b

        ctk.CTkButton(yan, text="🔒  Sistemi Kilitle", height=42, corner_radius=10,
                      fg_color=KIRMIZI, hover_color="#b91c1c", font=yazi(14, True),
                      command=self.kilitle).pack(side="bottom", fill="x", padx=14, pady=20)

        # İçerik alanı
        self.icerik = ctk.CTkFrame(f, fg_color=BG)
        self.icerik.grid(row=0, column=1, sticky="nsew", padx=24, pady=(20, 8))

        # Olay günlüğü
        alt = ctk.CTkFrame(f, fg_color=KART, corner_radius=14)
        alt.grid(row=1, column=1, sticky="ew", padx=24, pady=(0, 18))
        ctk.CTkLabel(alt, text="Olay Günlüğü", font=yazi(13, True),
                     text_color=GRI).pack(anchor="w", padx=16, pady=(8, 0))
        self.log = ctk.CTkTextbox(alt, height=110, fg_color="#0b1220",
                                  font=ctk.CTkFont(family="Consolas", size=12))
        self.log.pack(fill="x", padx=12, pady=(4, 12))
        sys.stdout = LogYazici(self.log)

        # Sayfalar
        self.sayfalar = {}
        for anahtar, kur in [("genel", self.sayfa_genel), ("isik", self.sayfa_isik),
                             ("isi", self.sayfa_isi), ("perde", self.sayfa_perde),
                             ("elektrik", self.sayfa_elektrik), ("kamera", self.sayfa_kamera),
                             ("guvenlik", self.sayfa_guvenlik)]:
            s = ctk.CTkScrollableFrame(self.icerik, fg_color=BG)
            kur(s)
            self.sayfalar[anahtar] = s

    def sayfa_ac(self, anahtar):
        for s in self.sayfalar.values():
            s.pack_forget()
        self.sayfalar[anahtar].pack(fill="both", expand=True)
        for k, b in self.nav.items():
            b.configure(fg_color=ANA if k == anahtar else "transparent")
        if anahtar == "genel":
            self.genel_yenile()

    # ================= YARDIMCILAR =================
    def kart(self, parent):
        k = ctk.CTkFrame(parent, fg_color=KART, corner_radius=14)
        k.pack(fill="x", pady=7)
        return k

    def baslik(self, parent, metin, alt=""):
        ctk.CTkLabel(parent, text=metin, font=yazi(26, True)).pack(anchor="w", pady=(4, 0))
        if alt:
            ctk.CTkLabel(parent, text=alt, text_color=GRI).pack(anchor="w", pady=(0, 10))

    # ================= GENEL BAKIŞ =================
    def sayfa_genel(self, p):
        self.baslik(p, "Genel Bakış", "Evinin anlık durumu")
        izgara = ctk.CTkFrame(p, fg_color=BG)
        izgara.pack(fill="x")
        for i in range(3):
            izgara.grid_columnconfigure(i, weight=1, uniform="a")
        self.istat = {}
        ogeler = [("toplam", "📟", "Toplam Cihaz"), ("isik", "💡", "Açık Işık"),
                  ("isi", "🌡️", "Sıcaklık"), ("elektrik", "⚡", "Elektrik"),
                  ("riskli", "⚠️", "Riskli Cihaz"), ("foto", "📸", "Kaydedilen Fotoğraf")]
        for n, (anahtar, ikon, ad) in enumerate(ogeler):
            k = ctk.CTkFrame(izgara, fg_color=KART, corner_radius=14, height=120)
            k.grid(row=n // 3, column=n % 3, padx=7, pady=7, sticky="nsew")
            ctk.CTkLabel(k, text=f"{ikon}  {ad}", text_color=GRI).pack(anchor="w", padx=18, pady=(16, 0))
            etiket = ctk.CTkLabel(k, text="-", font=yazi(34, True))
            etiket.pack(anchor="w", padx=18, pady=(2, 14))
            self.istat[anahtar] = etiket

    def genel_yenile(self):
        ev = self.ev
        termo = ev.cihazlar_turu(Termostat)
        prizlar = ev.cihazlar_turu(Priz)
        kontrol = GuvenlikKontrol()
        riskli = sum(1 for c in ev.cihazlar if kontrol.cihaz_kontrol_et(c))
        kesik = sum(1 for p in prizlar if not p.elektrik_var)
        self.istat["toplam"].configure(text=str(len(ev.cihazlar)))
        self.istat["isik"].configure(text=str(sum(1 for i in ev.cihazlar_turu(Isik) if i.acik)))
        self.istat["isi"].configure(text=f"{termo[0].mevcut}°C" if termo else "-")
        self.istat["elektrik"].configure(text="Normal" if kesik == 0 else f"{kesik} priz kesik",
                                         text_color=YESIL if kesik == 0 else SARI)
        self.istat["riskli"].configure(text=str(riskli),
                                       text_color=KIRMIZI if riskli else YESIL)
        self.istat["foto"].configure(text=str(sum(len(k.kayitlar) for k in ev.cihazlar_turu(Kamera))))

    # ================= IŞIKLAR =================
    def sayfa_isik(self, p):
        self.baslik(p, "Işıklar", "Aç, kapat ve parlaklığı ayarla")
        for isik in self.ev.cihazlar_turu(Isik):
            self.isik_karti(p, isik)

    def isik_karti(self, p, isik):
        k = self.kart(p)
        k.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(k, text="💡", font=yazi(32)).grid(row=0, column=0, rowspan=2, padx=20, pady=16)
        ctk.CTkLabel(k, text=isik.ad, font=yazi(16, True)).grid(row=0, column=1, sticky="sw")
        deger = ctk.CTkLabel(k, text=f"Parlaklık: %{isik.parlaklik}", text_color=GRI)
        deger.grid(row=1, column=1, sticky="nw")

        sl = ctk.CTkSlider(k, from_=0, to=100, number_of_steps=20, width=220,
                           command=lambda v: deger.configure(text=f"Parlaklık: %{int(v)}"))
        sl.set(isik.parlaklik)
        sl.bind("<ButtonRelease-1>", lambda e: isik.parlaklik_ayarla(int(sl.get())))
        sl.grid(row=0, column=2, rowspan=2, padx=15)

        sw = ctk.CTkSwitch(k, text="", width=50)
        sw.configure(command=lambda: isik.ac() if sw.get() else isik.kapat())
        if isik.acik:
            sw.select()
        sw.grid(row=0, column=3, rowspan=2, padx=(5, 22))

    # ================= İKLİM =================
    def sayfa_isi(self, p):
        self.baslik(p, "İklim Kontrolü", "Evin sıcaklığını istediğin gibi ayarla")
        for t in self.ev.cihazlar_turu(Termostat):
            k = self.kart(p)
            ctk.CTkLabel(k, text=f"🌡️  {t.ad}", font=yazi(16, True)).pack(anchor="w", padx=22, pady=(18, 0))
            buyuk = ctk.CTkLabel(k, text=f"{t.mevcut}°C", font=yazi(64, True))
            buyuk.pack(pady=(6, 0))
            hedef = ctk.CTkLabel(k, text=f"Hedef: {t.hedef}°C", text_color=GRI)
            hedef.pack()
            sl = ctk.CTkSlider(k, from_=10, to=35, number_of_steps=25, width=420,
                               command=lambda v, h=hedef: h.configure(text=f"Hedef: {int(v)}°C"))
            sl.set(t.hedef)
            sl.pack(pady=14)

            def uygula(t=t, sl=sl, buyuk=buyuk):
                t.ayarla(int(sl.get()))
                renk = KIRMIZI if t.mevcut >= 26 else (ANA if t.mevcut <= 18 else YESIL)
                buyuk.configure(text=f"{t.mevcut}°C", text_color=renk)

            ctk.CTkButton(k, text="Uygula", width=160, height=40, font=yazi(14, True),
                          command=uygula).pack(pady=(0, 22))

    # ================= PERDELER =================
    def sayfa_perde(self, p):
        self.baslik(p, "Perdeler", "Perde açıklığını ayarla")
        for pr in self.ev.cihazlar_turu(Perde):
            k = self.kart(p)
            ctk.CTkLabel(k, text=f"🪟  {pr.ad}", font=yazi(16, True)).pack(anchor="w", padx=22, pady=(18, 4))
            cubuk = ctk.CTkProgressBar(k, width=420)
            cubuk.set(pr.aciklik / 100)
            cubuk.pack(pady=6)
            deger = ctk.CTkLabel(k, text=f"%{pr.aciklik} açık", text_color=GRI)
            deger.pack()
            sl = ctk.CTkSlider(k, from_=0, to=100, number_of_steps=20, width=420,
                               command=lambda v, d=deger: d.configure(text=f"%{int(v)} açık"))
            sl.set(pr.aciklik)
            sl.pack(pady=10)

            def uygula(pr=pr, sl=sl, cubuk=cubuk):
                pr.ayarla(int(sl.get()))
                cubuk.set(pr.aciklik / 100)

            ctk.CTkButton(k, text="Uygula", width=160, height=40, font=yazi(14, True),
                          command=uygula).pack(pady=(0, 22))

    # ================= ELEKTRİK =================
    def sayfa_elektrik(self, p):
        self.baslik(p, "Elektrik Sistemi", "Prizlerdeki elektriği aç veya kes")
        for pz in self.ev.cihazlar_turu(Priz):
            k = self.kart(p)
            k.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(k, text="🔌", font=yazi(32)).grid(row=0, column=0, rowspan=2, padx=20, pady=16)
            ctk.CTkLabel(k, text=pz.ad, font=yazi(16, True)).grid(row=0, column=1, sticky="sw")
            durum = ctk.CTkLabel(k, text="● Elektrik var", text_color=YESIL)
            durum.grid(row=1, column=1, sticky="nw")
            sw = ctk.CTkSwitch(k, text="", width=50)
            sw.select()

            def degis(pz=pz, sw=sw, durum=durum):
                if bool(sw.get()) != pz.elektrik_var:
                    pz.degistir()
                if pz.elektrik_var:
                    durum.configure(text="● Elektrik var", text_color=YESIL)
                else:
                    durum.configure(text="● Elektrik kesildi", text_color=KIRMIZI)

            sw.configure(command=degis)
            sw.grid(row=0, column=2, rowspan=2, padx=22)

    # ================= KAMERALAR =================
    def sayfa_kamera(self, p):
        self.baslik(p, "Güvenlik Kameraları", "Kamera şifresiyle canlı yayına bağlan")
        for kam in self.ev.cihazlar_turu(Kamera):
            k = self.kart(p)
            ust = ctk.CTkFrame(k, fg_color=KART)
            ust.pack(fill="x", padx=20, pady=(16, 4))
            ctk.CTkLabel(ust, text=f"📹  {kam.ad}", font=yazi(16, True)).pack(side="left")
            rozet = ctk.CTkLabel(ust, text="● Çevrimdışı", text_color=GRI)
            rozet.pack(side="right")
            foto = ctk.CTkLabel(k, text=f"Çekilen fotoğraf: {len(kam.kayitlar)}", text_color=GRI)
            foto.pack(anchor="w", padx=22)
            alt = ctk.CTkFrame(k, fg_color=KART)
            alt.pack(fill="x", padx=20, pady=(8, 18))
            giris = ctk.CTkEntry(alt, show="•", width=240, height=38, placeholder_text="Kamera şifresi")
            giris.pack(side="left")

            def baglan(kam=kam, giris=giris, rozet=rozet, foto=foto):
                sifre = giris.get()
                giris.delete(0, "end")
                kam.canli_baglan(sifre)
                if sifre == kam.sifre:
                    rozet.configure(text="● Canlı yayın", text_color=YESIL)
                else:
                    rozet.configure(text="● Erişim reddedildi", text_color=KIRMIZI)
                    messagebox.showwarning("UYARI", "Kamera şifresi yanlış! Fotoğraf çekildi.")
                foto.configure(text=f"Çekilen fotoğraf: {len(kam.kayitlar)}")

            ctk.CTkButton(alt, text="Bağlan", width=120, height=38, command=baglan).pack(side="left", padx=10)

    # ================= GÜVENLİK =================
    def sayfa_guvenlik(self, p):
        self.baslik(p, "Güvenlik Taraması", "Zayıf şifre, eski yazılım ve ağ ayrımı kontrolü")
        ust = ctk.CTkFrame(p, fg_color=BG)
        ust.pack(fill="x")
        ctk.CTkButton(ust, text="🔍  Taramayı Başlat", height=42, width=200,
                      font=yazi(14, True), command=self.tara).pack(side="left")
        self.tara_ozet = ctk.CTkLabel(ust, text="", font=yazi(15, True))
        self.tara_ozet.pack(side="left", padx=20)
        self.tara_liste = ctk.CTkFrame(p, fg_color=BG)
        self.tara_liste.pack(fill="x", pady=10)

    def tara(self):
        for w in self.tara_liste.winfo_children():
            w.destroy()
        kontrol = GuvenlikKontrol()
        riskli = 0
        for c in self.ev.cihazlar:
            sorunlar = kontrol.cihaz_kontrol_et(c)
            k = ctk.CTkFrame(self.tara_liste, fg_color=KART, corner_radius=12)
            k.pack(fill="x", pady=5)
            ust = ctk.CTkFrame(k, fg_color=KART)
            ust.pack(fill="x", padx=18, pady=(12, 2))
            ctk.CTkLabel(ust, text=f"{c.ad}  ·  {c.tur}", font=yazi(14, True)).pack(side="left")
            if sorunlar:
                riskli += 1
                ctk.CTkLabel(ust, text="⚠ RİSKLİ", text_color=KIRMIZI, font=yazi(13, True)).pack(side="right")
                for s in sorunlar:
                    ctk.CTkLabel(k, text=f"•  {s}", text_color=GRI, anchor="w").pack(fill="x", padx=22)
                ctk.CTkLabel(k, text="").pack(pady=2)
            else:
                ctk.CTkLabel(ust, text="✔ GÜVENLİ", text_color=YESIL, font=yazi(13, True)).pack(side="right")
                ctk.CTkLabel(k, text="").pack(pady=2)
        toplam = len(self.ev.cihazlar)
        self.tara_ozet.configure(text=f"{toplam} cihazdan {riskli} tanesi riskli",
                                 text_color=KIRMIZI if riskli else YESIL)
        print(f"🛡️ Güvenlik taraması: {toplam} cihazdan {riskli} tanesi riskli.")


if __name__ == "__main__":
    Uygulama().mainloop()