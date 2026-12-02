# -*- coding: utf-8 -*-
"""Informe de los crudos 01-11: su audio es el del propio video, sin desfase."""
import json, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
JOBS='/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/jobs.json'
POR_ARCHIVO={"2026-12-01 17-32-12.mp4":"A","2026-12-01 18-01-43.mp4":"B","2026-12-01 18-48-27.mp4":"C"}
def mmss(t): t=max(t,0); return f"{int(t//60)}:{t%60:05.2f}"
jobs=json.load(open(JOBS))
pedidos=sys.argv[1:]
for j in jobs:
    L=POR_ARCHIVO.get(j['archivo'])
    if not L or not os.path.exists(D+f'cam_{L}.json'): continue
    n=int(j['out'][:2])
    if pedidos and str(n) not in pedidos: continue
    tr=json.load(open(D+f'cam_{L}.json'))
    print(f"\n{'='*96}\n### {n:02d} {j['id']} · {j['titulo']}   [{L}]")
    print(f"corte actual: {mmss(j['s'])} – {mmss(j['e'])} = {j['e']-j['s']}s | {j.get('notas','')}")
    print('-'*96)
    ant=None
    for seg in tr:
        if seg['e'] < j['s']-70 or seg['s'] > j['e']+70: continue
        # dentro del crudo solo muestro los bordes
        if j['s']+25 < seg['s'] < j['e']-25: 
            if ant is not None and seg['s']-ant > 6:
                print(f"        ....... silencio {seg['s']-ant:5.1f}s en {mmss(ant)} .......")
            ant=seg['e']; continue
        if ant is not None and seg['s']-ant > 2.5:
            print(f"        ....... silencio {seg['s']-ant:5.1f}s .......")
        ant=seg['e']
        m = "<<" if seg['s'] < j['s'] else (">>" if seg['e'] > j['e'] else "  ")
        print(f"{m} [{mmss(seg['s'])}–{mmss(seg['e'])}] {seg['txt']}")
