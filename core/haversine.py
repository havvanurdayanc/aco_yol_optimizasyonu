
import math

import numpy as np

DUNYA_YARICAPI_KM = 6371.0


def haversine_km(enlem1, boylam1, enlem2, boylam2):
    
    
    e1, b1, e2, b2 = map(math.radians, [enlem1, boylam1, enlem2, boylam2])

    d_enlem = e2 - e1
    d_boylam = b2 - b1

    # Haversine formülü
    a = math.sin(d_enlem / 2) ** 2 + math.cos(e1) * math.cos(e2) * math.sin(d_boylam / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return DUNYA_YARICAPI_KM * c


def haversine_matrisi(koordinatlar):
   
    n = len(koordinatlar)
    matris = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                matris[i][j] = haversine_km(*koordinatlar[i], *koordinatlar[j])
    return matris