# -*- coding: utf-8 -*-
"""Limites de los crudos 01-11. Su audio es el del propio video, asi que no hay desfase."""
import json, os, re, unicodedata
D = os.path.dirname(os.path.abspath(__file__)) + '/'
JOBS='/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/jobs.json'
POR={"2026-12-01 17-32-12.mp4":"A","2026-12-01 18-01-43.mp4":"B","2026-12-01 18-48-27.mp4":"C"}
PAD_INI, PAD_FIN = 1.5, 1.8
def norm(s):
    s=unicodedata.normalize('NFKD', s.lower())
    s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]',' ',s)
def mmss(t): t=max(t,0); return f"{int(t//60)}:{t%60:05.2f}"
def palabras(L):
    o=[]
    for seg in json.load(open(D+f'cam_{L}.json')):
        for w in seg['w']:
            t=norm(w['t']).strip()
            if t: o.append((w['s'], w['e'], t))
    return o
def buscar(pal, frase, desde, hasta, ultima=False):
    obj=norm(frase).split(); hits=[]
    for i in range(len(pal)-len(obj)+1):
        if not (desde <= pal[i][0] <= hasta): continue
        if [pal[i+k][2] for k in range(len(obj))]==obj: hits.append((pal[i][0], pal[i+len(obj)-1][1]))
    return (hits[-1] if ultima else hits[0]) if hits else None

M=60
#  n, letra, frase inicio, frase fin, (desde, hasta) de busqueda
PLAN=[
 ( 1,'A','llegar a tu primer millon',           'nos vemos el martes 15 a las 18 horas', 0, 16*M),
 ( 2,'A','tengo un regalo muy importante',      'te veo ahi',                          16*M, 22*M),
 ( 3,'B','hey te anotaste en la clase',         'tenes que presentarte a la clase',       0,  6*M),
 ( 4,'B','te doy la cuenta de un solo cliente', 'nos vemos en la clase',               6*M, 11*M),
 ( 5,'B','en meta los clientes estan carisimos','te queda presentarte',               12*M, 17*M),
 ( 6,'B','sabes cuanto vas a facturar',         'ya estas adentro',                   17*M, 23*M),
 ( 7,'B','ya tire un monton de plata',          'si te veo en la clase',              24*M, 29*M),
 ( 8,'B','falta muy poco para que te muestre',  'asi que no faltes',                  28*M, 32*M+30),
 ( 9,'B','falta muy poco para que te muestre',  'no me falles',                       33*M, 37*M),
 (10,'C','si queres que tu e commerce',         'todos los regalos',                      0,  7*M),
 (11,'C','manu en argentina nadie se suscribe', 'te llega absolutamente todo',         7*M, 10*M+30),
]
jobs={int(j['out'][:2]): j for j in json.load(open(JOBS))}
pal={L: palabras(L) for L in ('A','B','C')}
nuevo=json.load(open(D+'cortes_nuevos.json')) if os.path.exists(D+'cortes_nuevos.json') else {}
print(f"{'#':>3} {'pieza':<16} {'antes':>16} {'dura':>6}   {'despues':>16} {'dura':>6} {'recorta':>8}")
for n,L,fi,ff,d0,d1 in PLAN:
    j=jobs[n]
    a=buscar(pal[L], fi, d0, d1); b=buscar(pal[L], ff, d0, d1, ultima=True)
    if not a or not b:
        print(f"{n:>3} {j['id']:<16}  NO ENCONTRADO ini={'ok' if a else 'FALTA'} fin={'ok' if b else 'FALTA'}"); continue
    s=round(a[0]-PAD_INI,2); e=round(b[1]+PAD_FIN,2)
    nuevo[str(n)]={"s":s,"e":e,"L":L,"id":j['id'],"titulo":j['titulo'],"out":j['out'],
                   "s_viejo":j['s'],"e_viejo":j['e'],"propio":True}
    print(f"{n:>3} {j['id']:<16} {mmss(j['s'])+'-'+mmss(j['e']):>16} {j['e']-j['s']:>5}s   "
          f"{mmss(s)+'-'+mmss(e):>16} {e-s:>5.0f}s {(j['e']-j['s'])-(e-s):>7.0f}s")
json.dump(nuevo, open(D+'cortes_nuevos.json','w'), indent=1, ensure_ascii=False)
