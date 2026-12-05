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


def palabras_del_corte(carpeta):
    """Las palabras de la toma, pasadas a la linea de tiempo del video cortado."""
    ed = json.load(open(carpeta + 'edicion.json'))
    pal = json.load(open(carpeta + 'palabras.json'))['palabras']
    segs, t = [], 0.0
    for s in ed['segmentos']:
        segs.append((s['in'], s['out'], t))
        t += s['out'] - s['in']
    salida = []
    for w in pal:
        for i, o, base in segs:
            if i - 0.02 <= w['s'] <= o + 0.05:
                salida.append({'w': w['w'], 's': round(base + (w['s'] - i), 3)})
                break
    salida.sort(key=lambda x: x['s'])
    return salida, t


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
    pal, dur_total = palabras_del_corte(carpeta)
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

    # ------------------------------------------------------------------ 0:00
    # La promesa. Arranca en claro, como la referencia, y el numero grande es lo
    # unico que no se revela palabra por palabra: entra de golpe, con rebote.
    texto(0.00, 5.28, 'claro', [
        ('chico',   'Llega a tu'),
        ('gigante', 'primer millón por día'),
        ('chico',   'estable con eCommerce de Químicos,'),
        ('grande',  'solamente aplicando el modelo de suscripción.'),
    ])
    cifra(5.28, 10.60, 'claro',
          antes='Escalar Tu ecommerce de Químicos a', simbolo='$', numero='100.000.000',
          salta=4, despues='por mes, solamente aplicando el modelo de suscripción.')

    # ------------------------------------------------------------------ 0:10
    # Los tres «sin». Cada tarjeta aparece cuando la nombra, no todas juntas.
    tarjetas(10.60, 15.40, 'oscuro', titulo=None, saltar=19, items=[
        {'icono': 'producto',  'titulo': 'Sin depender',  'bajada': 'de un winner',             'desde': 10.66},
        {'icono': 'creativos', 'titulo': 'Sin renovar',   'bajada': 'creativos todos los días', 'desde': 12.21},
        {'icono': 'testeo',    'titulo': 'Sin testear',   'bajada': 'a ciegas',                 'desde': 13.91},
    ])
    texto(15.40, 18.70, 'oscuro', [
        ('chico',   'Y lo más importante,'),
        ('gigante', 'sin romper nada'),
        ('chico',   'de lo que hoy en día ya tenés corriendo.'),
    ])

    # ------------------------------------------------------------------ 0:18
    # Se presenta a cámara y las cifras salen como gráfico.
    camara(18.70, 20.20, 'medio', saltar=4)
    cifra(20.20, 23.10, 'oscuro', antes='hoy facturo', simbolo='$', numero='275.000.000',
          salta=4, despues='por mes con mis marcas')
    cifra(23.10, 24.80, 'oscuro', antes='con un', simbolo=None, numero='40%',
          salta=1, despues='de margen.')
    cifra(24.80, 29.60, 'oscuro', antes='con', simbolo=None, numero='3.943',
          salta=1, despues='clientes que me compran todos los meses de manera automática en Argentina.')

    # ------------------------------------------------------------------ 0:29
    camara(29.60, 32.90, 'medio', saltar=16)
    texto(32.90, 36.40, 'claro', [
        ('chico',   'En los siguientes'),
        ('gigante', '60 segundos'),
        ('chico',   'te voy a mostrar cómo puedes replicarlo para vos en tu marca.'),
    ], icono='reloj')

    # ------------------------------------------------------------------ 0:36
    tarjetas(36.40, 39.60, 'claro', titulo='sin importar,', saltar=12, items=[
        {'icono': 'suscripcion', 'titulo': 'Arrancás',  'bajada': 'de cero',             'desde': 37.17},
        {'icono': 'dinero',      'titulo': 'Facturás',  'bajada': '50 millones al mes', 'desde': 38.01},
    ])
    camara(39.60, 41.40, 'cerrado', saltar=10)
    texto(41.40, 43.40, 'oscuro', [
        ('gigante', 'la diferencia'),
        ('chico',   'entre un e-commerce que escala y uno que no.'),
    ])

    plan = {'video': video, 'duracion': 43.40, 'desde': 0, 'anchoToma': 1920, 'escenas': esc}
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
