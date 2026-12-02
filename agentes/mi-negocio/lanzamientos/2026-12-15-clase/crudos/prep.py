"""Arma el sparse + indice de paquetes de un master, bajando solo las cajas que no son mdat."""
import sys, os, struct, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
D = os.path.dirname(os.path.abspath(__file__)) + '/'

def preparar(letra, fid, size):
    sp = D + f'{letra}_sparse.mp4'
    if not os.path.exists(sp) or os.path.getsize(sp) != size:
        with open(sp, 'wb') as f: f.truncate(size)
        o = 0
        while o < size:
            h = lib.get(fid, o, o + 15)
            s, t = struct.unpack('>I4s', h[:8])
            if s == 1: s = struct.unpack('>Q', h[8:16])[0]
            print(f'  caja {t.decode(errors="replace")} en {o} de {s} bytes', flush=True)
            if t != b'mdat':
                lib.fetch(fid, sp, o, o + s - 1)
            else:
                with open(sp, 'r+b') as f: f.seek(o); f.write(h)
            if s == 0: break
            o += s
    idx = D + f'{letra}_index.json'
    if not os.path.exists(idx):
        t0 = time.time()
        r = subprocess.run(['ffprobe','-v','error','-show_entries','packet=pts_time,size,pos,stream_index',
                            '-of','csv=p=0', sp], capture_output=True, text=True)
        pk = []
        for ln in r.stdout.splitlines():
            p = ln.split(',')
            if len(p) < 4 or p[0] in ('N/A','') or p[2] in ('N/A',''): continue
            try: pk.append((float(p[1]), int(p[3]), int(p[2]), int(p[0])))
            except ValueError: continue
        pk.sort()
        json.dump(pk, open(idx, 'w'))
        print(f'INDICE-{letra} {len(pk)} paquetes en {time.time()-t0:.0f}s', flush=True)
    return sp, idx

if __name__ == '__main__':
    c2 = json.load(open(D + 'cam2.json')) if os.path.exists(D + 'cam2.json') else {}
    for letra in sys.argv[1:]:
        fid = c2[letra]['fid'] if letra in c2 else lib.FID[letra]
        size = c2[letra]['size'] if letra in c2 else lib.SIZE[letra]
        print(f'=== {letra} ({size/2**30:.2f} GB) ===', flush=True)
        preparar(letra, fid, size)
    print('FIN-PREP', flush=True)
