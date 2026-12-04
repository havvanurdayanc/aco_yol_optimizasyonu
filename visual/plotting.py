
import os

import matplotlib.pyplot as plt

import config


def _kaydet(sekil, dosya_adi):
    os.makedirs(config.SEKIL_KLASORU, exist_ok=True)
    yol = os.path.join(config.SEKIL_KLASORU, dosya_adi)
    sekil.savefig(yol, dpi=150, bbox_inches="tight")
    return yol


def yakinsama_grafigi(gecmis, birim, kaydet=True):
    """İterasyonlara göre en iyi tur uzunluğu (convergence.png)."""
    sekil, eksen = plt.subplots(figsize=(8, 4))
    eksen.plot(range(1, len(gecmis) + 1), gecmis, color="#2563eb", linewidth=2)
    eksen.set_title("İterasyonlara Göre En Kısa Tur")
    eksen.set_xlabel("İterasyon")
    eksen.set_ylabel(f"En iyi tur uzunluğu ({birim})")
    eksen.grid(alpha=0.3)
    if kaydet:
        _kaydet(sekil, "convergence.png")
    return sekil


def rota_grafigi(koordinat_tablosu, tur, kaydet=True):
    """Durakları ve en kısa turu enlem-boylam düzleminde çizer (rota.png)."""
    enlemler = koordinat_tablosu["enlem"].to_numpy()
    boylamlar = koordinat_tablosu["boylam"].to_numpy()
    adlar = list(koordinat_tablosu["ad"])

    sekil, eksen = plt.subplots(figsize=(8, 7))
    eksen.plot(boylamlar[tur], enlemler[tur], "-", color="#2563eb", linewidth=2, zorder=1)
    eksen.scatter(boylamlar, enlemler, s=80, color="#f97316", edgecolor="black", zorder=2)
    eksen.scatter(boylamlar[tur[0]], enlemler[tur[0]], s=200, marker="*",
                  color="#dc2626", edgecolor="black", zorder=3, label="Başlangıç / Bitiş")

    # Her durağın yanına ziyaret sırası ve adı
    for sira, durak in enumerate(tur[:-1]):
        eksen.annotate(f"{sira + 1}. {adlar[durak]}", (boylamlar[durak], enlemler[durak]),
                       textcoords="offset points", xytext=(6, 6), fontsize=9)

    eksen.set_title("En Kısa Ring Turu")
    eksen.set_xlabel("Boylam")
    eksen.set_ylabel("Enlem")
    eksen.legend(loc="best")
    eksen.grid(alpha=0.3)
    if kaydet:
        _kaydet(sekil, "rota.png")
    return sekil


def rota_haritasi(koordinat_tablosu, tur):
    """En kısa turu Folium haritası üzerinde gösterir (Streamlit'te st_folium ile)."""
    import folium

    noktalar = list(zip(koordinat_tablosu["enlem"], koordinat_tablosu["boylam"]))
    adlar = list(koordinat_tablosu["ad"])
    merkez = (koordinat_tablosu["enlem"].mean(), koordinat_tablosu["boylam"].mean())

    harita = folium.Map(location=merkez, zoom_start=15)

    # Tur çizgisi 
    folium.PolyLine([noktalar[i] for i in tur], color="#2563eb", weight=4, opacity=0.8).add_to(harita)

    # Durak işaretleri
    for sira, durak in enumerate(tur[:-1]):
        renk = "red" if sira == 0 else "orange"
        folium.Marker(
            noktalar[durak],
            tooltip=f"{sira + 1}. {adlar[durak]}",
            icon=folium.Icon(color=renk, icon="bus", prefix="fa"),
        ).add_to(harita)

    harita.fit_bounds([[min(p[0] for p in noktalar), min(p[1] for p in noktalar)],
                       [max(p[0] for p in noktalar), max(p[1] for p in noktalar)]])
    return harita