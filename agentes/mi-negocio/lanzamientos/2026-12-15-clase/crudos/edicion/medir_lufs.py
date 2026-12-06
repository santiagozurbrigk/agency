# -*- coding: utf-8 -*-
"""Mide el volumen integrado (LUFS) y el pico real (dBTP) de cada video.

Instagram y Facebook normalizan a -14 LUFS: lo que viene mas bajo suena mas
bajo que el resto del feed y lo que viene mas alto se lo bajan ellos.

    python3 -I medir_lufs.py <video.mp4> [...]
"""
import os, re, subprocess, sys


def medir(video):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', video, '-af', 'ebur128=peak=true',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    cola = r[r.rfind('Summary:'):] if 'Summary:' in r else r
    lufs = re.search(r'I:\s*(-?[\d.]+) LUFS', cola)
    pico = re.search(r'Peak:\s*(-?[\d.]+) dBFS', cola)
    return (float(lufs.group(1)) if lufs else None,
            float(pico.group(1)) if pico else None)


if __name__ == '__main__':
    for v in sys.argv[1:]:
        lufs, pico = medir(v)
        n = os.path.basename(os.path.dirname(v))[:30]
        falta = '' if lufs is None else f'  (le faltan {-14 - lufs:+.1f} dB)'
        print(f"{n:<32} {lufs if lufs is not None else '?':>7} LUFS · pico "
              f"{pico if pico is not None else '?':>6} dBTP{falta}", flush=True)
