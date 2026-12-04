import math

import numpy as np


def haversine_km(enlem1, boylam1, enlem2, boylam2):
    r = 6371
    enlem1 = math.radians(enlem1)
    boylam1 = math.radians(boylam1)
    enlem2 = math.radians(enlem2)
    boylam2 = math.radians(boylam2)

    d_enlem = enlem2 - enlem1
    d_boylam = boylam2 - boylam1

    a = math.sin(d_enlem / 2) ** 2 + math.cos(enlem1) * math.cos(enlem2) * math.sin(d_boylam / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return r * c


def haversine_matrisi(koordinatlar):
    n = len(koordinatlar)
    matris = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                matris[i][j] = haversine_km(koordinatlar[i][0], koordinatlar[i][1],
                                            koordinatlar[j][0], koordinatlar[j][1])
    return matris