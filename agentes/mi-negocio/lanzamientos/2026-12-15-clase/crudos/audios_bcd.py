"""Para cada video en la carpeta de crudos sin .wav en Audios: baja por API, extrae y sube."""
import sys, os, json, subprocess, time
D = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, D)
import lib
T = D + 'aud/'
os.makedirs(T, exist_ok=True)

def ls_ids(folder, mime):
    q = f"'{folder}' in parents and trashed=false and mimeType contains '{mime}'"
    out, tok = [], None
    while True:
        args = ['curl','-s','-G','https://www.googleapis.com/drive/v3/files',
                '--data-urlencode','q='+q,'--data-urlencode','fields=files(id,name,size),nextPageToken',
                '--data-urlencode','pageSize=200']
        if tok: args += ['--data-urlencode','pageToken='+tok]
        d = json.loads(subprocess.run(args, capture_output=True, text=True).stdout)
        if 'error' in d: raise Exception(str(d['error'])[:200])
        out += d.get('files', [])
        tok = d.get('nextPageToken')
        if not tok: return out

vids = ls_ids(lib.CRUDOS, 'video')
have = lib.listar(lib.AUDIOS, 'audio')
# los wav de los cortes locales los sube subir.py; aca solo los que ya estan en Drive
local = set(os.listdir(D + 'out')) if os.path.isdir(D + 'out') else set()
todo = [v for v in sorted(vids, key=lambda x: x['name'])
        if v['name'].replace('.mp4', '.wav') not in have
        and v['name'].replace('.mp4', '.wav') not in local]
print(f'{len(vids)} videos en Drive, {len(have)} audios, faltan {len(todo)}', flush=True)
for v in todo:
    name = v['name'].replace('.mp4', '.wav')
    mp, wav = T + 'v.mp4', T + name
    t = time.time()
    size = int(v['size'])
    try:
        lib.download_to(v['id'], mp, size)
    except Exception as ex:
        print(f'FAIL-BAJADA {v["name"]} {ex}', flush=True); continue
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',mp,'-vn',
                    '-c:a','pcm_s16le','-ar','48000','-y',wav], check=True)
    os.remove(mp)
    ok, det = lib.upload(wav, name, lib.AUDIOS, 'audio/wav')
    print((f'AUDIO {name} {os.path.getsize(wav)/1024**2:.0f}MB en {time.time()-t:.0f}s')
          if ok else f'AUDIO-FALLO {det} {name}', flush=True)
    if ok: os.remove(wav)
print('FIN-AUDIOS-DRIVE', flush=True)
