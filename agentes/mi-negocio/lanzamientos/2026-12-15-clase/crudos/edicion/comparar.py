# -*- coding: utf-8 -*-
"""Alinea lo que deberia decir el corte con lo que de verdad se oye.

Buscar frases exactas no sirve: el guion repite sus propias frases a proposito, y
las dos transcripciones (por bloque y de corrido) escriben distinto lo mismo. Alinear
las dos secuencias si sirve: muestra que falta, que sobra y donde quedo una toma
repetida pegada a la otra.
"""
import json, os, re, glob, unicodedata, difflib

REELS = os.path.dirname(os.path.abspath(__file__)) + '/reels/'

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9ñ ]', ' ', t)).strip().split()

for oido in sorted(glob.glob(REELS + '*/*-oido.json')):
    base = os.path.basename(os.path.dirname(oido))
    dicho = norm(json.load(open(oido))['texto'])
    ed = json.load(open(REELS + base + '/edicion.json'))
    esperado = norm(' '.join(s['texto'] for s in ed['segmentos']))
    sm = difflib.SequenceMatcher(None, esperado, dicho, autojunk=False)
    iguales = sum(b.size for b in sm.get_matching_blocks())
    faltan, sobran = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('delete', 'replace') and i2-i1 >= 4: faltan.append((i1, ' '.join(esperado[i1:i2])))
        if tag in ('insert', 'replace') and j2-j1 >= 4: sobran.append((j1, ' '.join(dicho[j1:j2])))
    # toma repetida: el mismo grupo de 5 palabras dos veces muy cerca
    cerca, vistos = [], {}
    for i in range(len(dicho)-4):
        k = ' '.join(dicho[i:i+5])
        if k in vistos and 5 < i - vistos[k] <= 25: cerca.append(k)
        vistos[k] = i
    cob = iguales/max(len(esperado), 1)
    etiq = os.path.basename(oido).replace('-oido.json', '')
    estado = 'ok' if cob >= 0.93 and not cerca else '!!'
    print(f"{estado} {etiq[:58]:<60} coincide {cob*100:5.1f}%  ({len(esperado)} palabras)")
    for k in dict.fromkeys(cerca): print(f"      TOMA REPETIDA: «{k}»")
    for i, t in faltan[:4]: print(f"      no se oye (palabra {i}): «{t[:90]}»")
    for j, t in sobran[:4]: print(f"      se oye de mas (palabra {j}): «{t[:90]}»")
