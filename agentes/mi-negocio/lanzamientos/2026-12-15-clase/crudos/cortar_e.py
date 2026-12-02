import sys, os, json, bisect, subprocess, time, shutil
D = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, D)
import lib

JOBS = json.load(open('/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/crudos/jobs.json'))
pk = json.load(open(D + 'E_index.json'))
pk = [tuple(x) for x in pk]
ts = [x[0] for x in pk]
sp = D + 'E_sparse.mp4'
fid = lib.FID['E']
OUT = D + 'out/'
os.makedirs(OUT, exist_ok=True)

# Processing order: the 6 missing videos first (26-31), then the WAV-only ones (17-25).
by_out = {j['out']: j for j in JOBS}
orden = [j for j in JOBS if j['letra'] == 'E']
orden.sort(key=lambda j: j['s'])
nuevos = [j for j in orden if int(j['out'][:2]) >= 26]
viejos = [j for j in orden if int(j['out'][:2]) < 26]
plan = nuevos + viejos

def rango(j):
    sel = pk[bisect.bisect_left(ts, max(0, j['s'] - 8)): bisect.bisect_right(ts, j['e'] + 2)]
    a = min(x[1] for x in sel)
    b = max(x[1] + x[2] for x in sel) - 1
    return a, b

for i, j in enumerate(plan):
    n = int(j['out'][:2])
    quiere_video = n >= 26
    mp4 = OUT + j['out']
    wav = OUT + j['out'].replace('.mp4', '.wav')
    if os.path.exists(wav) and (not quiere_video or os.path.exists(mp4)):
        print(f'SKIP {j["out"]}', flush=True); continue
    free = shutil.disk_usage(D).free
    if free < 12 * 1024**3:
        print(f'ABORT poco espacio: {free/1024**3:.1f} GB', flush=True); break
    a, b = rango(j)
    t = time.time()
    try:
        lib.fetch(fid, sp, a, b)
    except Exception as ex:
        print(f'FAIL-BAJADA {j["out"]} {ex}', flush=True); break
    dl = time.time() - t
    tmp = mp4 if quiere_video else OUT + 'tmp_' + j['out']
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(j['s']),'-i',sp,
                    '-t',str(j['e'] - j['s']),'-map','0','-c','copy',
                    '-avoid_negative_ts','make_zero','-y',tmp], check=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',tmp,'-vn',
                    '-c:a','pcm_s16le','-ar','48000','-y',wav], check=True)
    if not quiere_video: os.remove(tmp)
    # free the byte range, keeping what the next job needs
    hasta = b
    if i + 1 < len(plan):
        na, _ = rango(plan[i + 1])
        if a <= na <= b: hasta = na - 1
    if hasta >= a:
        subprocess.run(['fallocate','-p','-o',str(a),'-l',str(hasta - a + 1), sp])
    print(f'LISTO {j["out"]} rango={(b-a+1)/1024**3:.2f}GB bajada={dl:.0f}s '
          f'wav={os.path.getsize(wav)/1024**2:.0f}MB video={"si" if quiere_video else "no"}', flush=True)
print('FIN-CORTES', flush=True)
