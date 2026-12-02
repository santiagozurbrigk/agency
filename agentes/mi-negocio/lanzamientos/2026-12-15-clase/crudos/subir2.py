# -*- coding: utf-8 -*-
"""Sube cada crudo terminado a su propia carpeta en Drive y libera el disco."""
import sys, os, json, time, subprocess, urllib.parse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
D = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = D + 'out2/'
RAIZ_NOMBRE = 'Crudos clase 15-12 · definitivos'
MI_UNIDAD = '0AD3YXr2SepgZUk9PVA'
API = 'https://www.googleapis.com/drive/v3/files'

def api(metodo, url, *extra):
    r = subprocess.run(['curl','-s','--max-time','120','-X',metodo,url,*extra], capture_output=True, text=True)
    try: return json.loads(r.stdout or '{}')
    except json.JSONDecodeError: return {'error': {'message': r.stdout[:200]}}

def buscar_carpeta(nombre, padre):
    q = f"name = '{nombre}' and '{padre}' in parents and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    d = api('GET', API + '?' + urllib.parse.urlencode(
        {'q': q, 'fields': 'files(id,name)', 'supportsAllDrives': 'true', 'includeItemsFromAllDrives': 'true'}))
    f = d.get('files') or []
    return f[0]['id'] if f else None

def crear_carpeta(nombre, padre):
    hay = buscar_carpeta(nombre, padre)
    if hay: return hay
    d = api('POST', API + '?supportsAllDrives=true', '-H', 'Content-Type: application/json',
            '--data-binary', json.dumps({'name': nombre, 'parents': [padre],
                                         'mimeType': 'application/vnd.google-apps.folder'}))
    if 'id' not in d: raise RuntimeError(f'no pude crear {nombre}: {d}')
    return d['id']

def listar(padre):
    out, tok = set(), None
    while True:
        p = {'q': f"'{padre}' in parents and trashed = false", 'fields': 'nextPageToken,files(name,size)',
             'pageSize': '1000', 'supportsAllDrives': 'true', 'includeItemsFromAllDrives': 'true'}
        if tok: p['pageToken'] = tok
        d = api('GET', API + '?' + urllib.parse.urlencode(p))
        for f in d.get('files', []): out.add(f['name'])
        tok = d.get('nextPageToken')
        if not tok: return out

def terminados():
    """Carpetas que producir.py ya dio por cerradas."""
    if not os.path.exists(D+'producir.log'): return []
    return [ln.split()[1] for ln in open(D+'producir.log') if ln.startswith('LISTO ')]

def subir_carpeta(base, raiz):
    carp = OUT + base + '/'
    if not os.path.isdir(carp): return False
    if any(f.endswith(('_cam1.mp4','_cam2.mp4')) for f in os.listdir(carp)):
        return False                      # todavia en obra, lo dejo para la vuelta siguiente
    destino = crear_carpeta(base, raiz)
    ya = listar(destino)
    for f in sorted(os.listdir(carp)):
        ruta = carp + f
        if f in ya:
            os.remove(ruta); continue
        mime = 'video/mp4' if f.endswith('.mp4') else 'audio/wav'
        for intento in range(4):
            ok, det = lib.upload(ruta, f, destino, mime)
            if ok: break
            print(f"   reintento {f}: {det}", flush=True); time.sleep(20)
        else:
            print(f"   FALLA {f}", flush=True); return False
        os.remove(ruta)
    try: os.rmdir(carp)
    except OSError: pass
    return True

if __name__ == '__main__':
    raiz = crear_carpeta(RAIZ_NOMBRE, MI_UNIDAD)
    print(f"carpeta raiz: {raiz}", flush=True)
    vistos = set()
    ocioso = 0
    while True:
        pendientes = [b for b in terminados() if b not in vistos and os.path.isdir(OUT+b)]
        if not pendientes:
            if os.path.exists(D+'producir.log') and 'FIN-PRODUCIR' in open(D+'producir.log').read():
                ocioso += 1
                if ocioso > 2: break
            time.sleep(20); continue
        ocioso = 0
        for base in pendientes:
            t0 = time.time()
            tam = sum(os.path.getsize(OUT+base+'/'+f) for f in os.listdir(OUT+base))
            if subir_carpeta(base, raiz):
                vistos.add(base)
                open(D+'subidos/'+base, 'w').close()
                print(f"SUBIDO {base}  {tam/2**30:.2f} GB en {time.time()-t0:.0f}s  "
                      f"(libre {shutil.disk_usage('/').free/2**30:.0f} GB)", flush=True)
            else:
                print(f"PENDIENTE {base}", flush=True)
    print('FIN-SUBIDA2', flush=True)
