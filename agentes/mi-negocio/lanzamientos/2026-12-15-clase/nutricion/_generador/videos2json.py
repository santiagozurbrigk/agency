"""Arma videos.json (los videos que graba Manu, por día) desde videos-a-grabar.md,
con el guion completo sacado de whatsapp-nutricion.md y wins-discord.md."""
import re, json, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
V = open(os.path.join(B, 'videos-a-grabar.md')).read()
W = open(os.path.join(B, 'whatsapp-nutricion.md')).read()
WD = open(os.path.join(B, 'wins-discord.md')).read()

def clean(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
    s = re.sub(r'`([^`]+)`', r'\1', s)
    return s

def dayblock(md, n):
    m = re.search(r'(?m)^## DÍA %d .*?(?=^## |\Z)' % n, md, re.S)
    return m.group(0) if m else ''

def unquote(block):
    out = []
    for l in block.split('\n'):
        if l.startswith('>'):
            out.append(l[1:].lstrip())
        elif l.startswith('**') and l.rstrip().endswith('**'):
            out.append('\n▸ ' + clean(l))
        elif l.startswith('- '):
            out.append('· ' + clean(l[2:]))
        elif l.strip() == '':
            out.append('')
        elif not l.startswith('#'):
            out.append(clean(l))
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()

def long_video(n):
    d = dayblock(W, n)
    i = d.index('### 19:00 · 🎥 Video largo'); j = d.index('**Texto que va debajo', i)
    body = d[i:j].split('\n', 1)[1]
    body = re.sub(r'^\*\*Formato:\*\*.*\n', '', body.strip() + '\n')
    return unquote(body)

def note(n, anchor):
    d = dayblock(W, n)
    i = d.index(anchor)
    g = re.search(r'Guion \(modo Manu\):\**\n', d[i:])
    s = i + g.end(); e = d.index('**Texto debajo', s)
    return unquote(d[s:e])

def win(v):
    m = re.search(r'(?m)^### %s · .*?(?=^### |\Z)' % v, WD, re.S)
    blk = m.group(0).split('\n', 1)[1]
    blk = blk.split('**Texto debajo:**')
    main = unquote(blk[0])
    if len(blk) > 1:
        main += '\n\nTEXTO DEBAJO\n' + clean(blk[1].strip())
    return main

DAYKEY = {'1': 'd1', '2': 'd2', '3': 'd3', '4': 'd4', '5': 'd5', '6': 'd6', '7': 'd7'}
out = {'days': {}, 'resumen': [], 'tandas': [], 'reglas': ''}
cur = None
for sec in re.split(r'(?m)^(?=## )', V):
    h = sec.split('\n', 1)[0]
    m = re.match(r'## Día (\d) · (.*)', h)
    if m: cur = DAYKEY[m.group(1)]
    elif h.startswith('## Día de cierre'): cur = 'post'
    else: cur = None
    if h.startswith('## Resumen'):
        for l in sec.split('\n'):
            c = [x.strip() for x in l.strip().strip('|').split('|')]
            if l.startswith('|') and len(c) == 6 and c[0] not in ('Día', '---') and not set(c[0]) <= set('-'):
                out['resumen'].append(c)
    if h.startswith('## Cuándo grabar'):
        for l in sec.split('\n'):
            c = [clean(x.strip()) for x in l.strip().strip('|').split('|')]
            if l.startswith('|') and len(c) == 4 and c[0] not in ('Tanda',) and not set(c[0]) <= set('-'):
                out['tandas'].append(c)
        r = re.search(r'\*\*Para todas las tomas:\*\*(.*)', sec)
        if r: out['reglas'] = clean(r.group(1).strip())
    if not cur: continue
    vids = []
    for vs in re.split(r'(?m)^(?=### )', sec)[1:]:
        head = vs.split('\n', 1)[0][4:]
        parts = [p.strip() for p in head.split(' · ')]
        hora = parts[0]; req = parts[-1]
        dura = parts[-2] if len(parts) > 3 else ''
        title = ' · '.join(parts[1:-2] if len(parts) > 3 else parts[1:-1])
        fields = []
        for l in vs.split('\n'):
            fm = re.match(r'^- \*\*(.+?):\*\*\s*(.*)', l)
            if fm and fm.group(1) != 'Guion':
                fields.append([fm.group(1), clean(fm.group(2))])
        g = ''
        vm = re.match(r'(V\d)', title)
        inline = re.search(r'^- \*\*Guion:\*\*\s*«(.+)»\s*$', vs, re.M)
        if vm: g = win(vm.group(1))
        elif inline: g = inline.group(1)
        elif 'Video largo' in title: g = long_video(int(cur[1]))
        elif cur in ('d2', 'd3', 'd4') and 'Nota de video' in title: g = note(int(cur[1]), '### 14:00 · 🎥 Nota de video')
        elif cur == 'd7' and 'Nota de voz' in title: g = note(7, '**14:00 · 🎥 Nota de voz')
        vids.append({'hora': hora, 'titulo': clean(title), 'dura': dura, 'req': req, 'fields': fields, 'guion': g})
    out['days'][cur] = vids
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'videos.json'), 'w'), ensure_ascii=False, indent=1)
for k, v in out['days'].items():
    print(k, [(x['hora'], x['titulo'][:30], x['req'], len(x['guion'])) for x in v])
