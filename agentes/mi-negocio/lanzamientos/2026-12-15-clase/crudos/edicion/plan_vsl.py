# -*- coding: utf-8 -*-
"""Arma el plan de escenas de la VSL y lo deja listo para el motor.

El texto de cada escena se escribe acá a mano, pero los tiempos NO: cada palabra
se engancha con el momento en que Manu la dice, sacado de palabras.json pasado a
la linea de tiempo del cortado. Asi el texto se enciende en sincronia con la voz,
que es lo que hace la referencia.

    python3 -I plan_vsl.py 01_VSL-REGISTRO_VSL-de-registro-corte-apertura1.mp4
"""
import json, os, re, sys, unicodedata

D = os.path.dirname(os.path.abspath(__file__)) + '/'
CRUDOS = os.environ.get('CRUDOS', D)

# Recortes sobre la toma de 1920x1080. Medido sobre la toma, no a ojo: la remera
# va de x=502 a x=1235 (centro en 868) y la cabeza arranca en y=164. Los recortes
# van centrados en 868, con aire arriba de la cabeza.
PLANOS = {
    'abierto': None,
    'medio':   {'x': 218, 'y': 45,  'ancho': 1300},
    'cerrado': {'x': 398, 'y': 95,  'ancho': 940},
}


def normal(p):
    p = unicodedata.normalize('NFD', p.lower())
    return re.sub(r'[^a-z0-9%]', '', ''.join(c for c in p if unicodedata.category(c) != 'Mn'))


def palabras_del_corte(carpeta, video):
    """Las palabras con los tiempos del video cortado que vamos a usar.

    NO se reconstruyen desde edicion.json. Ese archivo tiene las dos aperturas de
    la VSL (los tramos 1 y 2 son la misma frase dicha dos veces) y cada corte usa
    una sola: edicion.json suma 259,0 s y el corte de la apertura 1 dura 253,6 s.
    Reconstruir desde ahi corre todo 5,4 s desde el segundo 5 en adelante, y las
    animaciones quedan desfasadas un mundo.

    Asi que se lee la transcripcion del corte real, hecha sobre ese mismo archivo.
    """
    base = os.path.splitext(os.path.basename(video))[0]
    for cand in (carpeta + base + '-palabras.json', os.path.dirname(carpeta.rstrip('/')) + '/' + base + '-palabras.json'):
        if os.path.exists(cand):
            pal = json.load(open(cand))['palabras']
            return [{'w': w['w'], 's': w['s']} for w in pal], pal[-1]['s'] if pal else 0.0
    raise SystemExit(
        f'Falta la transcripcion del corte: {base}-palabras.json\n'
        f'Sacala del video cortado, no de edicion.json.')


class Lector:
    """Va entregando las palabras en orden y avisa si el texto escrito a mano se
    despega de lo que realmente dice."""

    def __init__(self, palabras):
        self.p = palabras
        self.i = 0
        self.avisos = []

    def linea(self, tam, texto):
        piezas = texto.split()
        tomadas = self.p[self.i:self.i + len(piezas)]
        if len(tomadas) < len(piezas):
            self.avisos.append(f'se acabaron las palabras en «{texto}»')
            return None
        for esc, dicha in zip(piezas, tomadas):
            if normal(esc) and normal(esc) != normal(dicha['w']):
                self.avisos.append(f'escrito «{esc}» · dice «{dicha["w"]}» ({dicha["s"]:.2f}s)')
        self.i += len(piezas)
        return {'tam': tam, 'palabras': [{'w': e, 's': d['s']} for e, d in zip(piezas, tomadas)]}

    def saltar(self, n):
        self.i += n

    def ahora(self):
        return self.p[self.i]['s'] if self.i < len(self.p) else None


