# aco_yol_optimizasyonu
# Kampüs Ring Otobüsü Rota Optimizasyonu (Karınca Kolonisi)

**Senaryo 7:** Bir üniversite kampüsünde ring seferi yapan otobüs; fakülteler, yurtlar ve spor kompleksi gibi **10 durağa** uğrayarak turu **en kısa sürede** tamamlamalıdır.

Bu projede:
1. Durakların koordinatları **Google Geocoding API** ile alınır.
2. Duraklar arasındaki gerçek araç yolu mesafesi ve süresi **Google Routes API** ile hesaplanır.
3. **Karınca Kolonisi Optimizasyonu (ACO)** ile en kısa ring turu bulunur.
4. Sonuçlar **Streamlit** arayüzünde harita ve grafiklerle gösterilir.

## Proje yapısı

```
aco_yol_optimizasyonu/
|-- main.py                  Streamlit arayüzü
|-- main.ipynb               Teslim notebook'u
|-- config.py                ACO parametreleri ve genel ayarlar
|-- requirements.txt         Gerekli kütüphaneler
|-- data/
|   |-- coordinates.py       10 durağın adı ve adresi
|   |-- *.csv                Google'dan alınan koordinat ve matrisler (otomatik oluşur)
|-- core/
|   |-- haversine.py         Kuş uçuşu mesafe (test ve karşılaştırma için)
|   |-- matrix_utils.py      Google API: koordinat + mesafe/süre matrisi
|   |-- ant_algorithm.py     Karınca Kolonisi algoritması
|-- visual/
|   |-- plotting.py          Rota haritası, rota grafiği, yakınsama grafiği
|-- .streamlit/secrets.toml  API anahtarı (GitHub'a yüklenmez)
|-- figure/                  rota.png, convergence.png (GitHub'a yüklenmez)
|-- README.md
```

## Kurulum

```
git clone https://github.com/havvanurdayanc/aco_yol_optimizasyonu.git
cd aco_yol_optimizasyonu
pip install -r requirements.txt
```

## API anahtarı

1. Google Cloud Console'da bir proje oluşturun ve faturalandırmayı etkinleştirin.
2. **Geocoding API** ve **Routes API**'yi etkinleştirin.
3. Bir API anahtarı oluşturun ve yalnızca bu iki API ile kısıtlayın.
4. Anahtarı `.streamlit/secrets.toml` dosyasına yazın:

```
GOOGLE_MAPS_API_KEY = "anahtariniz"
```

**Güvenlik:** `.streamlit/secrets.toml`, `.env` ve `figure/` `.gitignore` dosyasına eklenmiştir. API anahtarı GitHub'a yüklenmez ve kodun içine yazılmaz.

Anahtar yoksa uygulama **Deneme verisi** seçeneğiyle de çalışır (rastgele noktalar ve kuş uçuşu mesafe). Bu seçenek sadece test içindir.

## Çalıştırma

```
streamlit run main.py
```

Sol menüden:
- Deneme verisi kullanılıp kullanılmayacağı
- Neyin kısaltılacağı: süre (dakika) veya mesafe (km)
- ACO parametreleri: karınca sayısı, iterasyon sayısı, alpha, beta, buharlaşma oranı

seçilir. **Algoritmayı Başlat** düğmesine basınca en kısa tur sırası, toplam süre veya mesafe, turun harita üzerindeki çizimi ve iterasyonlara göre en kısa tur grafiği gösterilir. Grafikler `figure/rota.png` ve `figure/convergence.png` olarak da kaydedilir.

Google verisi ilk çalıştırmada `data/` klasörüne CSV olarak kaydedilir. Sonraki çalıştırmalarda API'ye tekrar istek atılmaz. Durak listesi değişirse veri otomatik olarak yeniden alınır.

## Algoritma (ACO)

| Parametre | Anlamı |
| --- | --- |
| Karınca sayısı | Her iterasyonda tur oluşturan karınca sayısı |
| İterasyon sayısı | Algoritmanın kaç kez tekrarlanacağı |
| Alpha | Feromonun önemi |
| Beta | Yakınlığın (1 / mesafe) önemi |
| Buharlaşma oranı (rho) | Her iterasyonda feromonun buharlaşan oranı |
| Q | Bir karıncanın bıraktığı toplam feromon (config.py) |

1. Her karınca başlangıç durağından çıkar ve gitmediği duraklar arasından bir sonrakini seçer. Seçilme olasılığı `feromon^alpha * (1/mesafe)^beta` ile orantılıdır.
2. Bütün duraklar ziyaret edilince başlangıca dönülür.
3. Feromon önce `(1 - rho)` ile çarpılarak buharlaşır. Sonra her karınca turundaki yollara `Q / tur_uzunlugu` kadar feromon bırakır. Kısa turlar daha çok feromon bırakır.
4. Bu işlem iterasyon sayısı kadar tekrarlanır ve bulunan en kısa tur saklanır.

## Kullanılan teknolojiler

Python, NumPy, Pandas, Matplotlib, Folium, Streamlit, Google Geocoding API, Google Routes API