
import os

import numpy as np
import pandas as pd
import requests

import config
from core.haversine import haversine_matrisi

GEOCODING_URL = "https://maps.googleapis.com/maps/api/geocode/json"
ROUTE_MATRIX_URL = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"


# API anahtarı

def api_anahtari_al():
    """
    API anahtarını sırayla şu yerlerden arar (koda ASLA yazılmaz):
      1. .streamlit/secrets.toml
      2. Ortam değişkeni (ör. Codespaces secrets)
      3. .env dosyası
    Bulamazsa None döndürür.
    """
    ad = config.API_ANAHTAR_ADI

 
    try:
        import tomllib
        with open(".streamlit/secrets.toml", "rb") as f:
            anahtar = tomllib.load(f).get(ad)
            if anahtar:
                return anahtar
    except (FileNotFoundError, ImportError, ValueError):
        pass

    if os.environ.get(ad):
        return os.environ[ad]

   
    try:
        with open(".env", encoding="utf-8") as f:
            for satir in f:
                if satir.strip().startswith(ad + "="):
                    return satir.split("=", 1)[1].strip().strip('"').strip("'")
    except FileNotFoundError:
        pass

    return None



# Google Geocoding API

def koordinat_bul(adres, anahtar):
    """Tek bir adresin (enlem, boylam, Google'ın bulduğu tam adres) bilgisini döndürür."""
    yanit = requests.get(
        GEOCODING_URL,
        params={"address": adres, "key": anahtar, "language": "tr", "region": "tr"},
        timeout=20,
    )
    veri = yanit.json()
    if veri.get("status") != "OK":
        raise RuntimeError(
            f"'{adres}' için koordinat bulunamadı. Google cevabı: {veri.get('status')} "
            f"{veri.get('error_message', '')}"
        )
    sonuc = veri["results"][0]
    konum = sonuc["geometry"]["location"]
    return konum["lat"], konum["lng"], sonuc.get("formatted_address", "")


def koordinatlari_al(duraklar, anahtar):
    """Tüm duraklar için koordinat tablosu (DataFrame) oluşturur."""
    satirlar = []
    for durak in duraklar:
        enlem, boylam, tam_adres = koordinat_bul(durak["adres"], anahtar)
        satirlar.append({
            "ad": durak["ad"],
            "adres": durak["adres"],
            "google_adresi": tam_adres,
            "enlem": enlem,
            "boylam": boylam,
        })
    return pd.DataFrame(satirlar)



# Google Routes API (computeRouteMatrix)

def _nokta(enlem, boylam):
    return {"waypoint": {"location": {"latLng": {"latitude": enlem, "longitude": boylam}}}}


def rota_matrisi_al(koordinatlar, anahtar, mod="DRIVE"):
    """
    Tüm durak çiftleri için araç yolu mesafesi (km) ve süresi (dakika) matrislerini döndürür.
    10 durak -> 10 x 10 = 100 eleman; tek istekte alınabilir.
    """
    noktalar = [_nokta(e, b) for e, b in koordinatlar]
    govde = {
        "origins": noktalar,
        "destinations": noktalar,
        "travelMode": mod,
        "routingPreference": "TRAFFIC_UNAWARE",
    }
    basliklar = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": anahtar,
        # Sadece ihtiyacımız olan alanları istiyoruz 
        "X-Goog-FieldMask": "originIndex,destinationIndex,distanceMeters,duration,condition",
    }
    yanit = requests.post(ROUTE_MATRIX_URL, json=govde, headers=basliklar, timeout=60)
    if yanit.status_code != 200:
        raise RuntimeError(f"Routes API hatası ({yanit.status_code}): {yanit.text[:500]}")

    n = len(koordinatlar)
    mesafe = np.zeros((n, n))
    sure = np.zeros((n, n))
    for eleman in yanit.json():

        i = eleman.get("originIndex", 0)
        j = eleman.get("destinationIndex", 0)
        if i == j:
            continue
        if eleman.get("condition") != "ROUTE_EXISTS":
            raise RuntimeError(f"{i}. duraktan {j}. durağa yol bulunamadı.")
        mesafe[i][j] = eleman.get("distanceMeters", 0) / 1000.0           # metre -> km
        sure[i][j] = float(eleman.get("duration", "0s").rstrip("s")) / 60  # saniye -> dakika
    return mesafe, sure



