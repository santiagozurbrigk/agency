# -*- coding: utf-8 -*-
"""Busca cuadros rotos sueltos en un video ya renderizado.

Dos sintomas, un mismo detector. El cuadro negro donde solo se ve el subtitulo
(porque ningun tramo lo cubre) y el cuadro partido en tiras (porque el decodificador
no llego a entregarlo entero) son los dos lo mismo: un cuadro que no se parece ni
al anterior ni al siguiente, mientras el anterior y el siguiente se parecen entre
si. Predecirlos desde edicion.json no alcanza, porque no todo hueco se ve y no
todo cuadro roto viene de un hueco.

    python3 -I buscar_rotos.py <video.mp4> [...]
"""
import subprocess, sys
import numpy as np

ANCHO, ALTO = 96, 171          # el reel es 1080x1920
SALTO = 14.0                   # cuanto tiene que despegarse del vecino
PAREJA = 7.0                   # cuanto se tienen que parecer los vecinos entre si


def cuadros(video):
    crudo = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={ANCHO}:{ALTO},format=gray',
         '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(crudo) // (ANCHO * ALTO)
    return np.frombuffer(crudo, dtype=np.uint8)[:n * ANCHO * ALTO].reshape(n, ALTO, ANCHO).astype(np.float32)


# La placa de cierre arranca con un corte duro a proposito, y el detector la
# marcaba en los 22: una por anuncio, en el segundo exacto. No es un cuadro roto.
CIERRE = 2.2


def rotos(video, fps=30.0):
    f = cuadros(video)
    if len(f) < 3:
        return [], 0
    dif = lambda a, b: np.abs(a - b).mean(axis=(1, 2))
    antes, despues = dif(f[1:-1], f[:-2]), dif(f[1:-1], f[2:])
    vecinos = dif(f[:-2], f[2:])
    # tambien el caso puro: el cuadro se queda casi negro donde la camara deberia estar
    arriba = f[1:-1, : int(ALTO * 0.6)].mean(axis=(1, 2))
    vecino_arriba = (f[:-2, : int(ALTO * 0.6)].mean(axis=(1, 2))
                     + f[2:, : int(ALTO * 0.6)].mean(axis=(1, 2))) / 2
    sospechoso = (((antes > SALTO) & (despues > SALTO) & (vecinos < PAREJA))
                  | ((vecino_arriba > 18) & (arriba < vecino_arriba * 0.45)))
    fin = len(f) / fps - CIERRE
    return ([(i + 1, round((i + 1) / fps, 2)) for i in np.where(sospechoso)[0]
             if (i + 1) / fps < fin], len(f))


if __name__ == '__main__':
    for v in sys.argv[1:]:
        import os
        malos, n = rotos(v)
        etiqueta = os.path.basename(os.path.dirname(v))[:30]
        print(f"{etiqueta:<32} {n:5d} cuadros · {len(malos):2d} rotos"
              + ("  " + " · ".join(f"{t}" for _, t in malos[:10]) if malos else ""), flush=True)
