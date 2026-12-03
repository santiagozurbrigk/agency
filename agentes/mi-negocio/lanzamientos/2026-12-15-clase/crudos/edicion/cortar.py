# -*- coding: utf-8 -*-
"""Rehace edicion.json. Las palabras dicen DONDE hay voz; la energia dice cuanto
silencio hay entre dos palabras. Asi no se cuela ruido de sala ni quedan pausas
escondidas adentro de un tramo (Whisper a veces estira el fin de una palabra)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
import numpy as np
from audio import leer
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'
PASO = 0.02
SILENCIO_MAX, AIRE_ANTES, AIRE_DESPUES = 0.35, 0.08, 0.12
TOPE_PALABRA = 0.60          # ninguna palabra dura mas que esto a los fines del corte

def energia(x):
    n = int(PASO*16000); m = len(x)//n
    return 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)

def procesar(base):
    carp = REELS + base + '/'
    pj = json.load(open(carp + 'palabras.json'))
    pal, dur = pj['palabras'], pj['duracion']
    if not pal: return 0, dur, 0
    e = energia(leer(carp + 'toma.mp4'))
    piso = float(np.percentile(e, 10))
    # nivel de voz: la mediana de los cuadros que caen dentro de una palabra
    dentro = np.concatenate([e[int(w['s']/PASO): max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+TOPE_PALABRA)/PASO))]
                             for w in pal]) if pal else np.array([piso])
    umbral = max(piso + 8, float(np.median(dentro)) - 28)

    def callado(a, b):
        """El silencio contiguo mas largo entre a y b, en segundos."""
        i, j = int(a/PASO), min(len(e), int(b/PASO))
        if j <= i: return 0.0
        tramo = e[i:j] <= umbral
        mejor = act = 0
        for v in tramo:
            act = act + 1 if v else 0
            mejor = max(mejor, act)
        return mejor * PASO

    grupos, actual = [], [pal[0]]
    for ant, w in zip(pal, pal[1:]):
        fin = min(ant['e'], ant['s'] + TOPE_PALABRA, w['s'])
        if callado(fin, w['s']) > SILENCIO_MAX: grupos.append(actual); actual = [w]
        else: actual.append(w)
    grupos.append(actual)

    seg = []
    for g in grupos:
        ini = max(0.0, g[0]['s'] - AIRE_ANTES)
        # el final se recorta hasta el ultimo cuadro con voz, sin pasarse de la palabra
        tope = min(dur, g[-1]['s'] + max(0.35, min(g[-1]['e'] - g[-1]['s'], 1.2)))
        i, j = int(g[-1]['s']/PASO), min(len(e), int(tope/PASO))
        hay = np.where(e[i:j] > umbral)[0]
        fin = (i + hay[-1] + 1)*PASO if len(hay) else tope
        seg.append({"in": round(ini, 2), "out": round(min(dur, fin + AIRE_DESPUES), 2), "_w": g})
    salida = [{"n": i+1, "in": s['in'], "out": s['out'],
               "texto": " ".join(w['w'] for w in s['_w'])} for i, s in enumerate(seg)]
    json.dump({"toma": "toma.mp4", "segmentos": salida,
               "planos": [{"cue": None, "t": 0, "plano": "cam", "por": "arranque"}],
               "zooms": [], "hook": None, "cta": None},
              open(carp + 'edicion.json', 'w'), ensure_ascii=False, indent=1)
    with open(carp + 'tramos.txt', 'w') as f:
        for i, s in enumerate(seg):
            f.write(f"## {i+1}  {s['in']:.2f}-{s['out']:.2f}\n")
            f.write(" ".join(f"[{w['s']:.2f}] {w['w']}" for w in s['_w']) + "\n\n")
    return len(salida), dur, sum(s['out']-s['in'] for s in salida)

if __name__ == '__main__':
    td = tq = 0
    for base in sorted(os.listdir(REELS)):
        if not os.path.exists(REELS+base+'/palabras.json'): continue
        n, d, q = procesar(base); td += d; tq += q
        print(f"{base[:46]:<48}{n:>4} tramos  {d:6.0f}s -> {q:6.0f}s", flush=True)
    print(f"\nTOTAL  {td/60:.0f} min -> {tq/60:.0f} min")
