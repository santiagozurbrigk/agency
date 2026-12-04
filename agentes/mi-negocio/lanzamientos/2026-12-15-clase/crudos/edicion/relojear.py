# -*- coding: utf-8 -*-
"""Pasa las palabras de un reel al reloj del video ya cortado, igual que lo hace el motor.
Sirve para clavar un grafico en el segundo exacto en que dice un numero."""
import json, os, re, sys, unicodedata
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'

def quedan(base):
    carp = REELS + base + '/'
    ed = json.load(open(carp + 'edicion.json'))
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    out, reloj = [], 0.0
    for s in ed['segmentos']:
        for w in pal:
            if w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05:
                out.append({'w': w['w'], 's': round(reloj + w['s'] - s['in'], 3),
                            'e': round(reloj + min(w['e'], s['out']) - s['in'], 3)})
        reloj += s['out'] - s['in']
    return out, round(reloj, 3)

if __name__ == '__main__':
    base = [b for b in sorted(os.listdir(REELS)) if b.startswith(sys.argv[1])][0]
    q, dur = quedan(base)
    patron = sys.argv[2] if len(sys.argv) > 2 else None
    print(f"{base}  ·  {len(q)} palabras  ·  {dur}s")
    if patron:
        for i, w in enumerate(q):
            if re.search(patron, w['w'], re.I):
                ctx = ' '.join(x['w'] for x in q[max(0,i-4):i+7])
                print(f"  {w['s']:>7.2f}  {w['w']:<14} …{ctx}…")
    else:
        print(' '.join(f"[{w['s']:.1f}]{w['w']}" for w in q))
