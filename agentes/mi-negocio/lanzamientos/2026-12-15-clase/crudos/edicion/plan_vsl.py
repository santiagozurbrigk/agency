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

    # El reparto entre gráfico y cámara sale de medir la referencia (hook4, 312 s):
    # 53% gráfico y 47% cámara en total, alternando cada 7,6 s, con bloques de
    # mediana 6,8 s el gráfico y 8,0 s la cámara. En su primer tramo, que es el que
    # corresponde comparar con esta apertura, va 64/36. Acá queda 69/31.
    #
    # Y cada escena arranca ~0,3 s ANTES de su primera palabra: así termina de
    # entrar justo cuando Manu empieza a decirla, en vez de llegar tarde.

    # --- gráfico 0,00-10,56 · la promesa ------------------------------------
    texto(0.00, 4.98, 'claro', [
        ('chico',   'Llega a tu'),
        ('gigante', 'primer millón por día'),
        ('chico',   'estable con eCommerce de Químicos,'),
        ('grande',  'solamente aplicando el modelo de suscripción.'),
    ])
    cifra(4.98, 10.56, 'claro',
          antes='Escalar Tu ecommerce de Químicos a', simbolo='$', numero='100.000.000',
          salta=4, despues='por mes, solamente aplicando el modelo de suscripción.')

    # --- cámara 10,56-15,26 · los tres «sin» --------------------------------
    camara(10.56, 15.26, 'medio', saltar=19)

    # --- gráfico 15,26-18,75 ------------------------------------------------
    texto(15.26, 18.75, 'oscuro', [
        ('chico',   'Y lo más importante,'),
        ('gigante', 'sin romper nada'),
        ('chico',   'de lo que hoy en día ya tenés corriendo.'),
    ])

    # --- cámara 18,75-22,94 · se presenta y dice los 275 millones -----------
    camara(18.75, 22.94, 'cerrado', saltar=17)

    # --- gráfico 22,94-29,60 · las dos cifras que quedan --------------------
    cifra(22.94, 24.57, 'oscuro', antes=None, simbolo=None, numero='40%',
          salta=1, despues='de margen.')
    cifra(24.57, 29.60, 'oscuro', antes='con', simbolo=None, numero='3.943',
          salta=1, despues='clientes que me compran todos los meses de manera automática en Argentina.')

    # --- cámara 29,60-32,65 · las marcas de Estados Unidos ------------------
    camara(29.60, 32.65, 'medio', saltar=16)

    # --- gráfico 32,65-39,46 ------------------------------------------------
    texto(32.65, 36.18, 'claro', [
        ('chico',   'En los siguientes'),
        ('gigante', '60 segundos'),
        ('chico',   'te voy a mostrar cómo puedes replicarlo para vos en tu marca.'),
    ], icono='reloj')
    tarjetas(36.18, 39.46, 'claro', titulo='sin importar,', saltar=12, items=[
        {'icono': 'suscripcion', 'titulo': 'Arrancás',  'bajada': 'de cero',             'desde': 37.17},
        {'icono': 'dinero',      'titulo': 'Facturás',  'bajada': '50 millones al mes', 'desde': 38.01},
    ])

    # --- cámara 39,46-41,04 -------------------------------------------------
    camara(39.46, 41.04, 'cerrado', saltar=10)

    # --- gráfico 41,04-43,40 ------------------------------------------------
    texto(41.04, 43.40, 'oscuro', [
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