def construir(carpeta, video):
    pal, dur_total = palabras_del_corte(carpeta, video)
    L = Lector(pal)
    esc = []

    def texto(desde, hasta, fondo, lineas, icono=None):
        ls = [L.linea(t, x) for t, x in lineas]
        e = {'tipo': 'texto', 'desde': desde, 'hasta': hasta, 'fondo': fondo,
             'lineas': [l for l in ls if l]}
        if icono:
            e['icono'] = icono
        esc.append(e)

    def cifra(desde, hasta, fondo, antes, simbolo, numero, salta, despues):
        a = L.linea('chico', antes) if antes else None
        L.saltar(salta)
        d = L.linea('chico', despues) if despues else None
        e = {'tipo': 'cifra', 'desde': desde, 'hasta': hasta, 'fondo': fondo, 'cifra': numero}
        if simbolo:
            e['simbolo'] = simbolo
        if a:
            e['antes'] = a
        if d:
            e['despues'] = d
        esc.append(e)

    def tarjetas(desde, hasta, fondo, titulo, items, saltar):
        t = L.linea('chico', titulo) if titulo else None
        L.saltar(saltar)
        e = {'tipo': 'tarjetas', 'desde': desde, 'hasta': hasta, 'fondo': fondo, 'items': items}
        if t:
            e['titulo'] = t
        esc.append(e)

    def camara(desde, hasta, plano, saltar):
        L.saltar(saltar)
        e = {'tipo': 'camara', 'desde': desde, 'hasta': hasta}
        if PLANOS[plano]:
            e['recorte'] = PLANOS[plano]
        esc.append(e)

    # Reparto medido sobre la referencia (hook4, 312 s): 53% gráfico y 47% cámara,
    # alternando cada 7,6 s. En su primer tramo va 64/36. Acá queda 63/37 en ocho
    # bloques, alternando cada 5,5 s.
    #
    # El hook va a cámara: la promesa de apertura la dice Manu en pantalla, y los
    # gráficos arrancan recién en los tres «sin».
    #
    # Cada escena empieza ~0,3 s antes de su primera palabra, así termina de entrar
    # justo cuando la dice.

    # --- cámara 0,00-5,24 · EL HOOK ----------------------------------------
    camara(0.00, 5.24, 'medio', saltar=20)

    # --- gráfico 5,24-13,30 -------------------------------------------------
    tarjetas(5.24, 9.94, 'oscuro', titulo=None, saltar=19, items=[
        {'icono': 'producto',  'titulo': 'Sin depender', 'bajada': 'de un winner',             'desde': 5.54},
        {'icono': 'creativos', 'titulo': 'Sin renovar',  'bajada': 'creativos todos los días', 'desde': 6.76},
        {'icono': 'testeo',    'titulo': 'Sin testear',  'bajada': 'a ciegas',                 'desde': 8.50},
    ])
    texto(9.94, 13.30, 'oscuro', [
        ('chico',   'Y lo más importante,'),
        ('gigante', 'sin romper nada'),
        ('chico',   'de lo que hoy en día ya tenés corriendo.'),
    ])

    # --- cámara 13,30-17,16 · se presenta y dice los 275 millones -----------
    camara(13.30, 17.16, 'cerrado', saltar=15)

    # --- gráfico 17,16-23,88 · las dos cifras que quedan --------------------
    cifra(17.16, 19.24, 'oscuro', antes='con un', simbolo=None, numero='40%',
          salta=2, despues='de margen,')
    cifra(19.24, 23.88, 'oscuro', antes='con', simbolo=None, numero='3.943',
          salta=1, despues='clientes que me compran todos los meses de manera automática en Argentina.')

    # --- cámara 23,88-27,12 · las marcas de Estados Unidos ------------------
    camara(23.88, 27.12, 'medio', saltar=16)

    # --- gráfico 27,12-34,24 ------------------------------------------------
    texto(27.12, 30.74, 'claro', [
        ('chico',   'En los siguientes'),
        ('gigante', '60 segundos'),
        ('chico',   'te voy a mostrar como puedes replicarlo para vos en tu marca'),
    ], icono='reloj')
    tarjetas(30.74, 34.24, 'claro', titulo='sin importar', saltar=13, items=[
        {'icono': 'suscripcion', 'titulo': 'Arrancás', 'bajada': 'de cero',            'desde': 32.00},
        {'icono': 'dinero',      'titulo': 'Facturás', 'bajada': '50 millones al mes', 'desde': 32.62},
    ])

    # --- cámara 34,24-38,10 -------------------------------------------------
    camara(34.24, 38.10, 'cerrado', saltar=22)

    # --- gráfico 38,10-44,40 ------------------------------------------------
    texto(38.10, 44.40, 'oscuro', [
        ('chico',   'La mayoría piensa que para escalar'),
        ('gigante', 'necesitas encontrar un winner nuevo'),
        ('chico',   'todo el tiempo o mismo sacar creativos nuevos todas las semanas.'),
    ])

    plan = {'video': video, 'duracion': 44.40, 'desde': 0, 'anchoToma': 1920, 'escenas': esc}
    return plan, L.avisos


if __name__ == '__main__':
    base = '01_VSL-REGISTRO_VSL-de-registro'
    carpeta = CRUDOS + 'reels/' + base + '/'
    video = sys.argv[1] if len(sys.argv) > 1 else base + '-corte-apertura1.mp4'
    plan, avisos = construir(carpeta, video)
    destino = carpeta + 'vsl-props.json'
    json.dump(plan, open(destino, 'w'), ensure_ascii=False, indent=1)
    print(f'{len(plan["escenas"])} escenas · {plan["duracion"]}s  ->  {destino}')
    for e in plan['escenas']:
        print(f'  {e["desde"]:>6.2f}-{e["hasta"]:>6.2f}  {e["tipo"]}'
              + (f'  «{e.get("cifra")}»' if e['tipo'] == 'cifra' else ''))
    if avisos:
        print('\nAvisos (el texto escrito no coincide con lo que dice):')
        for a in avisos:
            print('  ·', a)
