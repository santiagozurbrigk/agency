import sys, os, struct, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
D = os.path.dirname(os.path.abspath(__file__)) + '/'
L, fid, size = 'E', lib.FID['E'], lib.SIZE['E']
sp = D + 'E_sparse.mp4'
if not os.path.exists(sp) or os.path.getsize(sp) != size:
    with open(sp, 'wb') as f: f.truncate(size)
    o = 0
    while o < size:
        h = lib.get(fid, o, o + 15)
        s, t = struct.unpack('>I4s', h[:8])
        if s == 1: s = struct.unpack('>Q', h[8:16])[0]
        print('box', t.decode('latin1'), 'off', o, 'size', s, flush=True)
        if t != b'mdat':
            lib.fetch(fid, sp, o, o + s - 1)
        else:
            with open(sp, 'r+b') as f: f.seek(o); f.write(h)
        if s == 0: break
        o += s
    print('MOOV-OK', flush=True)
t = time.time()
out = subprocess.run(['ffprobe','-v','quiet','-show_entries','packet=pts_time,size,pos',
                      '-of','csv=p=0', sp], capture_output=True, text=True).stdout
pk = []
for l in out.splitlines():
    p = l.split(',')
    if len(p) >= 3 and p[0] != 'N/A' and p[2] != 'N/A':
        pk.append((float(p[0]), int(p[2]), int(p[1])))
pk.sort()
json.dump(pk, open(D + 'E_index.json', 'w'))
print(f'INDEX-E {len(pk)} paquetes en {time.time()-t:.0f}s', flush=True)
