# -*- coding: utf-8 -*-
"""Cuanto silencio hay en la cabeza y en la cola de cada tramo.

Dos medidas distintas, porque no coinciden: lo que dice Whisper (el borde de la
primera y la ultima palabra) y lo que dice la energia del audio. Whisper estira el
final de una palabra para tapar la pausa, asi que para la cola manda la energia.
"""
import json, os, sys, glob
sys.path.insert(0, 'v2')
import numpy as np
from audio import leer
PASO = 0.01

def envolvente(toma):
    x = leer(toma)
    n = int(PASO*16000); m = len(x)//n
    return 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)

def umbral_de(e, pal):
    dentro = np.concatenate([e[int(w['s']/PASO):max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+0.6)/PASO))]
                             for w in pal])
    return float(np.median(dentro)) - 22

def borde(e, umbral, t, hacia, limite):
    """desde t, busca donde la voz arranca (hacia=-1) o se apaga (hacia=+1)"""
    i = int(t/PASO); n = len(e)
    quieto = 0
    while 0 <= i < n:
        if e[i] <= umbral:
            quieto += 1
            if quieto*PASO >= 0.08: return max(0.0, (i - hacia*8)*PASO)
        else:
            quieto = 0
        i += hacia
        if abs(i*PASO - t) > limite: break
    return t

base = [b for b in sorted(os.listdir('reels')) if b.startswith(sys.argv[1])][0]
carp = 'reels/' + base + '/'
ed = json.load(open(carp + 'edicion.json'))
pal_all = json.load(open(carp + 'palabras.json'))['palabras']
e = envolvente(carp + 'toma.mp4')
umbral = umbral_de(e, pal_all)
print(f"{base}\numbral de voz: {umbral:.0f} dB\n")
print(f"{'tr':>3} {'cabeza':>18}   {'cola':>20}   texto")
tot_c = tot_q = 0.0
for s in ed['segmentos']:
    dentro = [w for w in pal_all if w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05]
    if not dentro:
        print(f"{s['n']:>3}   SIN PALABRAS ({s['out']-s['in']:.2f}s)"); continue
    p0, p1 = dentro[0], dentro[-1]
    voz_in  = borde(e, umbral, p0['s'], -1, 1.5)
    voz_out = borde(e, umbral, p1['s'], +1, 2.5)
    cab = voz_in - s['in']
    col = s['out'] - voz_out
    tot_c += max(0, cab); tot_q += max(0, col)
    print(f"{s['n']:>3} {cab:>6.2f}s antes de hablar   {col:>6.2f}s despues de cerrar   {s['texto'][:46]}")
print(f"\nsilencio total: {tot_c:.1f}s en las cabezas + {tot_q:.1f}s en las colas = {tot_c+tot_q:.1f}s "
      f"sobre {sum(x['out']-x['in'] for x in ed['segmentos']):.1f}s")