# Kaydetme / yükleme

def _matris_kaydet(matris, adlar, dosya):
    pd.DataFrame(matris, index=adlar, columns=adlar).to_csv(dosya, encoding="utf-8")


def _matris_yukle(dosya):
    return pd.read_csv(dosya, index_col=0, encoding="utf-8").to_numpy(dtype=float)


def kayitli_veri_var_mi():
    return all(os.path.exists(d) for d in
               (config.KOORDINAT_DOSYASI, config.MATRIS_DOSYASI, config.SURE_DOSYASI))


def google_verisi_hazirla(duraklar, yenile=False):
    """
    Koordinat tablosu, mesafe matrisi (km) ve süre matrisini (dk) döndürür.
    Kayıtlı CSV varsa onu kullanır; yoksa (veya yenile=True ise) Google'dan çeker ve kaydeder.
    """
    if kayitli_veri_var_mi() and not yenile:
        koordinat_tablosu = pd.read_csv(config.KOORDINAT_DOSYASI, encoding="utf-8")
        # Durak listesi değiştiyse eski kaydı kullanma
        if list(koordinat_tablosu["adres"]) == [d["adres"] for d in duraklar]:
            return (koordinat_tablosu,
                    _matris_yukle(config.MATRIS_DOSYASI),
                    _matris_yukle(config.SURE_DOSYASI))

    anahtar = api_anahtari_al()
    if not anahtar:
        raise RuntimeError(
            "Google Maps API anahtarı bulunamadı. Anahtarı .streamlit/secrets.toml dosyasına "
            f'{config.API_ANAHTAR_ADI} = "..." şeklinde yazın.'
        )

    koordinat_tablosu = koordinatlari_al(duraklar, anahtar)
    koordinatlar = list(zip(koordinat_tablosu["enlem"], koordinat_tablosu["boylam"]))
    mesafe, sure = rota_matrisi_al(koordinatlar, anahtar, config.SEYAHAT_MODU)

    os.makedirs(os.path.dirname(config.MATRIS_DOSYASI), exist_ok=True)
    adlar = list(koordinat_tablosu["ad"])
    koordinat_tablosu.to_csv(config.KOORDINAT_DOSYASI, index=False, encoding="utf-8")
    _matris_kaydet(mesafe, adlar, config.MATRIS_DOSYASI)
    _matris_kaydet(sure, adlar, config.SURE_DOSYASI)
    return koordinat_tablosu, mesafe, sure



# Deneme modu (API anahtarı yokken)

def deneme_verisi_hazirla(duraklar, tohum=0):
    """
    API anahtarı olmadan uygulamayı denemek için merkez çevresinde RASTGELE noktalar üretir.
    Bunlar gerçek durak konumları değildir. Mesafe = kuş uçuşu (Haversine),
    süre = mesafe / ortalama hız ile tahmin edilir.
    """
    rng = np.random.default_rng(tohum)
    merkez_enlem, merkez_boylam = config.DENEME_MERKEZI
    yaricap_derece = config.DENEME_YARICAP_KM / 111.0  # 1 derece enlem yaklaşık 111 km

    satirlar = []
    for durak in duraklar:
        satirlar.append({
            "ad": durak["ad"],
            "adres": durak["adres"],
            "google_adresi": "(deneme verisi - rastgele nokta)",
            "enlem": merkez_enlem + rng.uniform(-yaricap_derece, yaricap_derece),
            "boylam": merkez_boylam + rng.uniform(-yaricap_derece, yaricap_derece),
        })
    koordinat_tablosu = pd.DataFrame(satirlar)

    koordinatlar = list(zip(koordinat_tablosu["enlem"], koordinat_tablosu["boylam"]))
    mesafe = haversine_matrisi(koordinatlar)
    sure = mesafe / config.DENEME_ORTALAMA_HIZ_KMSA * 60  
    return koordinat_tablosu, mesafe, sure