# -*- coding: utf-8 -*-
"""Propone la ventana donde va la captura del panel de Manu.

El panel va cuando nombra SU marca y SUS numeros. La ventana arranca en la palabra
donde empieza esa frase y termina donde deja de hablar de eso. Los tiempos salen en el
reloj del reel YA CORTADO, que es sobre el que se pega el overlay, no en el de la toma.
"""
import json, os, re, sys, unicodedata

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = D + 'reels/'
# Sus numeros, los que estan en la captura. Whisper parte "3.943" en dos palabras
# ("3" y ".943"), asi que hay que buscarlos sobre varias palabras pegadas.
SUYOS = ['3943', '4000', '275', '50000', '50mil']
# donde conviene arrancar la frase
ARRANQUES = ['hoy en dia', 'hoy', 'yo', 'asi es como', 'y te lo digo', 'con ese criterio',
             'y asi es como', 'en mi marca', 'yo arranco', 'y eso', 'tengo', 'y no te pido']

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn')

def a_corte(segs):
    """funcion que pasa de tiempo de la toma a tiempo del reel cortado"""
    base, acum = [], 0.0
    for s in segs:
        base.append((s['in'], s['out'], acum)); acum += s['out'] - s['in']
    def f(t):
        for a, z, off in base:
            if a <= t <= z: return off + (t - a)
        return None
    return f, acum

def proponer(base):
    carp = REELS + base + '/'
    ed = json.load(open(carp + 'edicion.json'))
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    for x in pal: x.setdefault('w', x.get('t', ''))
    f, total = a_corte(ed['segmentos'])
    def cifra_suya(i):
        acum = ''
        for j in range(i, min(i+3, len(pal))):
            acum += re.sub(r'[^0-9a-z]', '', norm(pal[j]['w']))
            if any(acum == s for s in SUYOS): return True
            if not any(s.startswith(acum) for s in SUYOS): return False
        return False
    marcas = [i for i in range(len(pal)) if cifra_suya(i)]
    if not marcas: return None, total
    # un grupo = cifras suyas a menos de 6 s una de otra
    grupos, g = [], [marcas[0]]
    for i in marcas[1:]:
        if pal[i]['s'] - pal[g[-1]]['e'] <= 6.0: g.append(i)
        else: grupos.append(g); g = [i]
    grupos.append(g)
    # el grupo mas cargado de numeros y, si empatan, el mas tardio: el repaso completo
    # de sus numeros lo hace casi siempre al final
    g = max(grupos, key=lambda x: (len(x), x[0]))
    i0, i1 = g[0], g[-1]
    # hacia atras hasta el arranque de la frase (maximo 12 palabras)
    j = i0
    for k in range(i0, max(-1, i0-12), -1):
        if k and pal[k]['s'] - pal[k-1]['e'] > 0.30: j = k; break
        j = k
    # hacia adelante hasta que termine la frase de verdad (punto o pausa larga)
    m = i1
    while (m+1 < len(pal) and not re.search(r'[.?!]$', pal[m]['w'])
           and pal[m+1]['s'] - pal[m]['e'] < 0.60): m += 1
    t0, t1 = f(pal[j]['s']), f(pal[m]['e'])
    texto = ' '.join(w['w'] for w in pal[j:m+1])
    return (t0, t1, texto, len(grupos)), total

if __name__ == '__main__':
    pedidos = sys.argv[1:]
    for base in sorted(os.listdir(REELS)):
        if pedidos and base[:2] not in pedidos: continue
        if not os.path.exists(REELS + base + '/edicion.json'): continue
        r, total = proponer(base)
        if not r:
            print(f"{base[:40]:<42} sin cifras suyas · reel {total:.1f}s"); continue
        t0, t1, texto, ng = r
        if t0 is None or t1 is None:
            print(f"{base[:40]:<42} no pude ubicarlo"); continue
        print(f"{base[:40]:<42} panel {t0:6.2f}-{t1:6.2f} ({t1-t0:4.1f}s) de {total:5.1f}s"
              f"{'  ['+str(ng)+' grupos]' if ng > 1 else ''}\n    {texto[:200]}")
