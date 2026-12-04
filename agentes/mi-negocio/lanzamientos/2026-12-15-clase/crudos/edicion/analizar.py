import json, os, re, unicodedata, glob

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = re.sub(r'[^a-z0-9ñ ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

BASURA = ['gracias por ver el video', 'gracias por ver', 'suscribite', 'subtitulos realizados por',
          'subtitulado por', 'amara org', 'www', 'suscribete']

def pal(t):
    return norm(t).split()

def prefijo_comun(a, b):
    """cuántas palabras iniciales comparten"""
    n = 0
    for x, y in zip(a, b):
        if x == y: n += 1
        else: break
    return n

reels = sorted(glob.glob('reels/*/bloques.json'))
rep = []
for bp in reels:
    base = os.path.basename(os.path.dirname(bp))
    bl = json.load(open(bp))
    for b in bl:
        b['p'] = pal(b['texto'])
    rep.append(f"\n{'='*100}\n{base}  ({len(bl)} bloques)\n{'='*100}")
    for i, b in enumerate(bl):
        marcas = []
        nb = norm(b['texto'])
        if not nb:
            marcas.append('VACIO')
        elif any(x in nb for x in BASURA) and len(b['p']) < 12:
            marcas.append('BASURA-WHISPER')
        if len(b['p']) <= 2 and b['out'] - b['in'] < 1.2:
            marcas.append('MUY-CORTO')
        # ¿es toma abortada de un bloque posterior?
        for j in range(i + 1, min(i + 4, len(bl))):
            c = prefijo_comun(b['p'], bl[j]['p'])
            if c >= 3 and c >= len(b['p']) * 0.5:
                marcas.append(f'TOMA-ABORTADA→{bl[j]["n"]} ({c}p)')
                break
        gap = f"{b['in'] - bl[i-1]['out']:.2f}" if i else '  -  '
        rep.append(f"  {b['n']:>3}  {b['in']:>7.2f}–{b['out']:>7.2f}  ({b['out']-b['in']:>5.2f}s, gap {gap:>5})  {' '.join(marcas):<28} {b['texto'][:150]}")
print('\n'.join(rep))
