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
import plan_adq, panelar, regalos, flotante

ANTES, SOMBRA, AIRE, MARGEN = 0.15, 36, 40, 4
ANCHO_TOPE, ANCHO_BAJO, Y_BAJO = 700, 880, 620
RAIZ_REGALOS = '/tmp/claude-0/-home-user-agency/820c4602-69d9-56db-a8ae-b79c2d679f09/scratchpad/regalos/'

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ,]', '', t)

def corte_de(base):
    import glob
    return sorted(glob.glob(D + f'reels/{base}/*-corte*.mp4'))[0]

def cabeza_en(corte, t):
    """en que fila arranca la cabeza, en el segundo t del corte"""
    sal = '/tmp/_cab.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(round(t,2)),'-i',corte,
                    '-frames:v','1','-q:v','4', sal], check=True)
    a = np.array(Image.open(sal).convert('L')).astype(np.int16)
    H, W = a.shape
    centro = a[:, int(W*0.25):int(W*0.75)]
    fondo = np.median(centro[:int(H*0.12)])
    filas = (np.abs(centro - fondo) > 28).sum(1)
    umbral = max(30, int(centro.shape[1]*0.06))
    y = next((k for k in range(H) if filas[k:k+8].min() > umbral), None)
    return y, W, H

def colocar(origen, destino, cabeza, W):
    """elige ancho y fila segun donde este la cabeza, y deja la tarjeta lista"""
    im = Image.open(origen); ratio = im.width / im.height
    if cabeza and cabeza >= 430:                       # sentado: entra arriba
        ancho = int(min(ANCHO_TOPE, (cabeza - AIRE - SOMBRA - MARGEN) * ratio))
        y = MARGEN
    else:                                              # de pie: debajo de la cara
        ancho = ANCHO_BAJO
        y = Y_BAJO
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

def hasta_fin(bordes, t, tope=11):
    return round(min(next((b for b in bordes if b > t + 0.2), t + tope) - 0.02, t + tope), 3)

def armar(base):
    pref = base[:2]
    carp = D + 'reels/' + base + '/'
    os.makedirs(carp + 'caps', exist_ok=True)
    q, bordes, dur = reloj(base)
    corte = corte_de(base)
    caps, notas = [], []

    def agregar(origen, t0, etiqueta, whoosh=False):
        cab, W, H = cabeza_en(corte, t0 + 0.5)
        destino = carp + 'caps/' + etiqueta + '.png'
        y = colocar(origen, destino, cab, W)
        c = {"img": destino, "in": round(max(0, t0 - ANTES), 3),
             "out": hasta_fin(bordes, t0), "y": y}
        if whoosh: c["whoosh"] = True
        caps.append(c)
        notas.append(f"{etiqueta}: cabeza y={cab} -> {'arriba' if y == MARGEN else 'bajo la cara'}")

    # 1. testimonios de alumnos, anclados a la cifra como la dice
    for cifra in plan_adq.TESTIMONIOS.get(pref, []):
        if cifra in plan_adq.SIN_PERMISO:
            notas.append(f"testimonio {cifra}: SALTEADO (necesita permiso y tapar la marca)"); continue
        arch = plan_adq.POR_CIFRA.get(cifra)
        if not arch or not os.path.exists(arch):
            notas.append(f"testimonio {cifra}: sin archivo"); continue
        objetivo = norm(cifra)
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
