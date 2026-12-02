# -*- coding: utf-8 -*-
"""Fija el inicio y el final de cada crudo usando los tiempos palabra por palabra del microfono."""
import json, os, unicodedata, re
D = os.path.dirname(os.path.abspath(__file__)) + '/'
sync = json.load(open(D+'sync.json'))
def cam_de(mic_t, L): s=sync[L]; return (mic_t - s['desfase0'])/(1+s['deriva'])
def mmss(t): t=max(t,0); return f"{int(t//60)}:{t%60:05.2f}"
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]', ' ', s)

PAD_INI, PAD_FIN = 1.5, 1.8

def palabras(L):
    out=[]
    for seg in json.load(open(D+f'mic_{L}.json')):
        for w in seg['w']:
            t = norm(w['t']).strip()
            if t: out.append((w['s'], w['e'], t))      # descarto simbolos sueltos como %
    return out

def buscar(pal, frase, desde, hasta, ultima=False):
    """Devuelve (inicio, fin) de la frase dentro de [desde, hasta] en tiempo de microfono."""
    objetivo = norm(frase).split()
    hits=[]
    for i in range(len(pal)-len(objetivo)+1):
        if pal[i][0] < desde or pal[i][0] > hasta: continue
        if [pal[i+k][2] for k in range(len(objetivo))] == objetivo:
            hits.append((pal[i][0], pal[i+len(objetivo)-1][1]))
    if not hits: return None
    return hits[-1] if ultima else hits[0]

# (n, letra, frase de arranque, frase de cierre, desde?)   los tiempos guia son de camara
PLAN = [
 (12,'D', 'si tu ultimo',              'anotate aca abajo y te veo ahi'),
 (13,'D', 'si la plata para arrancar', 'te paso absolutamente todo'),
 (14,'D', 'si queres vivir del',       'al privado'),
 (15,'D', 'con 10 de profit',          'anotate aca abajo y te veo ahi'),
 (16,'D', 'si facturas 50 palos',      'anotate en el link de aca abajo y te veo ahi'),
 (17,'E', 'este video les va a quedar','anotate aca abajo y te veo ahi'),
 (18,'E', 'veinte testeos apagados',   'anotate aca abajo y te veo ahi'),
 (19,'E', 'suma todo lo que gastaste', 'anotate aca abajo y te veo ahi'),
 (20,'E', 'si ya pagaste una mentoria','asi te registras a la clase'),
 (21,'E', 'te ensenaron a pegar un producto', 'te va a llegar absolutamente todo'),
 (22,'E', 'este video les va a caer mal',     'si te registras'),
 (23,'E', 'si piastas en winner',      'anotate aca abajo y registrarte'),
 (24,'E', 'sueldo tiene una sola cosa',       'asi te llega absolutamente todo', 32*60+30),
 (25,'E', 'si dejas de subir creativos',      'asi te llega absolutamente todo'),
 (26,'E', 'con 10 de profit',          'anotate aca abajo y te veo ahi'),
 (27,'E', 'tengo 50 000 pesos de cpa', 'para que te puedas registrar'),
 (28,'E', 'si estas cansado de que cada', 'anotate aca abajo y te veo ahi'),
 (29,'E', 'si sentis que el cpa',      'anotate aca abajo y registrarte y te veo ahi'),
 (30,'E', 'con un producto winner',    'anotate aca abajo y te veo ahi'),
 (31,'E', 'mentor teste el nicho',     'te llega absolutamente todo'),
]
JOBS='/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/jobs.json'
jobs={int(j['out'][:2]): j for j in json.load(open(JOBS))}
pal={L: palabras(L) for L in ('D','E')}
nuevo={}
print(f"{'#':>3} {'pieza':<16} {'antes':>16} {'dura':>6}   {'despues':>16} {'dura':>6}  {'recorta':>8}")
for fila in PLAN:
    n, L, f_ini, f_fin = fila[:4]
    j=jobs[n]
    lo, hi = j['s']-300, j['e']+200
    if len(fila) > 4: lo = fila[4]
    a = buscar(pal[L], f_ini, lo, hi)
    b = buscar(pal[L], f_fin, lo, hi, ultima=True)
    if not a or not b:
        print(f"{n:>3} {j['id']:<16}  NO ENCONTRADO  ini={'ok' if a else 'FALTA'} fin={'ok' if b else 'FALTA'}")
        continue
    s = round(cam_de(a[0], L) - PAD_INI, 2)
    e = round(cam_de(b[1], L) + PAD_FIN, 2)
    nuevo[n] = {"s": s, "e": e, "L": L, "id": j['id'], "titulo": j['titulo'], "out": j['out'],
                "s_viejo": j['s'], "e_viejo": j['e']}
    print(f"{n:>3} {j['id']:<16} {mmss(j['s'])+'-'+mmss(j['e']):>16} {j['e']-j['s']:>5}s   "
          f"{mmss(s)+'-'+mmss(e):>16} {e-s:>5.0f}s  {(j['e']-j['s'])-(e-s):>7.0f}s")
json.dump(nuevo, open(D+'cortes_nuevos.json','w'), indent=1, ensure_ascii=False)
