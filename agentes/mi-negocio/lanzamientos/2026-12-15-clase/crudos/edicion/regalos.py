# -*- coding: utf-8 -*-
"""Encuentra en que segundo del reel nombra cada regalo."""
import json, os, re, sys, unicodedata
D = os.path.dirname(os.path.abspath(__file__)) + '/'

CLAVES = [
    (1, ['agente que filtra', 'agente que te filtra', 'agente filtro',
         'agente que no solamente busca']),
    (2, ['estrategia para', 'plan paso a paso', 'plan personalizado',
         'plan para que puedas']),
    (3, ['sistema que renueva', 'sistema de agentes', 'sistema de inteligencia',
         'renueva tus creativos', 'renueva los creativos', 'sistema que uso',
         'sistema que arrenueva', 'sistema que me renueve', 'sistema que renova',
         'sistema que reanuda', 'sistema que arrasnua', 'sistema que arremota']),
]

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ ]', '', t)

def reloj(base):
    carp = D + 'reels/' + base + '/'
    ed = json.load(open(carp + 'edicion.json'))
    pal = json.load(open(carp + 'palabras.json'))['palabras']
    q, t = [], 0.0
    for s in ed['segmentos']:
        for w in pal:
            if w['s'] >= s['in'] - 0.02 and w['e'] <= s['out'] + 0.05:
                q.append({'w': w['w'], 's': round(t + w['s'] - s['in'], 3),
                          'e': round(t + min(w['e'], s['out']) - s['in'], 3)})
        t += s['out'] - s['in']
    return q, round(t, 2)

def menciones(base):
    q, dur = reloj(base)
    N = [norm(w['w']) for w in q]
    out = {}
    for n, frases in CLAVES:
        for f in frases:
            p = norm(f).split()
            for i in range(len(N) - len(p) + 1):
                if N[i:i+len(p)] == p:
                    out[n] = (q[i]['s'], q[min(i+len(p)+6, len(q)-1)]['e'])
                    break
            if n in out: break
    return out, dur

if __name__ == '__main__':
    for base in sorted(os.listdir(D + 'reels')):
        if not os.path.exists(D + 'reels/' + base + '/edicion.json'): continue
        m, dur = menciones(base)
        txt = ' · '.join(f"R{n}:{a:.1f}-{b:.1f}" for n, (a, b) in sorted(m.items()))
        print(f"  {base[:38]:<40} {dur:>6.1f}s   {txt if m else 'no nombra los regalos'}")
