# -*- coding: utf-8 -*-
"""Arma composicion.json de un anuncio: testimonios, panel y roadmaps de regalo.

Dónde va cada captura depende de dónde tenga la cabeza en ese momento, y eso cambia
creativo a creativo y hasta dentro de uno. Si hay lugar arriba de la cabeza, flota ahi;
si está de pie y la cabeza arranca muy arriba, va debajo de la cara, donde no la tapa.
"""
import json, os, re, sys, subprocess, unicodedata
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, D)
import plan_adq, panelar, regalos, flotante, cabeza

ANTES, SOMBRA, AIRE, MARGEN = 0.15, 36, 40, 4
ANCHO_TOPE, ANCHO_BAJO = 700, 940
ANCHO_MINIMO = 455    # mas chica que esto no se lee
RATIO_REF = 1.47      # el dashboard de testimonio, la tarjeta mas alta que usamos
BAJO_MENTON = 25      # cuanto despega la tarjeta del menton cuando va abajo
TOPE_SUBTITULO = 1250 # el subtitulo arranca cerca de 1270
RAIZ_REGALOS = '/tmp/claude-0/-home-user-agency/820c4602-69d9-56db-a8ae-b79c2d679f09/scratchpad/regalos/'

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ,]', '', t)

def corte_de(base):
    import glob
    return sorted(glob.glob(D + f'reels/{base}/*-corte*.mp4'))[0]

# la medicion ya esta hecha y guardada: una sola por creativo, la tipica
_medidas = json.load(open(D + 'cabezas-adq.json')) if os.path.exists(D + 'cabezas-adq.json') else {}
_mentones = json.load(open(D + 'mentones-adq.json')) if os.path.exists(D + 'mentones-adq.json') else {}
_fondos = {}

def cabeza_en(corte, t):
    """Donde arranca la cabeza y donde termina el menton, medido a mano.

    Los dos detectores automaticos que probe fallan en este material. El de resta
    de fondo porque Manu casi no se mueve: la mediana temporal lo incluye a el y la
    resta da cero sobre su cuerpo (en el 18 daba 610 con la cabeza en 215). El de
    color de piel porque el sweater beige y la mesa de madera pasan el test. Asi que
    la medida esta tomada con regla sobre los momentos reales de cada captura, la mas
    conservadora de cada creativo: la cabeza mas alta y el menton mas bajo.
    """
    pref = os.path.basename(os.path.dirname(corte))[:2]
    if pref in _medidas:
        return _medidas[pref], _mentones.get(pref, _medidas[pref] + 240), 1080, 1920
    if corte not in _fondos: _fondos[corte] = cabeza.tipica(corte)
    cab, W, H = _fondos[corte]
    return cab, cab + 240, W, H

def colocar(origen, destino, cab, menton, W, arriba_todas):
    """elige ancho y fila segun donde este la cabeza, y deja la tarjeta lista

    La decision arriba/abajo se toma una sola vez por creativo (arriba_todas), no
    captura por captura: si no, en un mismo video el panel (ancho y bajo) flotaba
    sobre la cabeza y los dashboards iban debajo de la cara, y se notaba.
    """
    im = Image.open(origen); ratio = im.width / im.height
    arriba = int((cab - AIRE - SOMBRA - MARGEN) * ratio) if cab else 0
    if arriba_todas:
        # flotando sobre la cabeza, que es lo aprobado
        ancho, y = min(ANCHO_TOPE, arriba), MARGEN
    else:
        # de pie la cabeza arranca muy arriba y no entra nada legible encima, asi que
        # va debajo del menton, donde no le tapa la cara ni llega al subtitulo
        y = menton + BAJO_MENTON
        alto = TOPE_SUBTITULO - y - SOMBRA*2
        ancho = min(ANCHO_BAJO, int(alto * ratio))
    ancho = max(360, min(ancho, W - 80))
    flotante.flotante(origen, destino, ancho)
    return y

def reloj(base):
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

MIN_CAPTURA = 2.6   # con 0,35 s de fundido a cada lado, menos que esto no se llega a ver

def hasta_fin(bordes, t, tope=11):
    fin = min(next((b for b in bordes if b > t + 0.2), t + tope) - 0.02, t + tope)
    return round(max(fin, t + MIN_CAPTURA), 3)

