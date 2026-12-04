# -*- coding: utf-8 -*-
"""Arma edicion.json y palabras.json a partir de los bloques de voz y las decisiones.

Un tramo = un bloque de voz entero, salvo cuando hay que recortarlo porque la cola
la volvio a decir un bloque posterior. El recorte se ancla en el texto, no en un
numero: se busca la frase y se corta en el borde de su ultima palabra, y se avisa
si la pausa en ese punto es demasiado corta para que el empalme no se note.
"""
import json, os, re, sys, unicodedata, glob

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = D + 'reels/'
PRE, POST = 0.12, 0.20
PAUSA_MINIMA = 0.16

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ ]', '', re.sub(r'\s+', ' ', t)).strip()

def buscar(pal, frase):
    """todas las apariciones de la frase en la lista de palabras, como (primera, ultima)"""
    objetivo = norm(frase).replace(' ', '')
    halla = []
    for i in range(len(pal)):
        acum = ''
        for j in range(i, min(i + 14, len(pal))):
            acum += norm(pal[j]['t']).replace(' ', '')
            if acum == objetivo: halla.append((i, j)); break
            if not objetivo.startswith(acum): break
    return halla

def construir(base, dec, avisos):
    carp = REELS + base + '/'
    bl = {b['n']: b for b in json.load(open(carp + 'bloques.json'))}
    pb = {p['n']: p['palabras'] for p in json.load(open(carp + 'palabras-bloques.json'))}
    if 'quedan' in dec:
        quitar = set(bl) - set(dec['quedan'])
        faltan = set(dec['quedan']) - set(bl)
        if faltan: avisos.append(f"{base}: bloques inexistentes en 'quedan': {sorted(faltan)}")
    else:
        quitar = set(dec.get('quitar', []))
    rec = {int(k): v for k, v in dec.get('recortar', {}).items()}
    segs, pal_out = [], []
    for n in sorted(bl):
        if n in quitar: continue
        b, pal = bl[n], pb[n]
        a, z = b['in'] - PRE, b['out'] + POST
        if n in rec:
            r = rec[n]
            cual = r.get('ocurrencia')
            if 'in_desde' in r:
                h = buscar(pal, r['in_desde'])
                if cual: h = h[cual-1:cual]
                if len(h) != 1: avisos.append(f"{base} bloque {n}: 'in_desde' {r['in_desde']!r} aparece {len(h)} veces"); return None, None
                i = h[0][0]
                a = pal[i]['s'] - PRE
                if i: 
                    hueco = pal[i]['s'] - pal[i-1]['e']
                    if hueco < PAUSA_MINIMA: avisos.append(f"{base} bloque {n}: pausa de solo {hueco:.2f}s antes de {r['in_desde']!r}")
            if 'out_tras' in r:
                h = buscar(pal, r['out_tras'])
                if cual: h = h[cual-1:cual]
                if len(h) != 1: avisos.append(f"{base} bloque {n}: 'out_tras' {r['out_tras']!r} aparece {len(h)} veces"); return None, None
                j = h[0][1]
                z = pal[j]['e'] + POST
                if j + 1 < len(pal):
                    hueco = pal[j+1]['s'] - pal[j]['e']
                    if hueco < PAUSA_MINIMA: avisos.append(f"{base} bloque {n}: pausa de solo {hueco:.2f}s despues de {r['out_tras']!r}")
        a = max(0.0, a)
        dentro = [w for w in pal if w['e'] > a and w['s'] < z]
        segs.append({"n": len(segs) + 1, "bloque": n, "in": round(a, 3), "out": round(z, 3),
                     "texto": " ".join(w['t'] for w in dentro)})
        pal_out += [{"t": w['t'], "s": w['s'], "e": min(w['e'], z)} for w in dentro]
    return segs, pal_out

if __name__ == '__main__':
    dec_all = json.load(open(D + 'decisiones-bloques.json'))
    pedidos = sys.argv[1:]
    avisos = []
    for base in sorted(os.listdir(REELS)):
        pref = base[:2]
        if pref not in dec_all: continue
        if pedidos and pref not in pedidos: continue
        if not os.path.exists(REELS + base + '/palabras-bloques.json'):
            avisos.append(f"{base}: falta palabras-bloques.json"); continue
        segs, pal = construir(base, dec_all[pref], avisos)
        if segs is None: continue
        carp = REELS + base + '/'
        json.dump({"toma": "toma.mp4", "segmentos": segs}, open(carp + 'edicion.json', 'w'), ensure_ascii=False, indent=1)
        json.dump({"palabras": pal}, open(carp + 'palabras.json', 'w'), ensure_ascii=False, indent=1)
        dur = sum(s['out'] - s['in'] for s in segs)
        print(f"\n### {base}   {len(segs)} tramos · {dur:.1f}s")
        for s in segs:
            print(f"  {s['n']:>2} (b{s['bloque']:>3}) {s['in']:>7.2f}-{s['out']:>7.2f}  {s['texto']}")
    if avisos:
        print("\n!!! AVISOS")
        for a in avisos: print("  " + a)
