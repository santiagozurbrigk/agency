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
import json, os, sys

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
    '19': 'Sumá lo que gastaste en testeos',
    '20': 'Pagaste una mentoría y seguís sin vender',
    '21': 'Y el mes siguiente qué',
    '22': 'Los que muestran autos',
    '23': 'Pegaste un winner y creés que ya está',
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
        ed['hook'] = {'texto': TEXTOS[pref]}
        if aplicar:
            json.dump(ed, open(ruta, 'w'), ensure_ascii=False, indent=1)
        print(f"{pref}  {'(estaba: ' + antes + ') -> ' if antes else ''}«{TEXTOS[pref]}»")
    print(f"\n{len(TEXTOS)} hooks" + (' · APLICADOS' if aplicar else ' · propuesta'))
