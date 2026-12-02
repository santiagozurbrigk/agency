"""Sube lo que haya en out/ y que falte en Drive. Idempotente: relanzable."""
import sys, os, time
D = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, D)
import lib
OUT = D + 'out/'

vids = lib.listar(lib.CRUDOS, 'video')
auds = lib.listar(lib.AUDIOS, 'audio')
print(f'en Drive: {len(vids)} videos, {len(auds)} audios', flush=True)

tareas = []
for f in sorted(os.listdir(OUT)):
    p = OUT + f
    if not os.path.isfile(p) or f.startswith('tmp_'): continue
    if f.endswith('.mp4') and f not in vids:   tareas.append((p, f, lib.CRUDOS, 'video/mp4'))
    elif f.endswith('.wav') and f not in auds: tareas.append((p, f, lib.AUDIOS, 'audio/wav'))
    elif f.endswith(('.mp4', '.wav')):
        os.remove(p); print(f'YA-ESTABA {f} (borrado local)', flush=True)

print(f'por subir: {len(tareas)}', flush=True)
for p, f, parent, mime in tareas:
    mb = os.path.getsize(p) / 1024**2
    for intento in range(4):
        if intento: time.sleep(20 * intento)
        t = time.time()
        ok, det = lib.upload(p, f, parent, mime)
        if ok:
            print(f'SUBIDO {f} {mb:.0f}MB en {time.time()-t:.0f}s', flush=True)
            os.remove(p); break
        print(f'REINTENTO {f} ({det})', flush=True)
    else:
        print(f'FALLO {f}', flush=True)
print('FIN-SUBIDA', flush=True)
