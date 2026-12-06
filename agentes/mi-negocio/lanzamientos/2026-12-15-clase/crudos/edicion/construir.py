# -*- coding: utf-8 -*-
"""Arma edicion.json y palabras.json a partir de los bloques de voz y las decisiones.

Un tramo = un bloque de voz entero, salvo cuando hay que recortarlo porque la cola
la volvio a decir un bloque posterior. El recorte se ancla en el texto, no en un
numero: se busca la frase y se corta en el borde de su ultima palabra, y se avisa
si la pausa en ese punto es demasiado corta para que el empalme no se note.
"""
import os
import json, re, sys, unicodedata, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corregir
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/v2')
from audio import leer

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = D + 'reels/'
# El corte cae donde se apaga la voz, no donde baja el ruido de sala: el bloque de
# energia es generoso de mas y deja a Manu mirando el teleprompter antes de hablar.
# Se pueden mover por variable de entorno, para probar cuanto aguanta antes de comerse
# una consonante: CABEZA=0.03 COLA=0.035 HUECO=0.28 python3 construir.py 07
CABEZA = float(os.environ.get('CABEZA', 0.015))   # lo justo para no comerse la consonante
COLA   = float(os.environ.get('COLA',   0.02))
PRE, POST = 0.30, 0.40        # ventana holgada para elegir que palabras entran al tramo
HUECO  = float(os.environ.get('HUECO',  0.22))   # pausa adentro de un bloque que se parte
MIN_PIEZA = float(os.environ.get('MIN_PIEZA', 0.80))  # no partir si deja un pedazo mas corto
VOZ = 22                      # dB por debajo de la mediana de la voz: ahi ya no habla
PAUSA_MINIMA = 0.16
PASO = 0.01
_cache = {}

def envolvente(toma):
    """energia en dB cada 10 ms, para medir la pausa de verdad"""
    if toma not in _cache:
        x = leer(toma)
        n = int(PASO*16000); m = len(x)//n
        _cache[toma] = 20*np.log10(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-9)
    return _cache[toma]

def umbral_voz(e, pal):
    dentro = np.concatenate([e[int(w['s']/PASO):max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+0.6)/PASO))]
                             for w in pal]) if pal else e
    return float(np.median(dentro)) - VOZ

def borde_voz(e, umbral, t, hacia, limite=2.5):
    """Desde t, hasta donde arranca (hacia=-1) o se apaga (hacia=+1) la voz.

    Whisper estira el final de una palabra para tapar la pausa, asi que su borde no
    sirve para esto. Hace falta que el silencio dure 80 ms para darlo por bueno.
    """
    i = int(t/PASO); n = len(e); quieto = 0
    while 0 <= i < n and abs(i*PASO - t) <= limite:
        if e[i] <= umbral:
            quieto += 1
            if quieto*PASO >= 0.08: return max(0.0, (i - hacia*8)*PASO)
        else:
            quieto = 0
        i += hacia
    return t

def huecos(e, umbral, a, z, minimo):
    """Pausas de mas de `minimo` adentro de [a, z], como (desde, hasta)."""
    i, j = int(a/PASO), min(len(e), int(z/PASO))
    bajo = e[i:j] <= umbral
    out, k = [], 0
    while k < len(bajo):
        if bajo[k]:
            m = k
            while m < len(bajo) and bajo[m]: m += 1
            if (m-k)*PASO >= minimo and k > 4 and m < len(bajo)-4:
                out.append((a + k*PASO, a + m*PASO))
            k = m
        else: k += 1
    return out

def silencio(e, pal, t, antes=0.12, despues=0.60):
    """El silencio mas largo alrededor de t. Devuelve (largo, centro) o (0, t).

    Whisper estira el fin de una palabra para tapar una pausa, asi que el borde que da
    no sirve para decidir si ahi se puede cortar: hay que mirar la energia.
    """
    dentro = np.concatenate([e[int(w['s']/PASO):max(int(w['s']/PASO)+1, int(min(w['e'], w['s']+0.6)/PASO))]
                             for w in pal]) if pal else e
    umbral = float(np.median(dentro)) - 25
    a, b = max(0, int((t-antes)/PASO)), min(len(e), int((t+despues)/PASO))
    mejor, k = (0, t), a
    bajo = e[a:b] <= umbral
    while k < b:
        if bajo[k-a]:
            j = k
            while j < b and bajo[j-a]: j += 1
            if (j-k)*PASO > mejor[0]: mejor = ((j-k)*PASO, (k+j)/2*PASO)
            k = j
        else: k += 1
    return mejor

