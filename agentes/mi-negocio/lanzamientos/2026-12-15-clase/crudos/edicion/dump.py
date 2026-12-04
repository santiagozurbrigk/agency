import json, sys, glob, os
pat = sys.argv[1]
for bp in sorted(glob.glob('reels/*/bloques.json')):
    base = os.path.basename(os.path.dirname(bp))
    if not base.startswith(tuple(pat.split(','))): continue
    bl = json.load(open(bp))
    print(f"\n### {base}  ({len(bl)} bloques, dura {bl[-1]['out']:.0f}s)")
    prev = None
    for b in bl:
        gap = f"{b['in']-prev:.2f}" if prev else "-"
        print(f"{b['n']:>3} [{b['in']:>7.2f}-{b['out']:>7.2f} {b['out']-b['in']:>5.2f}s g{gap:>5}] {b['texto']}")
        prev = b['out']
