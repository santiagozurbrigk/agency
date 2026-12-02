"""Arma un informe por crudo: transcripcion del microfono alrededor de los cortes actuales."""
import json, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
JOBS = '/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/jobs.json'
sync = json.load(open(D+'sync.json'))

def mic_de(cam_t, L):   # tiempo de camara -> tiempo del microfono
    s = sync[L]; return cam_t + s['desfase0'] + s['deriva']*cam_t
def cam_de(mic_t, L):
    s = sync[L]; return (mic_t - s['desfase0']) / (1 + s['deriva'])

def mmss(t): 
    t = max(t, 0); return f"{int(t//60)}:{t%60:05.2f}"

jobs = json.load(open(JOBS))
POR_ARCHIVO = {"PAN11024.MP4": "E", "PAN11025.MP4": "D"}
tr = {"E": json.load(open(D+'mic_E.json')), "D": json.load(open(D+'mic_D.json'))}

margen_ini, margen_fin = 75, 60
for j in jobs:
    L = POR_ARCHIVO.get(j['archivo'])
    if not L: continue
    n = int(j['out'][:2])
    s_mic, e_mic = mic_de(j['s'], L), mic_de(j['e'], L)
    print(f"\n{'='*100}")
    print(f"### {n:02d} {j['id']} · {j['titulo']}")
    print(f"corte actual (camara): {mmss(j['s'])} – {mmss(j['e'])}  = {j['e']-j['s']}s   | notas: {j.get('notas','')}")
    print(f"           (microfono): {mmss(s_mic)} – {mmss(e_mic)}")
    print('-'*100)
    ant_fin = None
    for seg in tr[L]:
        if seg['e'] < s_mic - margen_ini or seg['s'] > e_mic + margen_fin: continue
        hueco = seg['s'] - ant_fin if ant_fin is not None else 0
        if ant_fin is not None and hueco > 2.5:
            print(f"        ....... silencio {hueco:5.1f}s .......")
        ant_fin = seg['e']
        c0, c1 = cam_de(seg['s'], L), cam_de(seg['e'], L)
        marca = "  " 
        if c0 < j['s']: marca = "<<"          # antes del corte actual
        elif c1 > j['e']: marca = ">>"        # despues del corte actual
        print(f"{marca} [{mmss(c0)}–{mmss(c1)}] {seg['txt']}")
