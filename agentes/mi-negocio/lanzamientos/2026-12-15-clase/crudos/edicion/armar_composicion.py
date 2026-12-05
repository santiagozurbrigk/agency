# -*- coding: utf-8 -*-
"""Arma composicion.json calculando las ventanas de cada captura desde las palabras.

Los tiempos de las capturas son del reloj del reel, asi que se mueven cada vez que se
tocan los tramos. Anclarlas a lo que dice Manu las deja bien sin rehacer nada a mano:
la captura entra cuando empieza a decir la frase y se va con el tramo.
"""
import json, os, re, sys, unicodedata
D = os.path.dirname(os.path.abspath(__file__)) + '/'
ANTES, DESPUES = 0.15, 0.10

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ ]', '', t)

def reloj(base):
    """las palabras y los limites de cada tramo, en el reloj del reel"""
    carp = D + 'reels/' + base + '/'
    ed = json.load(open(carp + 'edicion.json'))
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    q, bordes, t = [], [], 0.0
    for s in ed['segmentos']:
        for w in pal:
            if w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05:
                q.append({'w': w['w'], 's': round(t + w['s'] - s['in'], 3),
                          'e': round(t + min(w['e'], s['out']) - s['in'], 3)})
        t += s['out'] - s['in']
        bordes.append(round(t, 3))
    return q, bordes, round(t, 3)

def ventana(q, bordes, frase, hasta_fin_de_tramo=True, dur=3.0):
    p = norm(frase).split()
    N = [norm(w['w']) for w in q]
    for i in range(len(N) - len(p) + 1):
        if N[i:i+len(p)] == p:
            a = q[i]['s'] - ANTES
            if hasta_fin_de_tramo:
                b = next((x for x in bordes if x > q[i]['s'] + 0.2), q[-1]['e'])
                b = min(b - 0.02, q[i]['s'] + 12)
            else:
                b = q[i]['s'] + dur
            return round(max(0, a), 3), round(b, 3)
    return None

def armar(base, anclas, velocidad=1.1, golpe=False):
    q, bordes, dur = reloj(base)
    caps, faltan = [], []
    for img, frase, whoosh in anclas:
        v = ventana(q, bordes, frase)
        if not v: faltan.append(frase); continue
        c = {"img": img, "in": v[0], "out": v[1], "y": 4}
        if whoosh: c["whoosh"] = True
        caps.append(c)
    # que una captura no se pise con la siguiente
    for x, y in zip(caps, caps[1:]):
        if x['out'] > y['in'] - 0.05: x['out'] = round(y['in'] - 0.05, 3)
    cfg = {"velocidad": velocidad, "golpe": golpe, "capturas": caps}
    json.dump(cfg, open(D + 'reels/' + base + '/composicion.json', 'w'),
              ensure_ascii=False, indent=1)
    print(f"{base[:40]}  reel {dur}s · {len(caps)} capturas"
          + (f" · NO ENCONTRE: {faltan}" if faltan else ""))
    for c in caps: print(f"    {c['in']:>6.2f}-{c['out']:>6.2f}  {c['img'].split('/')[-1]}")
    return cfg

if __name__ == '__main__':
    base = [b for b in sorted(os.listdir(D + 'reels')) if b.startswith(sys.argv[1])][0]
    if sys.argv[1] == '07':
        armar(base, [
            ("comp/testimonios/1.7M-43.6.png",  "1,7 millones", True),
            ("comp/testimonios/9.5M-33.png",    "otro 9,5",     False),
            ("comp/testimonios/6.4M-30.5.png",  "otro 6,4",     False),
            ("comp/testimonios/10.4M-32.5.png", "de 10 millones", False),
            ("comp/regalos/regalo-1.png",       "al agente que filtra", True),
        ])
