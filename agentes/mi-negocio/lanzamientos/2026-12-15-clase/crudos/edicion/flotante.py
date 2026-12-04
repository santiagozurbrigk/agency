# -*- coding: utf-8 -*-
"""Convierte una captura en una tarjeta que flota: esquinas redondeadas y sombra.

Deja 36 px de sombra a cada lado, igual que el panel de Manu, porque componer.py
centra la tarjeta restando ese margen.
"""
from PIL import Image, ImageDraw, ImageFilter
import sys, os

MARGEN, RADIO, DESENFOQUE, BAJADA = 36, 18, 22, 10

def flotante(entrada, salida, ancho):
    im = Image.open(entrada).convert('RGBA')
    alto = round(im.height * ancho / im.width)
    im = im.resize((ancho, alto), Image.LANCZOS)
    # esquinas redondeadas
    mascara = Image.new('L', (ancho, alto), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, ancho-1, alto-1], RADIO, fill=255)
    tarjeta = Image.new('RGBA', (ancho, alto), (0, 0, 0, 0))
    tarjeta.paste(im, (0, 0), mascara)
    # sombra
    lienzo = Image.new('RGBA', (ancho + MARGEN*2, alto + MARGEN*2), (0, 0, 0, 0))
    sombra = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle(
        [MARGEN, MARGEN + BAJADA, MARGEN + ancho - 1, MARGEN + alto - 1 + BAJADA], RADIO,
        fill=(0, 0, 0, 115))
    sombra = sombra.filter(ImageFilter.GaussianBlur(DESENFOQUE))
    lienzo.alpha_composite(sombra)
    lienzo.alpha_composite(tarjeta, (MARGEN, MARGEN))
    lienzo.save(salida)
    return lienzo.size

if __name__ == '__main__':
    print(flotante(sys.argv[1], sys.argv[2], int(sys.argv[3])))
