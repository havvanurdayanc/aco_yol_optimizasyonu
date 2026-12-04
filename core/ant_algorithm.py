
import numpy as np


class KarincaKolonisi:
    def __init__(self, matris, karinca_sayisi, iterasyon_sayisi,
                 alpha, beta, buharlasma, q, baslangic_feromon,
                 baslangic_duragi=0, tohum=None):
        self.matris = np.array(matris, dtype=float)
        self.n = len(self.matris)
        self.karinca_sayisi = int(karinca_sayisi)
        self.iterasyon_sayisi = int(iterasyon_sayisi)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.buharlasma = float(buharlasma)
        self.q = float(q)
        self.baslangic = int(baslangic_duragi)
        self.rng = np.random.default_rng(tohum)

 
        self.feromon = np.full((self.n, self.n), float(baslangic_feromon))

        
        with np.errstate(divide="ignore"):
            self.gorunurluk = np.where(self.matris > 0, 1.0 / self.matris, 0.0)

    def tur_uzunlugu(self, tur):
        """tur: [0, 3, 1, ..., 0] gibi durak sırası. Toplam uzunluğu döndürür."""
        toplam = 0.0
        for i in range(len(tur) - 1):
            toplam += self.matris[tur[i]][tur[i + 1]]
        return toplam

    def tur_olustur(self):
        """Bir karıncanın başlangıçtan çıkıp tüm durakları gezip döndüğü tur."""
        tur = [self.baslangic]
        gidilmemis = set(range(self.n)) - {self.baslangic}

        while gidilmemis:
            simdiki = tur[-1]
            adaylar = np.array(sorted(gidilmemis))

           
            feromon = self.feromon[simdiki, adaylar] ** self.alpha
            yakinlik = self.gorunurluk[simdiki, adaylar] ** self.beta
            cekicilik = feromon * yakinlik

          
            toplam = cekicilik.sum()
            if toplam > 0:
                olasiliklar = cekicilik / toplam
            else:
                olasiliklar = np.full(len(adaylar), 1.0 / len(adaylar))

            sonraki = int(self.rng.choice(adaylar, p=olasiliklar))
            tur.append(sonraki)
            gidilmemis.remove(sonraki)

        tur.append(self.baslangic)  # Başlangıca geri dön
        return tur

    def feromon_guncelle(self, turlar, uzunluklar):
        """Önce buharlaşma, sonra her karıncanın kendi turuna feromon bırakması."""
        # 1) Buharlaşma: eski izler zamanla zayıflar
        self.feromon *= (1.0 - self.buharlasma)

       
        for tur, uzunluk in zip(turlar, uzunluklar):
            if uzunluk <= 0:
                continue
            miktar = self.q / uzunluk
            for i in range(len(tur) - 1):
                a, b = tur[i], tur[i + 1]
                self.feromon[a][b] += miktar
                self.feromon[b][a] += miktar  # Yol iki yönlü kabul edilir

    def calistir(self):
        """
        Algoritmayı çalıştırır.
        Döndürür: (en_iyi_tur, en_iyi_uzunluk, gecmis)
          gecmis[i] = i. iterasyonun sonundaki en iyi uzunluk (yakınsama grafiği için)
        """
        en_iyi_tur, en_iyi_uzunluk = None, float("inf")
        gecmis = []

        for _ in range(self.iterasyon_sayisi):
            
            turlar = [self.tur_olustur() for _ in range(self.karinca_sayisi)]
            uzunluklar = [self.tur_uzunlugu(t) for t in turlar]

           
            en_kisa = int(np.argmin(uzunluklar))
            if uzunluklar[en_kisa] < en_iyi_uzunluk:
                en_iyi_uzunluk = uzunluklar[en_kisa]
                en_iyi_tur = turlar[en_kisa]

            self.feromon_guncelle(turlar, uzunluklar)

            
            gecmis.append(en_iyi_uzunluk)

        return en_iyi_tur, en_iyi_uzunluk, gecmis