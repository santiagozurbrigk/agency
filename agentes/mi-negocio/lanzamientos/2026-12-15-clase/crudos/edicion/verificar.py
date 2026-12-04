# -*- coding: utf-8 -*-
"""Escucha cada corte ya renderizado y lo compara con lo que deberia decir.

Es el unico control que sirve de verdad: transcribir el archivo final, no la toma.
Busca tres cosas: frases repetidas (quedaron dos tomas), frases de direccion que se
colaron, y texto que deberia estar y no aparece.
"""
import sys, os, json, re, time, unicodedata, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
from audio import leer
from faster_whisper import WhisperModel
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'
DIRECCION = ['volvemos', 'volvamos', 'bajamos', 'un poco mas', 'lo vemos ahi', 'podemos hacer',
             'gracias por ver', 'suscribete', 'bajamos el ruido', 'ahi vamos']

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9ñ ]', ' ', t)).strip()

if __name__ == '__main__':
    mod = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    for corte in sorted(glob.glob(REELS + '*/*-corte*.mp4')):
        base = os.path.basename(os.path.dirname(corte))
        salida = corte.replace('.mp4', '-oido.json')
        if os.path.exists(salida):
            dicho = json.load(open(salida))['texto']
        else:
            t0 = time.time()
            segs, _ = mod.transcribe(leer(corte), language="es", vad_filter=False,
                                     condition_on_previous_text=False)
            dicho = " ".join(s.text.strip() for s in segs).strip()
            json.dump({"texto": dicho}, open(salida, 'w'), ensure_ascii=False, indent=1)
        n = norm(dicho); pal = n.split()
        problemas = []
        # 1. frases de direccion
        for d in DIRECCION:
            if d in n: problemas.append(f"direccion: «{d}»")
        # 2. repeticiones: cinco palabras seguidas que aparecen dos veces
        vistos = {}
        for i in range(len(pal) - 4):
            k = ' '.join(pal[i:i+5])
            if k in vistos and i - vistos[k] > 5: problemas.append(f"repetido: «{k}»")
            vistos.setdefault(k, i)
        # 3. lo que deberia decir y no aparece
        ed = json.load(open(REELS + base + '/edicion.json'))
        for s in ed['segmentos']:
            t = norm(s['texto'])
            if len(t.split()) < 6: continue
            trozo = ' '.join(t.split()[2:7])          # 5 palabras del medio del arranque
            if trozo and trozo not in n: problemas.append(f"falta: «{trozo}»")
        etiqueta = os.path.basename(corte).replace('.mp4', '')
        if problemas:
            print(f"\n!! {etiqueta}")
            for p in dict.fromkeys(problemas): print("     " + p)
        else:
            print(f"ok {etiqueta[:60]:<62} {len(pal)} palabras", flush=True)
    print('FIN-VERIFICAR', flush=True)
