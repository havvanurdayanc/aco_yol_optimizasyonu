import random


class KarincaKolonisi:
    def __init__(self, matris, karinca_sayisi, iterasyon_sayisi, alpha, beta,
                 buharlasma, q, baslangic_feromon, baslangic_duragi=0, tohum=None):
        self.matris = matris
        self.n = len(matris)
        self.karinca_sayisi = karinca_sayisi
        self.iterasyon_sayisi = iterasyon_sayisi
        self.alpha = alpha
        self.beta = beta
        self.buharlasma = buharlasma
        self.q = q
        self.baslangic = baslangic_duragi

        self.feromon = []
        for i in range(self.n):
            self.feromon.append([baslangic_feromon] * self.n)

        if tohum is not None:
            random.seed(tohum)

    def tur_uzunlugu(self, tur):
        toplam = 0
        for i in range(len(tur) - 1):
            toplam += self.matris[tur[i]][tur[i + 1]]
        return toplam

    def sonraki_durak(self, simdiki, gidilmemis):
        degerler = []
        for durak in gidilmemis:
            mesafe = self.matris[simdiki][durak]
            if mesafe == 0:
                mesafe = 0.0001
            feromon = self.feromon[simdiki][durak] ** self.alpha
            yakinlik = (1 / mesafe) ** self.beta
            degerler.append(feromon * yakinlik)

        toplam = sum(degerler)
        secim = random.random() * toplam
        birikim = 0
        for i in range(len(gidilmemis)):
            birikim += degerler[i]
            if birikim >= secim:
                return gidilmemis[i]
        return gidilmemis[-1]

    def tur_olustur(self):
        tur = [self.baslangic]
        gidilmemis = []
        for i in range(self.n):
            if i != self.baslangic:
                gidilmemis.append(i)

        while len(gidilmemis) > 0:
            sonraki = self.sonraki_durak(tur[-1], gidilmemis)
            tur.append(sonraki)
            gidilmemis.remove(sonraki)

        tur.append(self.baslangic)
        return tur

    def feromon_guncelle(self, turlar):
        for i in range(self.n):
            for j in range(self.n):
                self.feromon[i][j] = self.feromon[i][j] * (1 - self.buharlasma)

        for tur in turlar:
            miktar = self.q / self.tur_uzunlugu(tur)
            for k in range(len(tur) - 1):
                a = tur[k]
                b = tur[k + 1]
                self.feromon[a][b] += miktar
                self.feromon[b][a] += miktar

    def calistir(self):
        en_iyi_tur = None
        en_iyi_uzunluk = float("inf")
        gecmis = []

        for iterasyon in range(self.iterasyon_sayisi):
            turlar = []
            for karinca in range(self.karinca_sayisi):
                tur = self.tur_olustur()
                turlar.append(tur)
                uzunluk = self.tur_uzunlugu(tur)
                if uzunluk < en_iyi_uzunluk:
                    en_iyi_uzunluk = uzunluk
                    en_iyi_tur = tur

            self.feromon_guncelle(turlar)
            gecmis.append(en_iyi_uzunluk)

        return en_iyi_tur, en_iyi_uzunluk, gecmis