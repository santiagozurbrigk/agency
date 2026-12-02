# -*- coding: utf-8 -*-
"""Crudos 01-11: cortan del master local y conservan su propio audio."""
import sys, os, json, subprocess, time, shutil
D = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = D + 'out2/'

def correr(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(' '.join(cmd[:8]) + ' -> ' + r.stderr[-400:])

def hacer(c):
    base = c['out'][:-4]; carp = OUT + base + '/'
    os.makedirs(carp, exist_ok=True)
    master = D + f"{c['L']}_master.mp4"
    mp4 = carp + base + '.mp4'; wav = carp + base + '.wav'
    dur = c['e'] - c['s']
    correr(['ffmpeg','-v','error','-y','-ss',f"{c['s']:.3f}",'-i',master,'-t',f'{dur:.3f}',
            '-map','0:v:0','-map','0:a:0','-c','copy','-avoid_negative_ts','make_zero', mp4])
    correr(['ffmpeg','-v','error','-y','-i',mp4,'-vn','-ac','2','-ar','48000','-c:a','pcm_s16le', wav])
    return carp

if __name__ == '__main__':
    nuevo = json.load(open(D+'cortes_nuevos.json'))
    pedidos = sys.argv[1:] or [n for n in sorted(nuevo, key=int) if nuevo[n].get('propio')]
    os.makedirs(OUT, exist_ok=True)
    for n in pedidos:
        c = nuevo[str(n)]
        base = c['out'][:-4]
        if os.path.exists(OUT+base+'/'+base+'.wav'):
            print(f"ya estaba {base}", flush=True); continue
        if shutil.disk_usage('/').free/2**30 < 10:
            print("PARO: poco disco", flush=True); break
        t0 = time.time(); carp = hacer(c)
        tam = sum(os.path.getsize(carp+f) for f in os.listdir(carp))
        print(f"LISTO {base}  propio  {tam/2**30:.2f} GB  {time.time()-t0:.0f}s", flush=True)
    print('FIN-ABC-PRODUCIR', flush=True)
