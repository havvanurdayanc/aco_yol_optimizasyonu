import os

import numpy as np
import pandas as pd
import requests

import config
from core.haversine import haversine_matrisi

PLACES_URL = "https://places.googleapis.com/v1/places:searchText"
ROUTES_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"


def api_anahtari_al():
    if not os.path.exists(".streamlit/secrets.toml"):
        return None
    with open(".streamlit/secrets.toml", encoding="utf-8") as dosya:
        for satir in dosya:
            if satir.startswith(config.API_ANAHTAR_ADI):
                return satir.split("=")[1].strip().strip('"')
    return None


def koordinat_bul(yer_adi, anahtar):
    basliklar = {
        "X-Goog-Api-Key": anahtar,
        "X-Goog-FieldMask": "places.displayName,places.location",
    }
    veri = {
        "textQuery": yer_adi,
        "languageCode": "tr",
        "locationRestriction": {
            "rectangle": {
                "low": {"latitude": 37.815, "longitude": 30.505},
                "high": {"latitude": 37.850, "longitude": 30.565},
            }
        },
    }
    cevap = requests.post(PLACES_URL, headers=basliklar, json=veri).json()

    if "error" in cevap:
        raise Exception(cevap["error"]["message"])
    if "places" not in cevap:
        raise Exception(yer_adi + " bulunamadi")

    yer = cevap["places"][0]
    enlem = yer["location"]["latitude"]
    boylam = yer["location"]["longitude"]
    google_adi = yer["displayName"]["text"]
    return enlem, boylam, google_adi


def iki_durak_arasi(baslangic, bitis, anahtar):
    basliklar = {
        "X-Goog-Api-Key": anahtar,
        "X-Goog-FieldMask": "routes.distanceMeters,routes.duration",
    }
    veri = {
        "origin": {"location": {"latLng": {"latitude": baslangic[0], "longitude": baslangic[1]}}},
        "destination": {"location": {"latLng": {"latitude": bitis[0], "longitude": bitis[1]}}},
        "travelMode": config.SEYAHAT_MODU,
    }
    cevap = requests.post(ROUTES_URL, headers=basliklar, json=veri).json()

    if "error" in cevap:
        raise Exception(cevap["error"]["message"])

    rota = cevap["routes"][0]
    km = rota.get("distanceMeters", 0) / 1000
    dakika = int(rota["duration"].replace("s", "")) / 60
    return km, dakika


def kayitli_veri_var_mi():
    return (os.path.exists(config.KOORDINAT_DOSYASI)
            and os.path.exists(config.MATRIS_DOSYASI)
            and os.path.exists(config.SURE_DOSYASI))


def google_verisi_hazirla(duraklar, yenile=False):
    if kayitli_veri_var_mi() and not yenile:
        tablo = pd.read_csv(config.KOORDINAT_DOSYASI)
        if list(tablo["adres"]) == [d["adres"] for d in duraklar]:
            mesafe = pd.read_csv(config.MATRIS_DOSYASI, index_col=0).values
            sure = pd.read_csv(config.SURE_DOSYASI, index_col=0).values
            return tablo, mesafe, sure

    anahtar = api_anahtari_al()
    if anahtar is None:
        raise Exception("API anahtari bulunamadi. .streamlit/secrets.toml dosyasini kontrol edin.")

    satirlar = []
    for durak in duraklar:
        enlem, boylam, google_adi = koordinat_bul(durak["adres"], anahtar)
        satirlar.append({
            "ad": durak["ad"],
            "adres": durak["adres"],
            "google_adresi": google_adi,
            "enlem": enlem,
            "boylam": boylam,
        })
    tablo = pd.DataFrame(satirlar)

    n = len(duraklar)
    mesafe = np.zeros((n, n))
    sure = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                baslangic = (tablo["enlem"][i], tablo["boylam"][i])
                bitis = (tablo["enlem"][j], tablo["boylam"][j])
                mesafe[i][j], sure[i][j] = iki_durak_arasi(baslangic, bitis, anahtar)

    adlar = list(tablo["ad"])
    tablo.to_csv(config.KOORDINAT_DOSYASI, index=False)
    pd.DataFrame(mesafe, index=adlar, columns=adlar).to_csv(config.MATRIS_DOSYASI)
    pd.DataFrame(sure, index=adlar, columns=adlar).to_csv(config.SURE_DOSYASI)
    return tablo, mesafe, sure


def deneme_verisi_hazirla(duraklar):
    np.random.seed(0)
    merkez_enlem, merkez_boylam = config.DENEME_MERKEZI

    satirlar = []
    for durak in duraklar:
        satirlar.append({
            "ad": durak["ad"],
            "adres": durak["adres"],
            "google_adresi": "deneme verisi",
            "enlem": merkez_enlem + np.random.uniform(-0.009, 0.009),
            "boylam": merkez_boylam + np.random.uniform(-0.009, 0.009),
        })
    tablo = pd.DataFrame(satirlar)

    koordinatlar = list(zip(tablo["enlem"], tablo["boylam"]))
    mesafe = haversine_matrisi(koordinatlar)
    sure = mesafe / config.DENEME_ORTALAMA_HIZ_KMSA * 60
    return tablo, mesafe, sure