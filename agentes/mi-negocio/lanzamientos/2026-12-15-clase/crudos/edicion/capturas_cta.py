# -*- coding: utf-8 -*-
"""Corta las capturas de prueba antes de que arranque el CTA.

La revision marco cuatro anuncios donde la captura se queda encima del CTA: en
el 17 y el 22 el dashboard sigue durante «el martes 15 a las 18 horas», y en el
27 y el 31 el panel queda 16 y 13 segundos seguidos, tapando todo el arranque
del CTA.

Las capturas de REGALO no entran en esto: el guion las pide justo ahi («abre los
regalos en el iPad y, mientras nombra cada uno, lo muestra a camara»). Lo que
sobra es la prueba —panel, dashboard, testimonio— que ya hizo su trabajo.

El CTA se ubica por la palabra «martes» en la ultima mitad del anuncio, no por
un segundo escrito a mano, asi que sigue valiendo si se rehace el corte.

    python3 -I capturas_cta.py [--aplicar]
"""
import json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = os.environ.get('CRUDOS', D) + 'reels/'
AIRE = 0.3          # cuanto antes del CTA se va la captura
REGALO = re.compile(r'regalo', re.I)


def arranque_cta(carp):
    """El segundo (sin acelerar) en que dice «martes», ya en tiempo del editado."""
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    ed = json.load(open(carp + 'edicion.json'))
    reloj, mapa = 0.0, []
    for s in ed['segmentos']:
        for w in pal:
            if w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05:
                mapa.append((w['w'], reloj + w['s'] - s['in']))
        reloj += s['out'] - s['in']
    for i, (w, t) in enumerate(mapa):
        if re.match(r'martes', w, re.I) and i > len(mapa) * 0.4:
            return t
    return None


if __name__ == '__main__':
    aplicar = '--aplicar' in sys.argv
    for base in sorted(os.listdir(REELS)):
        carp = REELS + base + '/'
        if not os.path.exists(carp + 'composicion.json'):
            continue
        cta = arranque_cta(carp)
        if cta is None:
            continue
        cfg = json.load(open(carp + 'composicion.json'))
        tocadas = []
        for c in cfg.get('capturas', []):
            if REGALO.search(os.path.basename(c['img'])):
                continue
            if c['out'] > cta - AIRE:
                antes = c['out']
                c['out'] = round(max(c['in'] + 1.2, cta - AIRE), 3)
                tocadas.append((os.path.basename(c['img']), antes, c['out']))
        if tocadas:
            if aplicar:
                json.dump(cfg, open(carp + 'composicion.json', 'w'), ensure_ascii=False, indent=1)
            print(f"{base[:34]:<36} CTA en {cta:.1f}s")
            for n, a, z in tocadas:
                print(f"    {n:<22} {a:6.2f} -> {z:6.2f}  (le saco {a - z:.1f}s)")
    print('\nAPLICADO' if aplicar else '\npropuesta (sin --aplicar no toca nada)')
