import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import leer
from faster_whisper import WhisperModel

modelo = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
for path in sys.argv[1:]:
    sal = os.path.splitext(path)[0] + ".json"
    if os.path.exists(sal):
        print("ya estaba", sal, flush=True); continue
    t0 = time.time()
    a = leer(path)
    segs, info = modelo.transcribe(a, language="es", vad_filter=True, word_timestamps=True,
                                   condition_on_previous_text=False)
    out = []
    for s in segs:
        out.append({"s": round(s.start, 2), "e": round(s.end, 2), "txt": s.text.strip(),
                    "w": [{"s": round(w.start, 2), "e": round(w.end, 2), "t": w.word} for w in (s.words or [])]})
        if len(out) % 50 == 0:
            print(f"  {path}: {len(out)} segs, hasta {s.end/60:.1f} min, {time.time()-t0:.0f}s", flush=True)
    json.dump(out, open(sal, "w"), ensure_ascii=False)
    print(f"LISTO {sal}: {len(out)} segmentos en {time.time()-t0:.0f}s", flush=True)
print("FIN-TRANSCRIPCION", flush=True)
