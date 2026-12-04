# -*- coding: utf-8 -*-
"""Revisa cada empalme: la cola de un tramo contra la cabeza del siguiente.

Es donde se esconde la toma repetida que ningun otro control ve: arranco la frase,
me corte, y la volvi a empezar. La transcripcion de corrido la colapsa y no se nota.
"""
import json, os, re, glob, unicodedata
REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9ñ ]', ' ', t)).strip().split()

hallazgos = 0
for ed_p in sorted(glob.glob(REELS + '*/edicion.json')):
    base = os.path.basename(os.path.dirname(ed_p))
    segs = json.load(open(ed_p))['segmentos']
    for a, b in zip(segs, segs[1:]):
        cola, cabeza = norm(a['texto']), norm(b['texto'])
        mejor = 0
        for k in range(min(10, len(cola), len(cabeza)), 2, -1):
            if cola[-k:] == cabeza[:k]: mejor = k; break
        if not mejor:                                  # parecido, no identico
            for k in range(min(8, len(cola), len(cabeza)), 3, -1):
                igual = sum(1 for x, y in zip(cola[-k:], cabeza[:k]) if x == y)
                if igual >= k - 1: mejor = k; break
        if mejor:
            hallazgos += 1
            print(f"\n!! {base[:42]}  tramos {a['n']}→{b['n']} (bloques {a['bloque']}→{b['bloque']}) "
                  f"repiten {mejor} palabras")
            print(f"     cola:   …{' '.join(cola[-mejor-3:])}")
            print(f"     cabeza: {' '.join(cabeza[:mejor+5])}…")
print(f"\n{hallazgos} empalmes con repeticion, sobre {sum(len(json.load(open(p))['segmentos'])-1 for p in glob.glob(REELS+'*/edicion.json'))} empalmes")
