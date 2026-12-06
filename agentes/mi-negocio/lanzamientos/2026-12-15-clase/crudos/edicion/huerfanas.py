# -*- coding: utf-8 -*-
"""Avisa si alguna palabra quedo en el hueco entre dos tramos del corte.

El motor solo muestra las palabras que caen DENTRO de algun tramo. Una palabra
que queda en el empalme desaparece del subtitulo sin que nada lo avise, y si era
la frase que ancla un zoom o una captura, tambien se rompe eso. Paso en el 28:
una correccion corrio «Cada cliente» al hueco entre 22,21 y 22,495.

    python3 -I huerfanas.py [--arreglar]
"""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = os.environ.get('CRUDOS', D) + 'reels/'


def huerfanas(carp):
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    segs = json.load(open(carp + 'edicion.json'))['segmentos']
    fuera = []
    for w in pal:
        if not any(w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05 for s in segs):
            # el tramo mas cercano que empieza despues: ahi es donde se la ve
            destino = min((s for s in segs if s['out'] > w['s']),
                          key=lambda s: abs(s['in'] - w['s']), default=None)
            fuera.append((w, destino))
    return pal, fuera


if __name__ == '__main__':
    arreglar = '--arreglar' in sys.argv
    total = 0
    for base in sorted(os.listdir(REELS)):
        carp = REELS + base + '/'
        if not os.path.exists(carp + 'palabras.json') or not os.path.exists(carp + 'edicion.json'):
            continue
        pal, fuera = huerfanas(carp)
        if not fuera:
            continue
        total += len(fuera)
        print(f"{base[:36]:<38} {len(fuera)} palabra(s) en el hueco: "
              + ' · '.join(f"«{w['w']}» ({w['s']:.2f})" for w, _ in fuera[:6]))
        if arreglar:
            for w, destino in fuera:
                if destino is None:
                    continue
                # la palabra entra ENTERA en el tramo: no alcanza con correr el
                # arranque, porque tambien puede pasarse del final
                largo = min(max(0.12, w['e'] - w['s']), destino['out'] - destino['in'])
                w['s'] = round(min(max(destino['in'], w['s']), destino['out'] - largo), 3)
                w['e'] = round(w['s'] + largo, 3)
            json.dump({'palabras': pal}, open(carp + 'palabras.json', 'w'),
                      ensure_ascii=False, indent=1)
    print(f"\n{total} palabras en huecos" + (' · CORRIDAS al tramo siguiente' if arreglar else ''))
