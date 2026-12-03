# -*- coding: utf-8 -*-
"""Aplica decisiones.json sobre edicion.json: saca tramos y recorta bordes."""
import os, json, shutil
D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = D + 'reels/'
dec = json.load(open(D + 'decisiones.json'))
for base in sorted(os.listdir(REELS)):
    k = base[:2]
    if k not in dec: continue
    carp = REELS + base + '/'
    bruto = carp + 'edicion-bruto.json'
    if not os.path.exists(bruto): shutil.copy(carp + 'edicion.json', bruto)
    ed = json.load(open(bruto))
    d = dec[k]
    quitar = set(d.get('quitar', []))
    rec = {int(n): v for n, v in d.get('recortar', {}).items()}
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    nuevos, antes = [], sum(s['out']-s['in'] for s in ed['segmentos'])
    for s in ed['segmentos']:
        if s['n'] in quitar: continue
        s = dict(s)
        if s['n'] in rec:
            s['in'] = rec[s['n']].get('in', s['in'])
            s['out'] = rec[s['n']].get('out', s['out'])
        if s['out'] - s['in'] < 0.15: continue
        # el texto se recalcula: si recorte el borde, las palabras de afuera ya no van
        s['texto'] = " ".join(w['w'] for w in pal if s['in'] - 0.05 <= w['s'] <= s['out'] - 0.02)
        if not s['texto'].strip(): continue
        nuevos.append(s)
    for i, s in enumerate(nuevos): s['n'] = i + 1
    ed['segmentos'] = nuevos
    json.dump(ed, open(carp + 'edicion.json', 'w'), ensure_ascii=False, indent=1)
    ahora = sum(s['out']-s['in'] for s in nuevos)
    print(f"{base[:46]:<48}{len(ed['segmentos']):>3} tramos  {antes:6.1f}s -> {ahora:6.1f}s  (-{antes-ahora:.0f}s)")