def armar(base):
    pref = base[:2]
    carp = D + 'reels/' + base + '/'
    os.makedirs(carp + 'caps', exist_ok=True)
    q, bordes, dur = reloj(base)
    corte = corte_de(base)
    caps, notas = [], []

    pedidas = []   # primero se anotan todas, recien despues se colocan

    def agregar(origen, t0, etiqueta, whoosh=False):
        pedidas.append((origen, t0, etiqueta, whoosh))
        c = {"img": carp + 'caps/' + etiqueta + '.png',
             "in": round(max(0, t0 - ANTES), 3), "out": hasta_fin(bordes, t0), "y": 0}
        if whoosh: c["whoosh"] = True
        caps.append(c)

    def colocar_todas():
        if not pedidas: return
        cab, menton, W, H = cabeza_en(corte, pedidas[0][1] + 0.5)
        # Arriba o abajo lo decide el encuadre del creativo, con la tarjeta mas alta
        # que usamos (el dashboard de testimonio), no las que a este le hayan tocado:
        # si no, el 28, que no lleva dashboard, quedaba arriba y chico mientras todos
        # sus hermanos de pizarra iban abajo.
        arriba = int((cab - AIRE - SOMBRA - MARGEN) * RATIO_REF) >= ANCHO_MINIMO
        for (origen, t0, etiqueta, _), c in zip(pedidas, caps):
            c['y'] = colocar(origen, c['img'], cab, menton, W, arriba)
            notas.append(f"{etiqueta}: cabeza y={cab} menton y={menton} -> "
                         f"{'arriba' if arriba else 'bajo la cara'} (y={c['y']})")

    # 1. testimonios de alumnos, anclados a la cifra como la dice
    for cifra in plan_adq.TESTIMONIOS.get(pref, []):
        if cifra in plan_adq.SIN_PERMISO:
            notas.append(f"testimonio {cifra}: SALTEADO (necesita permiso y tapar la marca)"); continue
        arch = plan_adq.POR_CIFRA.get(cifra)
        if not arch or not os.path.exists(arch):
            notas.append(f"testimonio {cifra}: sin archivo"); continue
        objetivo = norm(plan_adq.ANCLA.get((pref, cifra), cifra))
        t0 = next((w['s'] for w in q if norm(w['w']) == objetivo), None)
        if t0 is None:
            notas.append(f"testimonio {cifra}: no lo dice asi en la grabacion"); continue
        agregar(arch, t0, 'testimonio-' + cifra.replace(',', '-'), whoosh=True)

    # 2. el panel de Manu
    r, _ = panelar.proponer(base)
    if r and r[0] is not None:
        agregar(D + 'comp/panel-manu.png', r[0], 'panel', whoosh=True)
        caps[-1]['out'] = round(min(r[1], dur - 0.05), 3)

    # 3. los roadmaps de regalo, solo si no los muestra en pantalla
    if pref not in plan_adq.MUESTRA_REGALOS:
        m, _ = regalos.menciones(base)
        for n, (a, b) in sorted(m.items()):
            agregar(RAIZ_REGALOS + f'regalo-{n}.png', a, f'regalo-{n}')

    colocar_todas()
    caps.sort(key=lambda c: c['in'])
    for x, y2 in zip(caps, caps[1:]):
        if x['out'] > y2['in'] - 0.05: x['out'] = round(y2['in'] - 0.05, 3)
    caps = [c for c in caps if c['out'] - c['in'] >= 0.8]
    cfg = {"velocidad": 1.1, "golpe": False, "capturas": caps}
    json.dump(cfg, open(carp + 'composicion.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n### {base[:42]}  reel {dur}s · {len(caps)} capturas")
    for c in caps:
        print(f"    {c['in']:>6.2f}-{c['out']:>6.2f}  y={c['y']:<4} {os.path.basename(c['img'])}")
    for n in notas: print(f"    · {n}")

if __name__ == '__main__':
    pedidos = sys.argv[1:]
    for base in sorted(os.listdir(D + 'reels')):
        if 'ADQ' not in base: continue
        if pedidos and base[:2] not in pedidos: continue
        armar(base)
