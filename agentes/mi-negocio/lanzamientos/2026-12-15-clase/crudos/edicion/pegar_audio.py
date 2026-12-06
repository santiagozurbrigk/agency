# -*- coding: utf-8 -*-
"""Pega los WAV de los tramos dejando cada uno en su largo exacto.

Remotion devuelve 16 muestras de mas por tramo (1.920.016 en vez de 1.920.000
para 1200 cuadros a 30 fps). Son 0,33 ms, pero se apilan tramo tras tramo y es
exactamente la clase de deriva que ya nos corrio la voz cuatro decimas cuando
pegabamos tramos con AAC. Cada tramo se recorta a (cuadros / fps) * frecuencia.

    python3 -I pegar_audio.py <salida.wav> <fps> <cuadros:wav> [cuadros:wav ...]
"""
import sys, wave


def main(destino, fps, tramos):
    sal = None
    for arg in tramos:
        cuadros, ruta = arg.split(':', 1)
        with wave.open(ruta) as w:
            par = w.getparams()
            exacto = round(int(cuadros) * par.framerate / fps)
            if w.getnframes() < exacto:
                raise SystemExit(f'{ruta}: faltan muestras ({w.getnframes()} < {exacto})')
            datos = w.readframes(exacto)
        if sal is None:
            sal = wave.open(destino, 'wb')
            sal.setparams(par)
        sal.writeframes(datos)
        print(f'  {ruta}: {exacto} muestras ({exacto / par.framerate:.4f}s)')
    sal.close()
    with wave.open(destino) as w:
        print(f'{destino}: {w.getnframes()} muestras = {w.getnframes()/w.getframerate():.4f}s')


if __name__ == '__main__':
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3:])
