# -*- coding: utf-8 -*-
"""Corrige los subtitulos: solo lo que Whisper escribio mal, nunca lo que Manu dijo.

Alinear contra el guion escrito sirve para ENCONTRAR los candidatos, no para aplicarlos:
el guion esta en voseo y Manu tutea la mitad del tiempo, asi que pisarlo con el guion
haria justo lo que hay que evitar, que el subtitulo no diga lo que se escucha.

Entonces se aplica una lista curada: marcas, terminos del nicho y palabras que no
existen. Lo demas queda como se oye.
"""
import json, os, re, sys, unicodedata

# una palabra -> una palabra
PALABRA = {
    'wiener': 'winner', 'winer': 'winner', 'winar': 'winner', 'wieners': 'winners',
    'winers': 'winners', 'winars': 'winners',
    'bruins': 'Grüns', 'grunz': 'Grüns', 'gruns': 'Grüns', 'grounds': 'Grüns',
    'ima': 'IM8', 'em8': 'IM8',
    'sspa': 'CPA', 'spa': 'CPA', 'cpi': 'CPA', 'epa': 'CPA',
    'testigo': 'testeo', 'testido': 'testeo', 'testigos': 'testeos', 'testar': 'testear',
    'reponar': 'reponer', 'suelda': 'suelta', 'piaste': 'pegaste', 'volvies': 'volvés',
    'calar': 'escalar', 'escargarla': 'escalarla', 'rendable': 'rentable',
    'arrasnúa': 'renueva', 'arremota': 'renueva', 'arrenueva': 'renueva',
    'reanuda': 'renueva', 'reanuncia': 'renueva', 'renova': 'renueva',
    'preventirás': 'Tirás', 'díseme': 'decime', 'maracón': 'marca',
    'arrátate': 'Anotate', 'andate': 'Anotate', 'mirad': 'mirá',
    'sobretodo': 'sobre todo', 'mentoria': 'mentoría', 'metodo': 'método',
    'adidas': 'Ads', 'e-m8': 'IM8', 're-compras': 'recompras', 'destino': 'testeo', 'suscriptos': 'suscriptos',
}
# varias palabras -> varias palabras
FRASE = [
    ('la gente que filtra',   'el agente que filtra'),
    ('a la gente que filtra', 'al agente que filtra'),
    ('una gente que filtra',  'un agente que filtra'),
    ('en la gente que filtra','el agente que filtra'),
    ('la gente que te filtra','el agente que te filtra'),
    ('una gente que te',      'un agente que te'),
    ('una gente que no',      'un agente que no'),
    ('tengo una gente',       'tengo un agente'),
    ('te voy a arreglar',     'te voy a regalar'),
    ('voy a arreglar',        'voy a regalar'),
    ('estoy a regalar',       'te voy a regalar'),
    ('se le evita',           'se le debita'),
    ('atleti green',          'Athletic Greens'),
    ('trete de greens',       'Athletic Greens'),
    ('asillar en casa',       'si arrancás'),
    ('tuicomars',             'tu ecommerce'),
]

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ]', '', t)

MINUSCULA = {'winner', 'winners', 'testeo', 'testeos', 'testear', 'reponer', 'suelta',
             'escalar', 'escalarla', 'rentable', 'renueva', 'método', 'mentoría',
             'debita', 'agente'}

def como_estaba(nuevo, viejo, arranca_frase=False):
    """Respeta el signo final. La mayuscula solo si de verdad arranca la frase: Whisper
    escribe «Wiener» con mayuscula porque lo toma por un nombre propio."""
    cola = re.search(r'[.,;:!?»)]+$', viejo)
    if viejo[:1].isupper() and (arranca_frase or nuevo.lower() not in MINUSCULA):
        nuevo = nuevo[:1].upper() + nuevo[1:]
    return nuevo + (cola.group(0) if cola else '')

def repartir(pal, nuevas):
    a, z = pal[0]['s'], pal[-1]['e']
    largos = [max(1, len(w)) for w in nuevas]; tot = sum(largos)
    out, t = [], a
    for w, L in zip(nuevas, largos):
        d = (z - a) * L / tot
        out.append({'w': w, 's': round(t, 3), 'e': round(min(z, t + d), 3)}); t += d
    return out

def corregir(pal):
    cambios = []
    # 0. pegotes de guion: Whisper parte "e-commerce" en "e" y "-commerce"
    junto, j = [], 0
    while j < len(pal):
        if j + 1 < len(pal) and pal[j+1]['w'].startswith('-') and len(pal[j]['w']) <= 2:
            una = pal[j]['w'] + pal[j+1]['w']
            cambios.append((pal[j]['w'] + ' ' + pal[j+1]['w'], una))
            junto.append({'w': una, 's': pal[j]['s'], 'e': pal[j+1]['e']}); j += 2
        else:
            junto.append(pal[j]); j += 1
    pal = junto
    # 1. frases
    N = [norm(w['w']) for w in pal]
    out, i = [], 0
    while i < len(pal):
        hecho = False
        for viejo, nuevo in FRASE:
            v = [norm(x) for x in viejo.split()]
            if N[i:i+len(v)] == v:
                nn = nuevo.split()
                nn[0] = como_estaba(nn[0], pal[i]['w'])[:len(como_estaba(nn[0], pal[i]['w']))]
                nn[-1] = nn[-1] + (re.search(r'[.,;:!?»)]+$', pal[i+len(v)-1]['w']).group(0)
                                   if re.search(r'[.,;:!?»)]+$', pal[i+len(v)-1]['w']) else '')
                if pal[i]['w'][:1].isupper(): nn[0] = nn[0][:1].upper() + nn[0][1:]
                out += repartir(pal[i:i+len(v)], nn)
                cambios.append((' '.join(x['w'] for x in pal[i:i+len(v)]), ' '.join(nn)))
                i += len(v); hecho = True; break
        if not hecho:
            out.append(pal[i]); i += 1
    # 2. palabras sueltas
    for i, w in enumerate(out):
        k = norm(w['w'])
        if k in PALABRA and PALABRA[k].lower() != w['w'].lower().strip('.,;:!?»)'):
            arranca = i == 0 or bool(re.search(r'[.!?]$', out[i-1]['w']))
            nuevo = como_estaba(PALABRA[k], w['w'], arranca)
            cambios.append((w['w'], nuevo)); w['w'] = nuevo
    return out, cambios

if __name__ == '__main__':
    aplicar = '--aplicar' in sys.argv
    tot = 0
    for base in sorted(os.listdir('reels')):
        p = 'reels/' + base + '/palabras.json'
        if not os.path.exists(p): continue
        pal = json.load(open(p))['palabras']
        out, cambios = corregir(pal)
        if cambios:
            tot += len(cambios)
            print(f"{base[:40]:<42} " + ' · '.join(f"«{v}»→«{n}»" for v, n in cambios[:9])
                  + (f" (+{len(cambios)-9})" if len(cambios) > 9 else ""))
        if aplicar and cambios:
            json.dump({"palabras": out}, open(p, 'w'), ensure_ascii=False, indent=1)
    print(f"\n{tot} correcciones" + (" · APLICADAS" if aplicar else " · propuesta"))
