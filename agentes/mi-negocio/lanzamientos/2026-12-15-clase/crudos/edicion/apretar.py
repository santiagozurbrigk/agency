# -*- coding: utf-8 -*-
"""Aprieta los bordes de un corte que ya esta decidido, sin volver a elegir tramos.

Para el crudo 10, que se aprobo antes de que existiera la regla del pulso: lo que queda
dicho no se toca, solo se le saca el aire de las puntas y los huecos largos de adentro.
"""
import json, os, sys, glob
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import construir as C
import corregir

base = [b for b in sorted(os.listdir(D + '/reels')) if b.startswith(sys.argv[1])][0]
carp = D + '/reels/' + base + '/'
ed = json.load(open(carp + 'edicion.json'))
cru = json.load(open(carp + 'palabras.json'))['palabras']
for w in cru: w.setdefault('w', w.get('t', ''))
pal = [{'t': w['w'], 's': w['s'], 'e': w['e']} for w in cru]

e = C.envolvente(carp + 'toma.mp4')
um = C.umbral_voz(e, pal)
segs, pal_out, antes = [], [], sum(s['out'] - s['in'] for s in ed['segmentos'])
for s in ed['segmentos']:
    dentro = [w for w in pal if s['in'] - 0.02 <= w['s'] and w['e'] <= s['out'] + 0.05]
    if not dentro:
        print(f"  tramo {s['n']} sin palabras: se descarta"); continue
    cortes = C.huecos(e, um, dentro[0]['s'], dentro[-1]['e'], C.HUECO)
    piezas, resto = [], dentro
    for h0, h1 in cortes:
        izq = [w for w in resto if (w['s'] + w['e'])/2 < h0]
        resto = [w for w in resto if (w['s'] + w['e'])/2 > h1]
        if izq: piezas.append(izq)
    if resto: piezas.append(resto)
    for pieza in piezas:
        ini = max(0.0, C.borde_voz(e, um, pieza[0]['s'], -1) - C.CABEZA)
        fin = C.borde_voz(e, um, pieza[-1]['s'], +1) + C.COLA
        if fin <= ini + 0.15: continue
        quedan = [w for w in pieza if w['e'] > ini and w['s'] < fin]
        if not quedan: continue
        segs.append({"n": len(segs) + 1, "in": round(ini, 3), "out": round(fin, 3),
                     "texto": " ".join(w['t'] for w in quedan)})
        pal_out += [{"w": w['t'], "s": round(max(w['s'], ini), 3), "e": round(min(w['e'], fin), 3)}
                    for w in quedan]

ed['segmentos'] = segs
pal_out, cambios = corregir.corregir(pal_out)
json.dump(ed, open(carp + 'edicion.json', 'w'), ensure_ascii=False, indent=1)
json.dump({"palabras": pal_out}, open(carp + 'palabras.json', 'w'), ensure_ascii=False, indent=1)
ahora = sum(s['out'] - s['in'] for s in segs)
print(f"{base}\n  {antes:.1f}s -> {ahora:.1f}s  (se van {antes-ahora:.1f}s) · {len(segs)} tramos"
      f" · {len(cambios)} correcciones")
