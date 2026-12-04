
import streamlit as st
from streamlit_folium import st_folium

import config
from core.ant_algorithm import KarincaKolonisi
from core.matrix_utils import deneme_verisi_hazirla, google_verisi_hazirla
from data.coordinates import DURAKLAR
from visual.plotting import rota_grafigi, rota_haritasi, yakinsama_grafigi

st.title("Kampüs Ring Otobüsü - Karınca Kolonisi ile En Kısa Tur")
st.write("Ring otobüsü 10 durağa uğrayıp başladığı yere en kısa sürede dönmelidir.")


st.sidebar.header("Ayarlar")
deneme_modu = st.sidebar.checkbox("Deneme verisi kullan (API anahtarı yoksa)")
hedef = st.sidebar.radio("Neyi kısaltalım?", ["Süre", "Mesafe"])

st.sidebar.header("ACO parametreleri")
karinca_sayisi = st.sidebar.slider("Karınca sayısı", 1, 100, config.KARINCA_SAYISI)
iterasyon_sayisi = st.sidebar.slider("İterasyon sayısı", 10, 500, config.ITERASYON_SAYISI)
alpha = st.sidebar.slider("Alpha (feromon önemi)", 0.0, 5.0, config.ALPHA)
beta = st.sidebar.slider("Beta (mesafe önemi)", 0.0, 10.0, config.BETA)
buharlasma = st.sidebar.slider("Buharlaşma oranı", 0.01, 0.99, config.BUHARLASMA_ORANI)


try:
    if deneme_modu:
        koordinatlar, mesafe, sure = deneme_verisi_hazirla(DURAKLAR)
        st.warning("Deneme modu: noktalar rastgele, mesafeler kuş uçuşudur.")
    else:
        koordinatlar, mesafe, sure = google_verisi_hazirla(DURAKLAR)
except Exception as hata:
    st.error(f"Veri alınamadı: {hata}")
    st.info("API anahtarın yoksa soldan 'Deneme verisi kullan' kutusunu işaretle.")
    st.stop()

if hedef == "Süre":
    matris = sure
    birim = "dakika"
else:
    matris = mesafe
    birim = "km"

st.subheader("Duraklar")
st.dataframe(koordinatlar[["ad", "enlem", "boylam"]])

#  Algoritmayı çalıştır
if st.sidebar.button("Algoritmayı Başlat"):
    aco = KarincaKolonisi(
        matris, karinca_sayisi, iterasyon_sayisi, alpha, beta, buharlasma,
        config.Q, config.BASLANGIC_FEROMON, config.BASLANGIC_DURAGI, config.RASTGELE_TOHUM,
    )
    tur, uzunluk, gecmis = aco.calistir()

    # Sonuç
    adlar = list(koordinatlar["ad"])
    rota_yazisi = " -> ".join(adlar[i] for i in tur)
    st.subheader("En kısa tur")
    st.write(rota_yazisi)
    st.write(f"Toplam: **{uzunluk:.2f} {birim}**")

    # Harita
    st.subheader("Rota haritası")
    st_folium(rota_haritasi(koordinatlar, tur), height=450, returned_objects=[])

    # Rota grafiği
    st.pyplot(rota_grafigi(koordinatlar, tur))

    # İterasyon grafiği 
    st.subheader("İterasyonlara göre en kısa tur")
    st.pyplot(yakinsama_grafigi(gecmis, birim))
else:
    st.info("Soldan parametreleri seçip 'Algoritmayı Başlat' düğmesine bas.")