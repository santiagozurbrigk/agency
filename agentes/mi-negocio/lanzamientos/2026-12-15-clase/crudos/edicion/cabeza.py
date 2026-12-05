# -*- coding: utf-8 -*-
"""En que fila arranca la cabeza, sacando el fondo.

Comparar contra el borde superior del cuadro falla donde el fondo no es liso (estantes,
plantas, pizarron), y el tono de piel tampoco sirve porque la pared naranja del set pasa
el test. Lo que si funciona: el set no se mueve y Manu si, asi que la mediana de varios
cuadros es el fondo, y lo que se despega de esa mediana es el.
"""
import os, subprocess, tempfile
import numpy as np
from PIL import Image

def fondo(video, n=12):
    dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',
                                '-of','default=nw=1:nk=1', video],
                               capture_output=True, text=True).stdout.strip())
    tmp = tempfile.mkdtemp(prefix='fondo-')
    try:
        caps = []
        for k in range(n):
            t = dur*(k+0.5)/n
            p = f'{tmp}/{k}.jpg'
            subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',video,
                            '-frames:v','1','-q:v','4', p], check=True)
            caps.append(np.array(Image.open(p).convert('L')).astype(np.int16))
        return np.median(np.stack(caps), axis=0)
    finally:
        import shutil; shutil.rmtree(tmp, ignore_errors=True)

def arranca(video, t, bg=None, franja=0.30, dif=26):
    """fila donde arranca la cabeza en el segundo t"""
    if bg is None: bg = fondo(video)
    p = '/tmp/_cab2.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',video,
                    '-frames:v','1','-q:v','4', p], check=True)
    a = np.array(Image.open(p).convert('L')).astype(np.int16)
    H, W = a.shape
    i, j = int(W*(0.5-franja/2)), int(W*(0.5+franja/2))
    d = np.abs(a[:, i:j] - bg[:, i:j]) > dif
    filas = d.sum(1); umbral = max(20, int((j-i)*0.10))
    y = next((k for k in range(H) if filas[k:k+10].min() > umbral), None)
    return y, W, H


def tipica(video, n=10):
    """La fila tipica donde arranca la cabeza, como mediana de varios momentos.

    En un solo cuadro una mano levantada queda mas arriba que la cabeza y el detector
    la toma a ella. La mediana la descarta, y de paso deja la tarjeta a la misma altura
    en todo el video, que se ve mejor que si saltara de una captura a otra.
    """
    import subprocess
    bg = fondo(video)
    dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',
                                '-of','default=nw=1:nk=1', video],
                               capture_output=True, text=True).stdout.strip())
    ys = []
    for k in range(n):
        y, W, H = arranca(video, dur*(k+0.5)/n, bg)
        if y is not None: ys.append(y)
    if not ys: return None, None, None
    return int(np.median(ys)), W, H
