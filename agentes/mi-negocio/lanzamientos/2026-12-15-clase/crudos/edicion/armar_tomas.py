# -*- coding: utf-8 -*-
"""Arma una carpeta por creativo con toma.mp4 lista para editar.
Vertical 1080x1920 para los de camara (rotados), nativo para los 01-11."""
import sys, os, json, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
from producir import D, FID, PAREJA, MIC, a_mic, de_mic, rango
REELS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/reels/'

def correr(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(' '.join(cmd[:6]) + ' -> ' + r.stderr[-400:])

V = ['-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
     '-c:a','aac','-b:a','192k','-movflags','+faststart']

def de_camara(c, destino):
    L1 = c['L']; L2 = PAREJA[L1]; mic = MIC[L1]
    sp = D + f'{L2}_sparse.mp4'
    s2 = de_mic(a_mic(c['s'], L1), L2)
    e2 = de_mic(a_mic(c['e'], L1), L2)
    dur = e2 - s2
    m0 = a_mic(s2, L2)
    r = rango(L2, s2 - 5, e2 + 1.5)
    lib.fetch(FID[L2], sp, r[0], r[1])
    try:
        correr(['ffmpeg','-v','error','-y','-ss',f'{s2:.4f}','-i',sp,'-ss',f'{m0:.4f}','-i',mic,
                '-t',f'{dur:.3f}','-map','0:v:0','-map','1:a:0',
                '-vf','transpose=1,scale=1080:1920', *V, destino])
    finally:
        subprocess.run(['fallocate','-p','-o',str(r[0]),'-l',str(r[1]-r[0]+1), sp])
    return dur

def propia(c, destino):
    master = D + f"{c['L']}_master.mp4"
    dur = c['e'] - c['s']
    correr(['ffmpeg','-v','error','-y','-ss',f"{c['s']:.4f}",'-i',master,'-t',f'{dur:.3f}',
            '-map','0:v:0','-map','0:a:0', *V, destino])
    return dur

if __name__ == '__main__':
    nuevo = json.load(open(D+'cortes_nuevos.json'))
    pedidos = sys.argv[1:] or sorted(nuevo, key=int)
    for n in pedidos:
        c = nuevo[str(n)]; base = c['out'][:-4]
        carp = REELS + base + '/'
        os.makedirs(carp, exist_ok=True)
        toma = carp + 'toma.mp4'
        if os.path.exists(toma) and os.path.getsize(toma) > 1e6:
            print(f"ya estaba {base}", flush=True); continue
        if shutil.disk_usage('/').free/2**30 < 8:
            print("PARO: poco disco", flush=True); break
        t0 = time.time()
        dur = propia(c, toma) if c.get('propio') else de_camara(c, toma)
        print(f"TOMA {base}  {dur:.0f}s  {os.path.getsize(toma)/2**20:.0f} MB  {time.time()-t0:.0f}s", flush=True)
    print('FIN-TOMAS', flush=True)
