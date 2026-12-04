import os

import folium
import matplotlib.pyplot as plt

import config


def yakinsama_grafigi(gecmis, birim):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(1, len(gecmis) + 1), gecmis, color="blue")
    ax.set_title("İterasyonlara Göre En Kısa Tur")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel("En kısa tur (" + birim + ")")
    ax.grid(True)

    os.makedirs(config.SEKIL_KLASORU, exist_ok=True)
    fig.savefig(config.SEKIL_KLASORU + "/convergence.png", bbox_inches="tight")
    return fig


def rota_grafigi(tablo, tur):
    enlemler = list(tablo["enlem"])
    boylamlar = list(tablo["boylam"])
    adlar = list(tablo["ad"])

    x = []
    y = []
    for durak in tur:
        x.append(boylamlar[durak])
        y.append(enlemler[durak])

    fig, ax = plt.subplots(figsize=(8, 7))
    ax.plot(x, y, color="blue")
    ax.scatter(boylamlar, enlemler, color="orange", s=80)
    ax.scatter(boylamlar[tur[0]], enlemler[tur[0]], color="red", s=200, marker="*")

    for sira in range(len(tur) - 1):
        durak = tur[sira]
        ax.text(boylamlar[durak], enlemler[durak], str(sira + 1) + ". " + adlar[durak], fontsize=9)

    ax.set_title("En Kısa Ring Turu")
    ax.set_xlabel("Boylam")
    ax.set_ylabel("Enlem")
    ax.grid(True)

    os.makedirs(config.SEKIL_KLASORU, exist_ok=True)
    fig.savefig(config.SEKIL_KLASORU + "/rota.png", bbox_inches="tight")
    return fig


def rota_haritasi(tablo, tur):
    enlemler = list(tablo["enlem"])
    boylamlar = list(tablo["boylam"])
    adlar = list(tablo["ad"])

    merkez = [sum(enlemler) / len(enlemler), sum(boylamlar) / len(boylamlar)]
    harita = folium.Map(location=merkez, zoom_start=16, tiles="Esri.WorldStreetMap")

    noktalar = []
    for durak in tur:
        noktalar.append([enlemler[durak], boylamlar[durak]])
    folium.PolyLine(noktalar, color="blue", weight=4).add_to(harita)

    for sira in range(len(tur) - 1):
        durak = tur[sira]
        renk = "orange"
        if sira == 0:
            renk = "red"
        folium.Marker(
            [enlemler[durak], boylamlar[durak]],
            tooltip=str(sira + 1) + ". " + adlar[durak],
            icon=folium.Icon(color=renk),
        ).add_to(harita)

    return harita