def juntar_numeros(pal):
    """Whisper parte los numeros: "9" + ".5", "3" + ".943", "40" + "%".
    Asi salen en el subtitulo con un espacio en el medio ("Otro 9 .5"). Se pegan."""
    out = []
    for w in pal:
        t = w['t'].strip()
        if out:
            prev = out[-1]['t']
            m = re.match(r'^([.,])(\d+)([^\d]*)$', t)
            if m and re.search(r'\d$', prev):
                # tres cifras es separador de miles (3.943); menos, es decimal (9,5)
                sep = '.' if len(m.group(2)) == 3 else ','
                out[-1] = {'t': prev + sep + m.group(2) + m.group(3), 's': out[-1]['s'], 'e': w['e']}
                continue
            if re.match(r'^%[^\w]*$', t) and re.search(r'\d$', prev):
                out[-1] = {'t': prev + t, 's': out[-1]['s'], 'e': w['e']}
                continue
        out.append({'t': t, 's': w['s'], 'e': w['e']})
    return out

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ ]', '', re.sub(r'\s+', ' ', t)).strip()

def buscar(pal, frase):
    """todas las apariciones de la frase en la lista de palabras, como (primera, ultima)"""
    objetivo = norm(frase).replace(' ', '')
    halla = []
    for i in range(len(pal)):
        if not norm(pal[i]['t']): continue        # el "%" normaliza a vacio y duplicaria la coincidencia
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
            e = envolvente(carp + 'toma.mp4')
            if 'in_desde' in r:
                h = buscar(pal, r['in_desde'])
                if cual: h = h[cual-1:cual]
                if len(h) != 1: avisos.append(f"{base} bloque {n}: 'in_desde' {r['in_desde']!r} aparece {len(h)} veces"); return None, None
                i = h[0][0]
                a = pal[i]['s'] - PRE
                if i:
                    largo, centro = silencio(e, pal, pal[i]['s'], antes=0.60, despues=0.12)
                    if largo >= PAUSA_MINIMA:
                        a = min(a, centro + 0.02)
                    else:
                        # sin pausa, el corte se pega al borde de la palabra: asi no entra
                        # un pedazo de la anterior, que es lo que suena como un golpe
                        a = pal[i]['s']
                        avisos.append(f"{base} bloque {n}: sin pausa antes de {r['in_desde']!r} "
                                      f"({largo:.2f}s), corte pegado al borde")
            if 'out_tras' in r:
                h = buscar(pal, r['out_tras'])
                if cual: h = h[cual-1:cual]
                if len(h) != 1: avisos.append(f"{base} bloque {n}: 'out_tras' {r['out_tras']!r} aparece {len(h)} veces"); return None, None
                j = h[0][1]
                z = pal[j]['e'] + POST
                if j + 1 < len(pal):
                    largo, centro = silencio(e, pal, pal[j]['e'])
                    if largo >= PAUSA_MINIMA:
                        z = max(pal[j]['e'] + 0.04, min(z, centro - 0.02))
                    else:
                        z = pal[j]['e']
                        avisos.append(f"{base} bloque {n}: sin pausa despues de {r['out_tras']!r} "
                                      f"({largo:.2f}s), corte pegado al borde")
        a = max(0.0, a)
        palabras = [w for w in pal if a <= (w['s'] + w['e'])/2 <= z]
        if not palabras:
            avisos.append(f"{base} bloque {n}: no quedo ninguna palabra, se descarta")
            continue
        ev = envolvente(carp + 'toma.mp4')
        um = umbral_voz(ev, pal)
        # Una pausa larga adentro del bloque parte el tramo en dos: el hueco se va y
        # queda un salto, que es justo lo que da el pulso.
        cortes = huecos(ev, um, palabras[0]['s'], palabras[-1]['e'], HUECO)
        piezas, resto = [], palabras
        for h0, h1 in cortes:
            izq = [w for w in resto if (w['s'] + w['e'])/2 < h0]
            der = [w for w in resto if (w['s'] + w['e'])/2 > h1]
            # Partir ahi dejaria un pedazo de menos de MIN_PIEZA: queda un plano de diez
            # cuadros con media frase suelta. Mejor dejar la pausa y no partir.
            if (izq and izq[-1]['e'] - izq[0]['s'] < MIN_PIEZA) or \
               (der and der[-1]['e'] - der[0]['s'] < MIN_PIEZA and der is not resto):
                continue
            if izq and der:
                resto = der; piezas.append(izq)
        if resto: piezas.append(resto)
        for pieza in piezas:
            ini = max(0.0, borde_voz(ev, um, pieza[0]['s'], -1) - CABEZA)
            fin = borde_voz(ev, um, pieza[-1]['s'], +1) + COLA
            # Antes de la primera palabra suele haber una respiracion o un chasquido de
            # boca que pasa el umbral, y Whisper le pone ahi el inicio. Si entre ese
            # ruido y la voz hay un silencio, el tramo arranca despues del silencio.
            # Si el silencio arranca ANTES de que termine la primera palabra, es que lo
            # que suena al principio no es la palabra: es ruido, y Whisper le puso ahi
            # el inicio. En una pausa de verdad entre dos palabras, el silencio arranca
            # despues de que la primera termino.
            previos = [h for h in huecos(ev, um, ini, min(ini + 0.9, fin - 0.2), 0.10)
                       if h[0] < pieza[0]['e']]
            if previos: ini = max(ini, previos[-1][1] - CABEZA)
            # lo mismo al final, con un ruido despues de la ultima palabra
            posteriores = [h for h in huecos(ev, um, max(ini, fin - 0.9), fin, 0.10)
                           if h[1] > pieza[-1]['s']]
            if posteriores: fin = min(fin, posteriores[0][0] + COLA)
            if fin <= ini + 0.15: continue
            dentro = juntar_numeros([w for w in pieza if w['e'] > ini and w['s'] < fin])
            if not dentro: continue
            segs.append({"n": len(segs) + 1, "bloque": n, "in": round(ini, 3), "out": round(fin, 3),
                         "texto": " ".join(w['t'] for w in dentro)})
            # El motor descarta la palabra que se pasa del borde del tramo, asi que hay
            # que meterla adentro: si no, ese subtitulo no aparece.
            pal_out += [{"w": w['t'], "s": round(max(w['s'], ini), 3), "e": round(min(w['e'], fin), 3)}
                        for w in dentro]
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
        # Si ya hay edicion hecha (planos, zooms, graficos), se respeta: rehacer los
        # tramos no puede borrar el trabajo de edicion.
        previo = json.load(open(carp + 'edicion.json')) if os.path.exists(carp + 'edicion.json') else {}
        salida = {**previo, "toma": "toma.mp4", "segmentos": segs}
        json.dump(salida, open(carp + 'edicion.json', 'w'), ensure_ascii=False, indent=1)
        # Las correcciones van siempre al final del armado: si no, rehacer los tramos
        # regenera palabras.json desde cero y se pierden.
        pal, cambios = corregir.corregir(pal, pref)
        json.dump({"palabras": pal}, open(carp + 'palabras.json', 'w'), ensure_ascii=False, indent=1)
        dur = sum(s['out'] - s['in'] for s in segs)
        print(f"\n### {base}   {len(segs)} tramos · {dur:.1f}s"
              + (f" · {len(cambios)} correcciones de subtitulo" if cambios else ""))
        for s in segs:
            print(f"  {s['n']:>2} (b{s['bloque']:>3}) {s['in']:>7.2f}-{s['out']:>7.2f}  {s['texto']}")
    if avisos:
        print("\n!!! AVISOS")
        for a in avisos: print("  " + a)
