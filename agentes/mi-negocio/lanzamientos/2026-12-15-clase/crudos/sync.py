"""Mide el desfase y la deriva entre el audio de cada camara y la grabadora de microfono.

Dos etapas: busqueda global con envolvente de ataques (robusta pero gruesa) y refinado
con GCC-PHAT sobre la onda cruda (precision de milisegundos) en una ventana chica.
"""
import sys, os, json, bisect, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
from audio import leer
D = os.path.dirname(os.path.abspath(__file__)) + '/'
SR, HOP = 16000, 0.01

def ataques(x, sr=SR):
    n = int(HOP * sr); m = len(x) // n
    if m < 10: return np.zeros(0)
    e = np.log(np.sqrt((x[:m*n].reshape(m, n).astype(np.float64)**2).mean(1)) + 1e-10)
    o = np.diff(e, prepend=e[0]).clip(0, None)        # solo subidas de energia
    o -= o.mean(); s = o.std()
    return o / s if s > 0 else o

def rango(pk, t0, t1):
    ts = [p[0] for p in pk]
    sel = pk[bisect.bisect_left(ts, t0): bisect.bisect_right(ts, t1)]
    return min(p[1] for p in sel), max(p[1] + p[2] for p in sel) - 1

def correlar(corta, larga):
    N = 1 << (len(larga) + len(corta) - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(larga, N) * np.conj(np.fft.rfft(corta, N)), N)[:len(larga)]
    return c

def grueso(cam, mic, centro=None, radio=None):
    c = correlar(cam, mic)
    if centro is not None:
        lo, hi = max(0, int((centro-radio)/HOP)), min(len(c), int((centro+radio)/HOP))
        m = np.full(len(c), -np.inf); m[lo:hi] = c[lo:hi]; c = m
    i = int(np.argmax(c))
    finito = c[np.isfinite(c)]
    return i * HOP, (c[i] - finito.mean()) / (finito.std() + 1e-9)

def phat(a, b):
    """Retardo de 'a' dentro de 'b' (ambos del mismo largo), en segundos, por GCC-PHAT."""
    N = 1 << (len(a) + len(b)).bit_length()
    A, B = np.fft.rfft(a, N), np.fft.rfft(b, N)
    R = B * np.conj(A); R /= np.abs(R) + 1e-12
    c = np.fft.irfft(R, N)
    c = np.concatenate([c[-N//2:], c[:N//2]])
    i = int(np.argmax(c))
    return (i - N//2) / SR, (c[i] - c.mean()) / (c.std() + 1e-12)

def medir(nombre, sparse, indice, fid, mic_wav, ventanas, dur=40):
    pk = json.load(open(indice))
    micx = leer(mic_wav); mic_at = ataques(micx)
    print(f"\n=== {nombre} vs {os.path.basename(mic_wav)} ===", flush=True)

    # 1) bajo las ventanas y hago una busqueda global en cada una
    trozos, crudos = {}, []
    for t in ventanas:
        a, b = rango(pk, t - 0.5, t + dur + 0.5)
        lib.fetch(fid, sparse, a, b)
        camx = leer(sparse, ss=t, t=dur)
        subprocess.run(['fallocate', '-p', '-o', str(a), '-l', str(b - a + 1), sparse])
        if len(camx) < SR: print(f"  t={t}: sin audio", flush=True); continue
        trozos[t] = camx
        off, pico = grueso(ataques(camx), mic_at)
        crudos.append((t, off - t, pico))
        print(f"  global  t={t:>6.0f}s  desfase {off-t:+9.2f}s  pico {pico:5.1f}", flush=True)
    if not crudos: return {"ventanas": []}

    # 2) consenso: me quedo con la mediana de los desfases que mas se repiten
    cand = sorted(crudos, key=lambda r: -r[2])
    ref = cand[0][1]
    cerca = [d for _, d, _ in crudos if abs(d - ref) < 5]
    if len(cerca) < 2:
        for _, d, _ in cand:
            c = [x for _, x, _ in crudos if abs(x - d) < 5]
            if len(c) > len(cerca): cerca, ref = c, d
    ancla = float(np.median(cerca))
    print(f"  consenso: {len(cerca)}/{len(crudos)} ventanas en {ancla:+.2f}s", flush=True)

    # 3) busqueda acotada + refinado fino en cada ventana
    res = []
    for t, camx in trozos.items():
        off, pico = grueso(ataques(camx), mic_at, centro=t + ancla, radio=5)
        ini = int(off * SR); trozo = micx[ini:ini + len(camx)]
        fino, nitidez = (0.0, 0.0)
        if len(trozo) == len(camx): fino, nitidez = phat(camx, trozo)
        if abs(fino) > 1.0: fino, nitidez = 0.0, 0.0      # refinado descartado
        total = off - t + fino
        res.append({"t": t, "desfase": round(total, 4), "pico": round(pico, 1), "nitidez": round(nitidez, 1)})
        print(f"  fino    t={t:>6.0f}s  desfase {total:+9.4f}s  pico {pico:5.1f}  nitidez {nitidez:5.1f}", flush=True)
    buenos = [r for r in res if r["nitidez"] > 8]
    if len(buenos) >= 2:
        t1, d1 = buenos[0]["t"], buenos[0]["desfase"]; t2, d2 = buenos[-1]["t"], buenos[-1]["desfase"]
        deriva = (d2 - d1) / (t2 - t1)
        print(f"  --> desfase en t=0: {d1 - deriva*t1:+.4f}s | deriva {deriva*1e6:+.1f} ppm "
              f"({deriva*3600:+.2f}s por hora)", flush=True)
        return {"ventanas": res, "desfase0": d1 - deriva*t1, "deriva": deriva}
    return {"ventanas": res}

if __name__ == '__main__':
    c2 = json.load(open(D + 'cam2.json'))
    trabajos = [
        ("E", "cam1 pizarra", D+'E_sparse.mp4', D+'E_index.json', lib.FID['E'], D+'mic_E.wav', [300, 1500, 2700, 3900]),
        ("F", "cam2 pizarra", D+'F_sparse.mp4', D+'F_index.json', c2['F']['fid'], D+'mic_E.wav', [300, 1500, 2700, 3900]),
        ("D", "cam1 podcast", D+'D_sparse.mp4', D+'D_index.json', lib.FID['D'],   D+'mic_D.wav', [60, 250, 450, 640]),
        ("G", "cam2 podcast", D+'G_sparse.mp4', D+'G_index.json', c2['G']['fid'], D+'mic_D.wav', [60, 250, 450, 640]),
    ]
    salida = {}
    for letra, desc, sp, idx, fid, mic, vent in trabajos:
        salida[letra] = medir(f"{letra} {desc}", sp, idx, fid, mic, vent)
        salida[letra]["mic"] = os.path.basename(mic)
    json.dump(salida, open(D+'sync.json','w'), indent=1)
    print("\nFIN-SYNC", flush=True)
