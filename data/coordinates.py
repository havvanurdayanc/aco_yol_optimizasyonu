"""
Senaryo 7: Kampüs ring otobüsü durakları.
Kampüs: Isparta Uygulamalı Bilimler Üniversitesi, Çünür (Doğu) Yerleşkesi.

Her durakta iki bilgi var:
  ad    -> haritada ve grafiklerde görünecek kısa ad
  adres -> Google Geocoding API'ye gönderilecek arama metni
İlk durak başlangıç ve bitiş noktasıdır (otobüs buradan çıkar, buraya döner).

NOT: "KONTROL" yazan durakların adları Google Haritalar'dan doğrulanacak.
"""

DURAKLAR = [
    {"ad": "Ana Giriş",          "adres": "Isparta Uygulamalı Bilimler Üniversitesi Çünür Yerleşkesi Giriş, Isparta"},   # KONTROL
    {"ad": "Rektörlük",          "adres": "Isparta Uygulamalı Bilimler Üniversitesi Rektörlüğü, Çünür, Isparta"},          # KONTROL
    {"ad": "Ziraat Fakültesi",   "adres": "Isparta Uygulamalı Bilimler Üniversitesi Ziraat Fakültesi, Çünür, Isparta"},
    {"ad": "Orman Fakültesi",    "adres": "Isparta Uygulamalı Bilimler Üniversitesi Orman Fakültesi, Çünür, Isparta"},
    {"ad": "Kütüphane",          "adres": "Isparta Uygulamalı Bilimler Üniversitesi Kütüphane, Çünür, Isparta"},           # KONTROL
    {"ad": "Yemekhane",          "adres": "Isparta Uygulamalı Bilimler Üniversitesi Yemekhane, Çünür, Isparta"},           # KONTROL
    {"ad": "Spor Salonu",        "adres": "Isparta Uygulamalı Bilimler Üniversitesi Spor Salonu, Çünür, Isparta"},         # KONTROL
    {"ad": "Yurt 1",             "adres": "KYK Öğrenci Yurdu, Çünür, Isparta"},                                             # KONTROL
    {"ad": "Yurt 2",             "adres": "KYK Kız Öğrenci Yurdu, Çünür, Isparta"},                                         # KONTROL
    {"ad": "Seralar",            "adres": "Isparta Uygulamalı Bilimler Üniversitesi Ziraat Fakültesi Seraları, Çünür, Isparta"},  # KONTROL
]