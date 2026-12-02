import subprocess, os, time, json

SIZE = {"A":1669105543,"B":2790042462,"C":764807853,"D":9073215977,"E":50826473052}
FID  = {"A":"1wF6-Xox3pPhIv_9Rvb0ZtFCmrwF2-y57","B":"1RBXFgirrGp08xhaApjt5qgRWxi3foX2L",
        "C":"1wQvSw8bzYn_E6ZLkDgnvioeXyOxR3yYL","D":"1XIhd8L-OAnd7vImYB9j7aK9cnUSzgDl_",
        "E":"1TkPLj6w7RfYQ6Ql0urBnq_43uRlUFyg0"}
CRUDOS = "1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ"
AUDIOS = "1Tf0ZhO6BuBDFm6wYpvX6ie1V69VCFmV_"

def _anon(fid):  return f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
def _api(fid):   return f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media&supportsAllDrives=true"

def get(fid, a, b):
    """Bytes [a,b] inclusive. Tries the anonymous route, falls back to the API (proxy adds the token)."""
    want = b - a + 1
    last = ""
    for k in range(14):
        if k: time.sleep(min(45, 3 * k))
        url = _anon(fid) if k % 2 == 0 else _api(fid)
        r = subprocess.run(['curl','-s','-L','-A','Mozilla/5.0','--max-time','900',
                            '-r', f'{a}-{b}', url], capture_output=True)
        d = r.stdout
        if len(d) == want: return d
        last = f'len={len(d)} url={"anon" if k%2==0 else "api"}'
    raise Exception(f'short read {a}-{b}: {last}')

def fetch(fid, path, a, b, chunk=96*1024*1024):
    """Download [a,b] into an existing (sparse) file at the same offsets."""
    with open(path, 'r+b') as f:
        o = a
        while o <= b:
            e = min(b, o + chunk - 1)
            f.seek(o); f.write(get(fid, o, e)); o = e + 1

def download_whole(L, path):
    """Download a whole master with resume, verifying the final size."""
    size = SIZE[L]; fid = FID[L]
    have = os.path.getsize(path) if os.path.exists(path) else 0
    if have == size: return
    if have > size: os.remove(path); have = 0
    mode = 'r+b' if have else 'wb'
    with open(path, mode) as f:
        f.seek(have)
        o = have
        while o < size:
            e = min(size - 1, o + 256*1024*1024 - 1)
            f.write(get(fid, o, e)); f.flush(); o = e + 1
    got = os.path.getsize(path)
    if got != size: raise Exception(f'{L}: bajo {got} de {size}')

def upload(path, name, parent, mime):
    """Resumable upload to Drive. Returns (ok, detail)."""
    meta = json.dumps({'name': name, 'parents': [parent]})
    h = subprocess.run(['curl','-s','-D','-','-o','/dev/null','-X','POST',
         'https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable',
         '-H','Content-Type: application/json; charset=UTF-8',
         '-H','X-Upload-Content-Type: ' + mime, '-d', meta],
        capture_output=True, text=True).stdout
    loc = [l.split(': ',1)[1].strip() for l in h.splitlines() if l.lower().startswith('location:')]
    if not loc:
        first = h.splitlines()[0] if h.splitlines() else '(sin respuesta)'
        return False, f'init-fail {first}'
    out = subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','--max-time','7200',
         '-X','PUT', loc[0], '-H','Content-Type: ' + mime, '--upload-file', path],
        capture_output=True, text=True).stdout.strip()
    return (out in ('200','201')), out

def listar(folder, mime):
    q = f"'{folder}' in parents and trashed=false and mimeType contains '{mime}'"
    names, tok = set(), None
    while True:
        args = ['curl','-s','-G','https://www.googleapis.com/drive/v3/files',
                '--data-urlencode','q='+q,'--data-urlencode','fields=files(name),nextPageToken',
                '--data-urlencode','pageSize=200']
        if tok: args += ['--data-urlencode','pageToken='+tok]
        d = json.loads(subprocess.run(args, capture_output=True, text=True).stdout)
        if 'error' in d: raise Exception(str(d['error'])[:200])
        names |= {f['name'] for f in d.get('files', [])}
        tok = d.get('nextPageToken')
        if not tok: return names

def download_to(fid, path, size, chunk=128*1024*1024):
    """Baja un archivo entero de Drive a disco por tramos, con reanudacion."""
    have = os.path.getsize(path) if os.path.exists(path) else 0
    if have > size: os.remove(path); have = 0
    with open(path, 'r+b' if have else 'wb') as f:
        f.seek(have); o = have
        while o < size:
            e = min(size - 1, o + chunk - 1)
            f.write(get(fid, o, e)); f.flush(); o = e + 1
    got = os.path.getsize(path)
    if got != size: raise Exception(f'bajo {got} de {size}')
