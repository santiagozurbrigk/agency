# -*- coding: utf-8 -*-
"""Pone el cartel del hook en los 22 anuncios de adquisicion.

El criterio pide algo visual en el primer segundo (texto, captura o numero) y
ninguno lo tenia: hook venia en null en los 22 edicion.json, aunque el motor ya
lo soportaba. El motor mismo lo avisa al rendear: «el arranque es solo tu cara».

El texto no es la frase hablada entera, que no entra en el cartel: es la idea
condensada de la frase de hook de cada guion, de cuatro a ocho palabras, sin
signos, como pide el estilo de subtitulos.

    python3 -I hooks_adq.py [--aplicar]
"""
import json, math, os, sys

CABEZAS = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/cabezas-adq.json'))

# En los de pizarra la cabeza arranca muy arriba (215 a 380 px) y un cartel de
# dos lineas no entra por encima: el 19, el 20 y el 23 van a una sola linea.
TEXTOS = {
    '10': 'AG1 · GRÜNS · IM8',
    '11': '"En Argentina nadie se suscribe"',
    '12': 'Buen CTR · buen CPC · cero ventas',
    '13': 'No gastes tus ahorros en un winner',
    '14': 'Un winner te deja un buen mes',
    '15': '10% de profit',
    '16': '50 palos por mes y sin sueldo',
    '17': 'Los que muestran autos',
    '18': '20 testeos apagados',
    '19': 'Sumá lo que gastaste',
    '20': 'Pagaste una mentoría',
    '21': 'Y el mes siguiente qué',
    '22': 'Los que muestran autos',
    '23': 'Pegaste un winner',
    '24': 'Tu sueldo tiene algo que tu ecom no',
    '25': 'Dos días sin creativos y se te cae',
    '26': '10% de profit',
    '27': 'CPA $50.000 · margen 40%',
    '28': 'Cada winner se cae al segundo mes',
    '29': 'El triple de CPA y rentables',
    '30': 'El último pierde',
    '31': '"Testeá químicos, es el mejor nicho"',
}

D = os.path.dirname(os.path.abspath(__file__)) + '/'
REELS = os.environ.get('CRUDOS', D) + 'reels/'

# Donde va el cartel. estilo.md: «el cartel del hook no va si le tapa la cara;
# cuando esta parado y lejos de camara, la caja le cae justo encima». Con la
# altura del estilo (14% de 1920 = 269 px) en los de pizarra caia exactamente
# sobre la cara: ahi la cabeza arranca entre 215 y 380 px.
#
# Asi que la altura sale de la cabeza medida a mano de cada anuncio, la misma
# tabla que usa armar_adq.py para las capturas: el cartel se apoya JUSTO ARRIBA
# de la cabeza, nunca encima.
ALTO, ANCHO_LINEA = 1920, 30     # medido sobre el render: ~30 caracteres por linea
LINEA, AIRE, TECHO = 92, 24, 18  # alto de linea, aire contra la cabeza, margen de arriba


def altura(texto, cabeza):
    lineas = max(1, math.ceil(len(texto) / ANCHO_LINEA))
    caja = lineas * LINEA + 30
    return round(max(TECHO, cabeza - caja - AIRE) / ALTO, 4)

if __name__ == '__main__':
    aplicar = '--aplicar' in sys.argv
    for base in sorted(os.listdir(REELS)):
        pref = base[:2]
        if pref not in TEXTOS:
            continue
        ruta = REELS + base + '/edicion.json'
        if not os.path.exists(ruta):
            continue
        ed = json.load(open(ruta))
        antes = (ed.get('hook') or {}).get('texto')
        # el motor resuelve solo desde y hasta (hasta el primer cambio de plano,
        # o lo que diga estilo.hook.duracion)
        y = altura(TEXTOS[pref], CABEZAS[pref])
        ed['hook'] = {'texto': TEXTOS[pref], 'posicionY': y}
        if aplicar:
            json.dump(ed, open(ruta, 'w'), ensure_ascii=False, indent=1)
        print(f"{pref}  y={y:.3f} (cabeza en {CABEZAS[pref]})  «{TEXTOS[pref]}»")
    print(f"\n{len(TEXTOS)} hooks" + (' · APLICADOS' if aplicar else ' · propuesta'))
