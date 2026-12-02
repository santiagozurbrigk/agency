# -*- coding: utf-8 -*-
"""Crudos 12-31 con la camara correcta (cam 2) y el audio de microfono sincronizado.
Deja <base>.mp4 (video + microfono) y <base>.wav (microfono suelto, mismo arranque)."""
import sys, os, json, glob, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
from producir import (D, OUT, FID, PAREJA, MIC, a_mic, de_mic, rango, keyframe, correr)

def hacer(n, c):
    L1 = c['L']; L2 = PAREJA[L1]; mic = MIC[L1]
    base = c['out'][:-4]; carp = OUT + base + '/'
    os.makedirs(carp, exist_ok=True)
    final = carp + base + '.mp4'; wav = carp + base + '.wav'
    sp = D + f'{L2}_sparse.mp4'
    s2 = de_mic(a_mic(c['s'], L1), L2)
    e2 = de_mic(a_mic(c['e'], L1), L2)
    if s2 < 0:
        print(f"  !! {base}: cam2 arranca {-s2:.1f}s tarde", flush=True); return None

    # keyframe exacto de cam2 (ventana chica, barata)
    r = rango(L2, s2 - 6, s2 + 1)
    lib.fetch(FID[L2], sp, r[0], r[1])
    tk = keyframe(sp, s2 - 4, s2 + 0.5, s2) or s2
    subprocess.run(['fallocate','-p','-o',str(r[0]),'-l',str(r[1]-r[0]+1), sp])
    dur = e2 - tk
    m0 = a_mic(tk, L2)                      # instante del microfono para el primer cuadro

    viejo = carp + base + '_cam2.mp4'
    if os.path.exists(viejo) and not os.path.exists(final):
        os.rename(viejo, final)             # ya estaba cortado con este mismo keyframe
    if not os.path.exists(final):
        r = rango(L2, tk - 1, e2 + 1.5)
        lib.fetch(FID[L2], sp, r[0], r[1])
        try:
            tmp = final + '.v.mp4'
            correr(['ffmpeg','-v','error','-y','-ss',f'{tk:.3f}','-i',sp,'-t',f'{dur:.3f}',
                    '-map','0:v:0','-an','-c','copy','-avoid_negative_ts','make_zero', tmp])
            correr(['ffmpeg','-v','error','-y','-ss',f'{m0:.4f}','-i',mic,'-t',f'{dur:.3f}','-c','copy', wav])
            correr(['ffmpeg','-v','error','-y','-i',tmp,'-i',wav,'-map','0:v:0','-map','1:a:0',
                    '-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-shortest', final])
            os.remove(tmp)
        finally:
            subprocess.run(['fallocate','-p','-o',str(r[0]),'-l',str(r[1]-r[0]+1), sp])
    # el wav suelto siempre se rehace contra cam2
    correr(['ffmpeg','-v','error','-y','-ss',f'{m0:.4f}','-i',mic,'-t',f'{dur:.3f}','-c','copy', wav])
    for f in glob.glob(carp + '*_cam1.mp4'): os.remove(f)
    return carp

if __name__ == '__main__':
    nuevo = json.load(open(D+'cortes_nuevos.json'))
    pedidos = sys.argv[1:] or [n for n in sorted(nuevo, key=int) if not nuevo[n].get('propio')]
    for n in pedidos:
        c = nuevo[str(n)]; base = c['out'][:-4]
        if os.path.exists(D+'subidos/'+base): print(f"ya subido {base}", flush=True); continue
        hecho = os.path.exists(OUT+base+'/'+base+'.mp4') and os.path.exists(OUT+base+'/'+base+'.wav') \
                and not glob.glob(OUT+base+'/*_cam1.mp4') and not glob.glob(OUT+base+'/*_cam2.mp4')
        if hecho: print(f"ya estaba {base}", flush=True); continue
        libre = shutil.disk_usage('/').free/2**30
        if libre < 10: print(f"PARO: quedan {libre:.1f} GB", flush=True); break
        t0 = time.time()
        carp = hacer(n, c)
        if not carp: continue
        tam = sum(os.path.getsize(carp+f) for f in os.listdir(carp))
        print(f"LISTO {base}  cam2  {tam/2**30:.2f} GB  {time.time()-t0:.0f}s", flush=True)
    print('FIN-PRODUCIR', flush=True)
