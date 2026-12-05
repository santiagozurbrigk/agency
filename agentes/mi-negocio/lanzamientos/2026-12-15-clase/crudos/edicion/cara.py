# -*- coding: utf-8 -*-
"""Dónde empieza y dónde termina la cara, por tono de piel.

Medir la cabeza por diferencia contra el fondo falla donde el fondo no es liso: en el
set de podcast hay estantes y plantas, y el detector devolvia una fila altisima. El tono
de piel no depende del fondo.
"""
import numpy as np
from PIL import Image

def piel(a):
    R, G, B = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    mx, mn = a.max(2).astype(int), a.min(2).astype(int)
    return ((R > 95) & (G > 40) & (B > 20) & (mx - mn > 15) &
            (np.abs(R - G) > 15) & (R > G) & (R > B))

def cara(path, margen=0.22):
    """(arriba, abajo) de la cara en filas, o (None, None). Mira la franja central."""
    a = np.array(Image.open(path).convert('RGB'))
    H, W = a.shape[:2]
    centro = piel(a[:, int(W*margen):int(W*(1-margen))])
    filas = centro.sum(1)
    ancho = centro.shape[1]
    hay = filas > max(12, ancho * 0.04)
    if not hay.any(): return None, None, H
    # la mancha mas alta y ancha: la cara (las manos son mas chicas y estan mas abajo)
    tramos, k = [], 0
    while k < H:
        if hay[k]:
            j = k
            while j < H and hay[j]: j += 1
            tramos.append((k, j, filas[k:j].max()))
            k = j
        else: k += 1
    if not tramos: return None, None, H
    arriba, abajo, _ = max(tramos, key=lambda t: (t[2], -(t[0])))
    return int(arriba), int(abajo), H


def caja(path):
    """Caja de la cabeza: (arriba, abajo, izq, der, W, H).

    La cabeza es la mancha de piel mas alta que tenga algo de alto; para el ancho
    alcanza con la frente. Los brazos y las manos quedan afuera porque estan mas abajo.
    """
    a = np.array(Image.open(path).convert('RGB'))
    H, W = a.shape[:2]
    m = piel(a)
    filas = m.sum(1)
    hay = filas > max(12, W*0.02)
    tramos, k = [], 0
    while k < H:
        if hay[k]:
            j = k
            while j < H and hay[j]: j += 1
            if j - k >= 60: tramos.append((k, j))
            k = j
        else:
            k += 1
    if not tramos: return None
    arriba, abajo = tramos[0]
    cols = m[arriba:abajo].sum(0)
    ocupadas = np.where(cols > (abajo - arriba)*0.12)[0]
    if not len(ocupadas): return None
    return arriba, abajo, int(ocupadas[0]), int(ocupadas[-1]), W, H
