# -*- coding: utf-8 -*-
"""Corta cada crudo en los dos angulos, le pega el audio de microfono sincronizado
y deja una carpeta por creativo con los dos videos y el wav."""
import sys, os, json, bisect, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
D = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = D + 'out2/'
c2 = json.load(open(D+'cam2.json'))
sync = json.load(open(D+'sync.json'))
FID = {'E': lib.FID['E'], 'D': lib.FID['D'], 'F': c2['F']['fid'], 'G': c2['G']['fid']}
PAREJA = {'E': 'F', 'D': 'G'}            # cam1 -> cam2
MIC = {'E': D+'mic_E.wav', 'D': D+'mic_D.wav'}

_idx = {}
def idx(L):
    if L not in _idx:
        pk = json.load(open(D+f'{L}_index.json'))
        _idx[L] = (pk, [p[0] for p in pk])
    return _idx[L]

def a_mic(t, L): s=sync[L]; return t + s['desfase0'] + s['deriva']*t
def de_mic(m, L): s=sync[L]; return (m - s['desfase0'])/(1 + s['deriva'])

def rango(L, t0, t1):
    pk, ts = idx(L)
    sel = pk[bisect.bisect_left(ts, t0): bisect.bisect_right(ts, t1)]
    if not sel: return None
    return min(p[1] for p in sel), max(p[1]+p[2] for p in sel)-1

def keyframe(sp, t0, t1, objetivo):
    """Ultimo keyframe de video <= objetivo dentro de la ventana ya bajada."""
    r = subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags',
                        '-of','csv=p=0','-read_intervals', f'{max(0,t0):.2f}%{t1:.2f}', sp],
                       capture_output=True, text=True)
    ks = []
    for ln in r.stdout.splitlines():
        p = ln.split(',')
        if len(p) < 2 or p[0] in ('N/A',''): continue
        if 'K' in p[1]:
            try: ks.append(float(p[0]))
            except ValueError: pass
    ks = [k for k in ks if k <= objetivo + 0.001]
    return max(ks) if ks else None

def correr(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(' '.join(cmd[:8]) + ' -> ' + r.stderr[-500:])

def un_angulo(L, s_cam, e_cam, destino_mp4, mic_wav):
    sp = D + f'{L}_sparse.mp4'
    r = rango(L, s_cam - 4, e_cam + 1.5)
    if not r: return None
    a, b = r
    lib.fetch(FID[L], sp, a, b)
    try:
        tk = keyframe(sp, s_cam - 4, s_cam + 0.5, s_cam)
        if tk is None: tk = s_cam
        dur = e_cam - tk
        tmp = destino_mp4 + '.v.mp4'
        correr(['ffmpeg','-v','error','-y','-ss',f'{tk:.3f}','-i',sp,'-t',f'{dur:.3f}',
                '-map','0:v:0','-an','-c','copy','-avoid_negative_ts','make_zero', tmp])
        # el audio arranca en el mismo instante real que el primer cuadro:
        # el desfase es el de ESTA camara, no el de su pareja
        m0 = a_mic(tk, L)
        return tk, dur, tmp, m0
    finally:
        subprocess.run(['fallocate','-p','-o',str(a),'-l',str(b-a+1), sp])

PAREJA_INV = {v: k for k, v in PAREJA.items()}

def hacer(n, c):
    L1 = c['L']; L2 = PAREJA[L1]; mic = MIC[L1]
    base = c['out'][:-4]
    carpeta = OUT + base + '/'
    os.makedirs(carpeta, exist_ok=True)
    hechos = []
    # --- angulo 1 ---
    r1 = un_angulo(L1, c['s'], c['e'], carpeta+base+'_cam1.mp4', mic)
    if not r1: return None
    tk1, dur1, tmp1, m0 = r1
    wav = carpeta + base + '.wav'
    correr(['ffmpeg','-v','error','-y','-ss',f'{m0:.4f}','-i',mic,'-t',f'{dur1:.3f}',
            '-c','copy', wav])
    correr(['ffmpeg','-v','error','-y','-i',tmp1,'-i',wav,'-map','0:v:0','-map','1:a:0',
            '-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-shortest',
            carpeta+base+'_cam1.mp4'])
    os.remove(tmp1); hechos.append('cam1')
    # --- angulo 2: mismo instante real, traducido a la linea de tiempo de la otra camara ---
    s2, e2 = de_mic(a_mic(c['s'], L1), L2), de_mic(a_mic(c['e'], L1), L2)
    if s2 >= 0:
        r2 = un_angulo(L2, s2, e2, carpeta+base+'_cam2.mp4', mic)
        if r2:
            tk2, dur2, tmp2, m02 = r2
            wav2 = carpeta + '.a2.wav'
            correr(['ffmpeg','-v','error','-y','-ss',f'{m02:.4f}','-i',mic,'-t',f'{dur2:.3f}','-c','copy', wav2])
            correr(['ffmpeg','-v','error','-y','-i',tmp2,'-i',wav2,'-map','0:v:0','-map','1:a:0',
                    '-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-shortest',
                    carpeta+base+'_cam2.mp4'])
            os.remove(tmp2); os.remove(wav2); hechos.append('cam2')
    else:
        print(f"  !! {base}: cam2 todavia no habia arrancado (empieza {-s2:.1f}s despues)", flush=True)
    return carpeta, hechos

if __name__ == '__main__':
    nuevo = json.load(open(D+'cortes_nuevos.json'))
    pedidos = sys.argv[1:] or sorted(nuevo, key=int)
    os.makedirs(OUT, exist_ok=True)
    for n in pedidos:
        c = nuevo[str(n)]
        base = c['out'][:-4]
        if os.path.exists(OUT+base+'/'+base+'_cam1.mp4') and os.path.exists(OUT+base+'/'+base+'.wav'):
            print(f"ya estaba {base}", flush=True); continue
        libre = shutil.disk_usage('/').free/2**30
        if libre < 14: print(f"PARO: quedan {libre:.1f} GB", flush=True); break
        t0 = time.time()
        res = hacer(n, c)
        if not res: print(f"FALLA {base}", flush=True); continue
        carpeta, hechos = res
        tam = sum(os.path.getsize(carpeta+f) for f in os.listdir(carpeta))
        print(f"LISTO {base}  {'+'.join(hechos)}  {tam/2**30:.2f} GB  {time.time()-t0:.0f}s", flush=True)
    print('FIN-PRODUCIR', flush=True)
