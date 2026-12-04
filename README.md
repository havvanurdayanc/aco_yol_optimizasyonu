# Kampüs Ring Otobüsü Rota Optimizasyonu (Karınca Kolonisi)

**Senaryo 7:** Bir üniversite kampüsünde ring seferi yapan otobüs; fakülteler, yurtlar ve spor kompleksi gibi **10 durağa** uğrayarak turu **en kısa sürede** tamamlamalıdır.

Kampüs olarak Isparta Çünür Yerleşkesi seçilmiştir (Isparta Uygulamalı Bilimler Üniversitesi ve Süleyman Demirel Üniversitesi binalarının bulunduğu ortak kampüs alanı).

Bu projede:
1. Durakların koordinatları **Google Places API** ile alınır.
2. Duraklar arasındaki gerçek araç yolu mesafesi ve süresi **Google Routes API** ile hesaplanır.
3. **Karınca Kolonisi Optimizasyonu (ACO)** ile en kısa ring turu bulunur.
4. Sonuçlar **Streamlit** arayüzünde harita ve grafiklerle gösterilir.

## Duraklar

| # | Durak |
| --- | --- |
| 1 | SDÜ Batı Yerleşkesi Otobüs Durağı (başlangıç ve bitiş) |
| 2 | ISUBÜ Teknik Bilimler Yüksekokulu |
| 3 | ISUBÜ Dil Öğretimi Uygulama ve Araştırma Merkezi (DİLMER) |
| 4 | ISUBÜ Orman Fakültesi |
| 5 | ISUBÜ Ziraat Fakültesi |
| 6 | ISUBÜ Kampüs Konukevi |
| 7 | SDÜ Doğu Yerleşkesi Yemekhanesi |
| 8 | SDÜ Spor Tesisleri |
| 9 | Mihri Hatun Öğrenci Yurdu |
| 10 | Kredi Yurtlar Kurumu Yurt Binası |

## Sonuç

Google Maps verisiyle bulunan en kısa ring turu (toplam **23.93 dakika**):

Batı Yerleşkesi Durağı -> DİLMER -> Doğu Yemekhanesi -> Mihri Hatun Yurdu -> Orman Fakültesi -> Ziraat Fakültesi -> Kampüs Konukevi -> KYK Yurdu -> Teknik Bilimler MYO -> Spor Tesisleri -> Batı Yerleşkesi Durağı

Sonuç, 9 durağın tüm olası sıralamaları (362.880 sıralama) tek tek denenerek kontrol edilmiştir. Algoritmanın bulduğu tur, gerçekten en kısa turdur.

## Proje yapısı

```
aco_yol_optimizasyonu/
|-- main.py                  Streamlit arayüzü
|-- main.ipynb               Teslim notebook'u
|-- config.py                ACO parametreleri ve genel ayarlar
|-- requirements.txt         Gerekli kütüphaneler
|-- data/
|   |-- coordinates.py       10 durağın adı
|   |-- koordinatlar.csv     Google'dan alınan koordinatlar
|   |-- mesafe_matrisi.csv   Duraklar arası yol mesafesi (km)
|   |-- sure_matrisi.csv     Duraklar arası yolculuk süresi (dakika)
|-- core/
|   |-- haversine.py         Kuş uçuşu mesafe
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

Projede Google'ın ücretsiz **Maps Demo Key** anahtarı kullanılmıştır. Bu anahtar için kart veya faturalandırma gerekmez.

1. https://developers.google.com/maps/demo-key adresinden kişisel Google hesabıyla anahtar alın.
2. Anahtarı `.streamlit/secrets.toml` dosyasına yazın:

```
GOOGLE_MAPS_API_KEY = "anahtariniz"
```

**Güvenlik:** `.streamlit/secrets.toml`, `.env` ve `figure/` `.gitignore` dosyasına eklenmiştir. API anahtarı GitHub'a yüklenmez ve kodun içine yazılmaz.

Google'dan alınan veriler `data/` klasörüne CSV olarak kaydedilir. Bu dosyalar varken uygulama API'ye tekrar istek atmaz, yani anahtar olmadan da çalışır. Durak listesi değişirse veriler yeniden alınır.

## Çalıştırma

```
streamlit run main.py
```

Sol menüden:
- Neyin kısaltılacağı: süre (dakika) veya mesafe (km)
- ACO parametreleri: karınca sayısı, iterasyon sayısı, alpha, beta, buharlaşma oranı

seçilir. **Algoritmayı Başlat** düğmesine basınca en kısa tur sırası, toplam süre veya mesafe, turun harita üzerindeki çizimi ve iterasyonlara göre en kısa tur grafiği gösterilir. Grafikler `figure/rota.png` ve `figure/convergence.png` olarak da kaydedilir.

"Deneme verisi kullan" seçeneği, rastgele noktalar ve kuş uçuşu mesafeyle test yapmak içindir.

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

Python, NumPy, Pandas, Matplotlib, Folium, Streamlit, Google Places API, Google Routes API