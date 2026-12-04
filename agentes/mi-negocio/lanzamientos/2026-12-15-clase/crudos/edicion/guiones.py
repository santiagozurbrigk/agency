# -*- coding: utf-8 -*-
"""Lee los guiones escritos: que dice Manu y donde van las capturas.

Hay dos formatos. Los ads de adquisicion encierran lo hablado en «comillas»; los de
nutricion, reminder y VSL lo ponen en lineas que arrancan con «>». Las marcas visuales
van entre corchetes, a veces adentro de backticks.
"""
import re, os, sys

ADS = '/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/ads/'
FUENTES = ['guiones-ads.md', 'nutricion-reminder.md', 'post-clase-y-vsl.md']
VISUAL = re.compile(r'`?\[(?:CAPTURAS?|Edición|GRÁFICO|EN PANTALLA)\s*[:·]?\s*(.+?)\]`?\s*$')

def _codigo(enc):
    """el codigo de un encabezado, o None si es un bloque que cuelga del anterior"""
    t = enc.strip()
    if re.match(r'^VSL de registro', t): return 'VSL-REGISTRO'
    if re.match(r'^VSL de la thank you', t): return 'VSL-THANKYOU'
    m = re.match(r'^([A-Z][A-Za-z0-9]*(?:-[a-z0-9]+)*)\s+·', t)
    if m and not re.match(r'^(Bloque|Datos|Anuncios|Antes|Comprobantes|Nutrición|Reminder|Cómo|En)\b', t):
        return m.group(1)
    return None

def leer():
    guiones, codigo = {}, None
    for f in FUENTES:
        for linea in open(ADS + f):
            enc = re.match(r'^(#{2,3}) +(.*)$', linea)
            if enc:
                c = _codigo(enc.group(2))
                if c: codigo = c; guiones.setdefault(c, [])
                elif enc.group(1) == '##': codigo = None     # seccion sin guion
                continue
            if not codigo: continue
            l = linea.strip()
            v = VISUAL.match(l)
            if v:
                guiones[codigo].append(('visual', v.group(1).strip())); continue
            if l.startswith('>'):
                d = re.sub(r'^>\s*', '', l)
                d = re.sub(r'^\*\*[^*]*:\*\*\s*', '', d)      # "**Versión A (…):**"
                d = re.sub(r'`\[.*?\]`', '', d).strip()
                if d: guiones[codigo].append(('dice', d))
                continue
            for d in re.findall(r'«(.+?)»', l):
                guiones[codigo].append(('dice', d.strip()))
    return {k: v for k, v in guiones.items() if v}

def codigo_de(base):
    m = re.match(r'\d+_(?:ADQ|NUT|REM)-([A-Za-z0-9-]+?)(?:-t\d)?_', base)
    if m: return m.group(1)
    if base.startswith('01_VSL-REGISTRO'): return 'VSL-REGISTRO'
    if base.startswith('02_VSL-THANKYOU'): return 'VSL-THANKYOU'
    return None

if __name__ == '__main__':
    g = leer()
    hay = 0
    for base in sorted(os.listdir('reels')):
        c = codigo_de(base)
        items = g.get(c)
        if items:
            pal = sum(len(x[1].split()) for x in items if x[0] == 'dice')
            vis = [x[1] for x in items if x[0] == 'visual']
            alum = [v for v in vis if re.search(r'alumno|dashboard|caso|\$\d', v, re.I)]
            print(f"  ok {base[:38]:<40} {c:<13} {pal:>4} pal · {len(vis):>2} visuales · {len(alum)} de alumno")
            hay += 1
        else:
            print(f"  -- {base[:38]:<40} {str(c):<13} SIN GUION")
    print(f"\n{hay}/31 con guion")
