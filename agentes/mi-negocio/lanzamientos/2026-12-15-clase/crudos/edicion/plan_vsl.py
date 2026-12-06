# -*- coding: utf-8 -*-
"""Arma el plan de escenas de la VSL de registro y lo deja listo para el motor.

Hay DOS VSL de registro, una por landing y por avatar, y se diferencian solo en
el hook:

    apertura1 = «Llegar a tu primer millón por día…»            -> Genesis Lite
    apertura2 = «Escalar tu ecommerce a 100 millones por mes…»  -> Genesis OS

El cuerpo es el mismo material, así que el guión de escenas de acá abajo sirve
para las dos: el hook se consume «hasta la palabra suscripción» en vez de por
cantidad fija, y los tiempos de cada escena NO se escriben a mano, salen de
cuándo Manu dice su primera palabra.

Los tiempos se leen de la transcripción del corte que se va a renderizar. No se
reconstruyen desde edicion.json: ese archivo tiene las dos aperturas y cada
corte usa una sola, así que reconstruir desde ahí desfasa todo.

    python3 -I plan_vsl.py apertura1
    python3 -I plan_vsl.py apertura2
"""
import json, os, re, sys, unicodedata

D = os.path.dirname(os.path.abspath(__file__)) + '/'
CRUDOS = os.environ.get('CRUDOS', D)
BASE = '01_VSL-REGISTRO_VSL-de-registro'

# El hook es distinto en cada apertura, y va resuelto con motion graphics porque
# en esa parte Manu mira para otro lado. Lleva los dos tiempos: hasta qué palabra
# se extiende y a cuántas palabras entra cada parte.
HOOK = {
    'apertura1': {'hasta': 'químicos', 'antes': 'llegá a tu', 'simbolo': '$',
                  'cifra': '1.000.000', 'despues': 'por día, estable', 'en': [0, 3, 5],
                  'en2': [0, 2]},
    'apertura2': {'hasta': 'mes', 'antes': 'escalá tu ecommerce a', 'simbolo': '$',
                  'cifra': '100.000.000', 'despues': 'por mes', 'en': [0, 7, 11],
                  'en2': [0, 2]},
}

# Cuánto antes de su primera palabra entra cada escena. Con 0,3 s termina de
# entrar justo cuando Manu la dice.
ANTICIPO = 0.30
COLA = 0.55          # lo que sigue la última escena después de la última palabra

# Recortes sobre la toma de 1920x1080. Medido sobre la toma, no a ojo: la remera
# va de x=502 a x=1235 (centro en 868) y la cabeza arranca en y=164.
PLANOS = {
    'abierto': None,
    'medio':   {'x': 218, 'y': 45,  'ancho': 1300},
    'cerrado': {'x': 398, 'y': 95,  'ancho': 940},
}


def normal(p):
    p = unicodedata.normalize('NFD', p.lower())
    return re.sub(r'[^a-z0-9%]', '', ''.join(c for c in p if unicodedata.category(c) != 'Mn'))


def palabras_del_corte(carpeta, video):
    """Las palabras con los tiempos del video cortado que se va a renderizar."""
    base = os.path.splitext(os.path.basename(video))[0]
    ruta = carpeta + base + '-palabras.json'
    if not os.path.exists(ruta):
        raise SystemExit(f'Falta la transcripción del corte: {ruta}\n'
                         f'Sacala del video cortado, no de edicion.json.')
    return json.load(open(ruta))['palabras']


class Lector:
    """Entrega las palabras en orden y avisa si el texto escrito a mano se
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
        return {'tam': tam,
                'palabras': [{'w': mostrar(d['w'], e), 's': d['s']} for e, d in zip(piezas, tomadas)]}

    def saltar(self, n):
        self.i += n

    def saltar_hasta(self, marca):
        """Consume hasta pasar la primera palabra que coincida. Sirve para el hook,
        que es distinto en cada apertura."""
        objetivo = normal(marca)
        inicio = self.i
        while self.i < len(self.p):
            w = self.p[self.i]
            self.i += 1
            if normal(w['w']) == objetivo:
                return
        self.i = inicio
        self.avisos.append(f'no encontré la palabra «{marca}» para cerrar el hook')


# Dónde arranca el cuerpo en apertura1: «Sin depender de un winner…». Antes de
# eso va el hook, que es distinto en cada apertura.
CUERPO = 20


def construir(carpeta, video, variante='apertura1'):
    propias = palabras_del_corte(carpeta, video)
    # El cuerpo es EL MISMO audio en las dos aperturas, corrido un tiempo fijo
    # (0,15 s, medido). Whisper, en cambio, transcribe cada corte por separado y
    # se le mueve alguna palabra: entre las dos transcripciones hay dieciséis
    # diferencias y la cuenta de palabras llega a desfasarse en tres para el
    # final. Contando palabras sobre cada corte, media VSL quedaba corrida casi
    # un segundo. Así que el cuerpo se escribe UNA sola vez, con el reloj de
    # apertura1, y para la otra apertura se le suma el desfase medido.
    cuerpo = (propias if variante == 'apertura1'
              else palabras_del_corte(carpeta, f'{BASE}-corte-apertura1.mp4'))

    pal, desfase = propias, 0.0
    L = Lector(propias)
    crudas = []     # (escena, segundo de su primera palabra)

    def cuando(ini, en):
        """El segundo en que Manu dice la palabra número `en` de esta escena."""
        return round(pal[min(ini + en, len(pal) - 1)]['s'] + desfase, 3)

    def camara(saltar=None, hasta=None):
        ini = L.i
        L.saltar_hasta(hasta) if hasta else L.saltar(saltar)
        crudas.append(({'tipo': 'camara'}, cuando(ini, 0)))

    def sobre(zona, elementos, saltar=None, hasta=None, retrasos_items=False):
        """Gráficos ENCIMA de Manu. Cada elemento lleva `en`: a cuántas palabras
        del arranque de la escena se lo nombra."""
        ini = L.i
        for el in elementos:
            el['desde'] = cuando(ini, el.pop('en'))
            if el['clase'] == 'check':
                for it in el['items']:
                    it['desde'] = cuando(ini, it.pop('en'))
        L.saltar_hasta(hasta) if hasta else L.saltar(saltar)
        crudas.append(({'tipo': 'sobre', 'zona': zona, 'elementos': elementos}, cuando(ini, 0)))

    def pleno(fondo, saltar=None, hasta=None, titular=None, en_titular=None, dibujo=None, elementos=None, tam=None):
        """en_titular: a cuántas palabras del arranque entra cada parte del titular,
        en el orden antes / clave / despues / bajada. Un None saltea esa parte.
        Sin esto el titular entraba entero en el primer cuarto de segundo y la
        escena quedaba quieta el resto."""
        ini = L.i
        for el in (elementos or []):
            el['desde'] = cuando(ini, el.pop('en'))
        e = {'tipo': 'pleno', 'fondo': fondo}
        if titular:
            if en_titular:
                for clave, en in zip(('tAntes', 'tClave', 'tDespues', 'tBajada'), en_titular):
                    if en is not None:
                        titular[clave] = cuando(ini, en)
            e['titular'] = titular
        if dibujo and 'en' in dibujo:
            dibujo['desde'] = cuando(ini, dibujo.pop('en'))
        if tam:
            e['tam'] = tam
        if dibujo:
            e['dibujo'] = dibujo
        if elementos:
            e['elementos'] = elementos
        L.saltar_hasta(hasta) if hasta else L.saltar(saltar)
        crudas.append((e, cuando(ini, 0)))

    # ------------------------------------------------------------------------
    # El guión. Todo medido sobre la referencia:
    #
    #   · corta cada 4,73 s (59 planos en 279 s), con mediana de 4,33 y el 39%
    #     de más de 5 s. Lo había medido en 4,2 sobre la copia comprimida de
    #     720p, donde la compresión inflaba la detección, y sobrecorregí a 3,8.
    #     Acá van 9 escenas en 45 s, una cada 5,0.
    #   · entra algo cada medio segundo en los tramos cargados.
    #   · el texto es un titular de tres a seis palabras con la clave en
    #     mayúsculas y en el naranja de marca, no la oración de Manu.
    #   · la mayor parte del tiempo los gráficos van ENCIMA de él, no cortando.
    # ------------------------------------------------------------------------
    # EL HOOK va con motion graphics sobre blanco, no a cámara, porque ahí Manu
    # mira para otro lado. Dos tiempos: la cifra y después la promesa.
    h = HOOK[variante]
    pleno('claro', hasta=h['hasta'], tam=44,
          titular={'antes': h['antes'], 'clave': ''}, en_titular=[h['en'][0]],
          dibujo={'clase': 'cifraGrande', 'simbolo': h['simbolo'], 'cifra': h['cifra'],
                  'en': h['en'][1], 'dur': 0.9},
          # la línea de abajo va en oscuro y en caja baja, como el «dólares extras
          # al mes» de la referencia, no en naranja mayúscula
          elementos=[{'clase': 'titular', 'en': h['en'][2],
                      't': {'clave': '', 'despues': h['despues']}, 'tam': 62}])
    pleno('claro', hasta='suscripción', tam=50, en_titular=h['en2'],
          titular={'antes': 'solamente aplicando', 'clave': 'el modelo de suscripción'},
          dibujo={'clase': 'red', 'en': h['en2'][1], 'dur': 1.6,
                  'nodos': ['Producto', 'Suscripción', 'Recompra',
                            'Cliente fijo', 'Ingreso estable', 'Sin testear']})

    # De acá en adelante es cuerpo: mismas palabras y mismo audio en las dos
    # aperturas. Se pasa al reloj de apertura1 más el desfase, así los saltos de
    # palabra de abajo valen igual para las dos.
    desfase = round(propias[L.i]['s'] - cuerpo[CUERPO]['s'], 3)
    pal = cuerpo
    L = Lector(cuerpo)
    L.i = CUERPO

    sobre('abajo', saltar=19, retrasos_items=True, elementos=[
        {'clase': 'tarjeta', 'en': 0,  'n': 1, 'icono': 'producto',
         'titulo': 'Sin winner', 'tachado': True, 'bajada': 'ni uno nuevo'},
        {'clase': 'tarjeta', 'en': 5,  'n': 2, 'icono': 'creativos',
         'titulo': 'Sin creativos', 'tachado': True, 'bajada': 'todos los días'},
        {'clase': 'tarjeta', 'en': 12, 'n': 3, 'icono': 'testeo',
         'titulo': 'Sin testear', 'tachado': True, 'bajada': 'a ciegas'},
    ])

    pleno('claro', saltar=16, en_titular=[0, 4, None, 7], titular={
        'antes': 'y lo más importante', 'clave': 'sin romper nada',
        'bajada': 'de lo que ya tenés corriendo'},
        dibujo={'clase': 'flujo', 'en': 7, 'dur': 1.8})

    # Acá va la captura real del dashboard de sus marcas, que está en el repo,
    # en vez de solo tipografía: es la prueba de lo que está diciendo.
    sobre('derecha', saltar=35, elementos=[
        {'clase': 'captura', 'en': 6, 'src': 'capturas/panel-flotante.png', 'ancho': 430},
        {'clase': 'cifra', 'en': 17, 'cifra': '40%',   'bajada': 'de margen'},
        {'clase': 'cifra', 'en': 22, 'cifra': '3.943', 'bajada': 'clientes'},
    ])

    # Las marcas que Manu nombra en el guion. Van como tarjetas tipográficas, no
    # con los logos reales: usar marcas de terceros en un anuncio es decisión del
    # usuario. Si deja los archivos, se cambian por los logos.
    pleno('claro', saltar=16, tam=46, en_titular=[0, 9, 13],
          titular={'antes': 'lo mismo que hacen', 'clave': 'las marcas más grandes',
                   'despues': 'de Estados Unidos'},
          dibujo={'clase': 'marcas', 'en': 10, 'dur': 1.5, 'marcas': [
              {'nombre': 'Grüns', 'dato': 'gomitas diarias',   'logo': 'logos/gruns.svg'},
              {'nombre': 'IM8',   'dato': 'suplemento diario', 'logo': 'logos/im8.png'},
              # AG1 bloquea todo pedido con 429 y el host del servicio de logos
              # está vetado por la red de la sesión: va como tipografía hasta que
              # aparezca el archivo
              {'nombre': 'AG1',   'dato': 'greens en polvo'},
          ]})

    pleno('claro', saltar=17, en_titular=[0, 3, None, 5],
          titular={'antes': 'en los siguientes', 'clave': '60 segundos',
                   'bajada': 'te muestro cómo replicarlo'},
          dibujo={'clase': 'anillo', 'valor': '60', 'en': 3, 'dur': 2.0})

    pleno('claro', saltar=15, en_titular=[0, 1],
          titular={'antes': 'sin importar', 'clave': 'dónde estés hoy'},
          tam=46,
          dibujo={'clase': 'barras', 'en': 4, 'dur': 1.6, 'datos': [
              {'rot': 'hoy',     'valor': 1,  'txt': '$0'},
              {'rot': 'mes 3',   'valor': 4,  'txt': '$12M'},
              {'rot': 'mes 6',   'valor': 9,  'txt': '$50M'},
          ]})

    sobre('derecha', saltar=22, elementos=[
        {'clase': 'titular', 'en': 10,
         't': {'clave': 'la diferencia', 'bajada': 'entre uno que escala y uno que no'}},
    ])

    pleno('claro', saltar=22, en_titular=[0, 8, 17, 19],
          titular={'antes': 'la mayoría cree que para escalar', 'clave': 'un winner nuevo',
                   'despues': 'y creativos nuevos', 'bajada': 'todas las semanas'},
          dibujo={'clase': 'semana', 'en': 19, 'dur': 1.4})

    # ====================== LA TRAMPA ======================
    # Los saltos de abajo son índices del cuerpo de apertura1, que es el reloj
    # compartido. Los cortes están medidos contra la referencia: 47 escenas en
    # 209 s, una cada 4,4 s, con la mediana en 4,1.
    pleno('claro', saltar=23, tam=44, en_titular=[0, 11, None, 14],
          titular={'antes': 'producto nuevo, creativos nuevos', 'clave': 'la trampa',
                   'bajada': 'en la que cae todo el mercado'},
          dibujo={'clase': 'abanico', 'n': 6, 'en': 1, 'dur': 1.5})

    pleno('claro', saltar=12, en_titular=[0, 4],
          titular={'antes': 'cada winner', 'clave': 'muere más rápido'},
          dibujo={'clase': 'caida', 'en': 1, 'dur': 1.5})

    sobre('derecha', saltar=15, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'nunca fue el producto', 'bajada': 'ni el creativo'}},
    ])

    pleno('claro', saltar=13, tam=46, en_titular=[0, 5],
          titular={'antes': 'tus creativos y tu CPA son', 'clave': 'un espejo de tu modelo'},
          dibujo={'clase': 'flujo', 'en': 6, 'dur': 1.6})

    sobre('abajo', saltar=20, elementos=[
        {'clase': 'tarjeta', 'en': 1,  'n': 1, 'icono': 'dinero',
         'titulo': 'Pagás más', 'bajada': 'por cada cliente'},
        {'clase': 'tarjeta', 'en': 14, 'n': 2, 'icono': 'creativos',
         'titulo': 'Rinden más', 'bajada': 'tus creativos'},
    ])

    pleno('claro', saltar=18, tam=44, en_titular=[0, 6, None, 13],
          titular={'antes': 'si tus creativos no venden', 'clave': 'no es problema de ellos',
                   'bajada': 'es el modelo'},
          dibujo={'clase': 'barras', 'en': 7, 'dur': 1.6, 'datos': [
              {'rot': 'mes 1', 'valor': 3, 'txt': 'CPA'},
              {'rot': 'mes 2', 'valor': 6, 'txt': '+'},
              {'rot': 'mes 3', 'valor': 10, 'txt': '++'},
          ]})

    # El contraste de los dos modelos: es la idea central de toda la VSL.
    pleno('claro', saltar=19, tam=44, en_titular=[0, 3],
          titular={'antes': 'estás usando', 'clave': 'el modelo equivocado'},
          dibujo={'clase': 'contraste', 'en': 8, 'dur': 2.0,
                  'izq': {'titulo': 'Una sola vez', 'icono': 'producto', 'puntos': [
                      'Le vendés una vez y se termina',
                      'Todos los meses salís de cero',
                      'El CPA te sube siempre']},
                  'der': {'titulo': 'Suscripción', 'icono': 'suscripcion', 'puntos': [
                      'Te paga todos los meses',
                      'Cada cliente se suma al anterior',
                      'Podés pagar más por cada uno']}})

    sobre('derecha', saltar=19, elementos=[
        {'clase': 'titular', 'en': 2,
         't': {'clave': 'el modelo que eligen', 'bajada': 'esa es la diferencia'}},
    ])

    # Segunda vez que nombra las marcas. Acá sí con los logos reales.
    pleno('claro', saltar=13, tam=46, en_titular=[0, 8],
          titular={'antes': 'las tres', 'clave': 'venden por suscripción'},
          dibujo={'clase': 'marcas', 'en': 0, 'dur': 1.6, 'marcas': [
              {'nombre': 'AG1',   'dato': 'greens en polvo'},
              {'nombre': 'Grüns', 'dato': 'gomitas diarias',   'logo': 'logos/gruns.svg'},
              {'nombre': 'IM8',   'dato': 'suplemento diario', 'logo': 'logos/im8.png'},
          ]})

    pleno('claro', saltar=14, en_titular=[0, 1],
          titular={'antes': 'todas', 'clave': 'sin excepción'},
          dibujo={'clase': 'anillo', 'valor': '100%', 'en': 1, 'dur': 1.8})

    sobre('derecha', saltar=14, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'si vendiera una sola vez', 'bajada': 'el caso de AG1'}},
    ])

    # La rueda de la que no se sale.
    pleno('claro', saltar=13, tam=44, en_titular=[0, 4],
          titular={'antes': 'tendría que salir a', 'clave': 'buscar clientes nuevos'},
          dibujo={'clase': 'rueda', 'en': 1, 'dur': 2.2})

    pleno('claro', saltar=13, tam=44, en_titular=[0, 5, None, 9],
          titular={'antes': 'y encima', 'clave': 'cada vez más CPA',
                   'bajada': 'sacando creativos sin parar'},
          dibujo={'clase': 'barras', 'en': 6, 'dur': 1.7, 'datos': [
              {'rot': 'antes', 'valor': 3,  'txt': '$'},
              {'rot': 'hoy',   'valor': 7,  'txt': '$$'},
              {'rot': 'mañana', 'valor': 11, 'txt': '$$$'},
          ]})

    sobre('derecha', saltar=18, elementos=[
        {'clase': 'titular', 'en': 3,
         't': {'clave': '¿y si se suscribe?', 'bajada': 'te paga todos los meses'}},
    ])

    # ====================== LA BOLA DE NIEVE ======================
    pleno('claro', saltar=31, tam=42, en_titular=[0, 6, None, 14],
          titular={'antes': 'le llega a su casa', 'clave': 'sin volver a comprarlo',
                   'bajada': 'y vos sin poner un peso más en pauta'},
          dibujo={'clase': 'semana', 'en': 7, 'dur': 1.8})

    pleno('claro', saltar=16, tam=46, en_titular=[0, 3],
          titular={'antes': 'cada cliente', 'clave': 'se suma al anterior'},
          dibujo={'clase': 'bola', 'meses': 5, 'en': 4, 'dur': 2.4})

    sobre('derecha', saltar=12, elementos=[
        {'clase': 'cifra', 'en': 1, 'cifra': '+', 'bajada': 'suscriptores cada mes'},
        {'clase': 'titular', 'en': 7,
         't': {'clave': 'ingresos recurrentes', 'bajada': 'que no se reinician'}},
    ])

    sobre('abajo', saltar=15, elementos=[
        {'clase': 'tarjeta', 'en': 4, 'n': 1, 'icono': 'reloj',
         'titulo': 'No empezás', 'tachado': True, 'bajada': 'de cero cada mes'},
        {'clase': 'tarjeta', 'en': 10, 'n': 2, 'icono': 'suscripcion',
         'titulo': 'Arrancás', 'bajada': 'con lo del mes pasado'},
    ])

    sobre('derecha', saltar=22, elementos=[
        {'clase': 'titular', 'en': 2,
         't': {'clave': 'dejás de depender', 'bajada': 'de un producto winner'}},
        {'clase': 'titular', 'en': 13,
         't': {'clave': 'podés pagar más', 'bajada': 'por cada cliente'}},
    ])

    pleno('claro', saltar=13, tam=46, en_titular=[0, 4],
          titular={'antes': 'tu mes arranca con', 'clave': 'un piso de facturación'},
          dibujo={'clase': 'piso', 'en': 5, 'dur': 2.0})

    sobre('derecha', saltar=12, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'no necesitás ser AG1', 'bajada': 'ni Grüns ni IM8'}},
    ])

    pleno('claro', saltar=11, tam=44, en_titular=[0, 4],
          titular={'antes': 'lo mismo', 'clave': 'en Argentina'},
          elementos=[{'clase': 'captura', 'en': 1, 'src': 'capturas/panel-manu.png', 'ancho': 700}])

    # ====================== LOS NÚMEROS ======================
    pleno('claro', saltar=24, tam=42, en_titular=[0, 2],
          titular={'antes': 'el margen', 'clave': 'de la segunda venta'},
          dibujo={'clase': 'salto', 'en': 5, 'dur': 2.0,
                  'de': {'rot': '1ª venta', 'cifra': '5%',  'valor': 5},
                  'a':  {'rot': '2ª venta', 'cifra': '45%', 'valor': 45}})

    sobre('derecha', saltar=14, elementos=[
        {'clase': 'cifra', 'en': 3, 'cifra': '50.000', 'bajada': 'de CPA por cliente'},
    ])

    sobre('derecha', saltar=15, elementos=[
        {'clase': 'cifra', 'en': 0, 'cifra': '50.000', 'bajada': 'de CPA'},
        {'clase': 'cifra', 'en': 9, 'cifra': '40%',    'bajada': 'de margen igual'},
    ])

    sobre('derecha', saltar=23, elementos=[
        {'clase': 'titular', 'en': 10,
         't': {'clave': 'en Argentina sí se suscriben', 'bajada': 'al contrario de lo que se cree'}},
    ])

    pleno('claro', saltar=13, tam=42, en_titular=[0, 1],
          titular={'antes': 'suscriptos hoy', 'clave': 'y se quedan'},
          dibujo={'clase': 'anillo', 'valor': '7,2%', 'en': 7, 'dur': 2.0},
          elementos=[{'clase': 'cifra', 'en': 1, 'cifra': '3.943', 'bajada': 'clientes suscriptos'}])

    pleno('claro', saltar=16, tam=44, en_titular=[0, 5],
          titular={'antes': 'un químico', 'clave': 'se termina y se repone'},
          dibujo={'clase': 'semana', 'en': 6, 'dur': 1.7})

    sobre('abajo', saltar=18, elementos=[
        {'clase': 'tarjeta', 'en': 0, 'n': 1, 'icono': 'cohete',
         'titulo': 'Desde el minuto 1', 'bajada': 'si arrancás de cero'},
        {'clase': 'tarjeta', 'en': 9, 'n': 2, 'icono': 'romper',
         'titulo': 'Sin romper nada', 'bajada': 'si ya estás vendiendo'},
    ])

    pleno('claro', saltar=21, tam=44, en_titular=[0, 11],
          titular={'antes': 'no dejás de vender', 'clave': 'va en paralelo'},
          dibujo={'clase': 'paralelo', 'en': 12, 'dur': 1.9})

    # ====================== LA PRUEBA ======================
    sobre('derecha', saltar=18, elementos=[
        {'clase': 'titular', 'en': 2,
         't': {'clave': 'eso hizo José', 'bajada': 'solo ordenó su marca'}},
    ])

    pleno('claro', saltar=11, tam=42, en_titular=[0, 2],
          titular={'antes': 'un domingo', 'clave': 'en un solo día'},
          elementos=[
              {'clase': 'cifra', 'en': 0, 'cifra': '810',  'bajada': 'pedidos'},
              {'clase': 'cifra', 'en': 3, 'cifra': '45',   'bajada': 'millones de pesos'},
          ])

    sobre('derecha', saltar=14, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'un alumno de cero', 'bajada': 'sin pegar un winner'}},
    ])

    pleno('claro', saltar=18, tam=42, en_titular=[0, 5],
          titular={'antes': 'sin winner', 'clave': 'en un solo día'},
          dibujo={'clase': 'captura', 'en': 1, 'dur': 1.4,
                  'src': 'capturas/10.4M-32.5.png', 'ancho': 760})

    # ====================== LA CLASE ======================
    pleno('claro', saltar=11, tam=44, en_titular=[0, 3],
          titular={'antes': 'el martes 15', 'clave': 'te revelo todo'},
          dibujo={'clase': 'fecha', 'dia': '15', 'mes': 'martes', 'hora': '18 h',
                  'en': 2, 'dur': 1.6})

    pleno('claro', saltar=14, tam=42, en_titular=[0, 1],
          titular={'antes': 'primero', 'clave': 'el método base'},
          dibujo={'clase': 'trio', 'en': 2, 'dur': 2.0, 'items': [
              {'icono': 'producto', 'titulo': 'Qué producto elegir',
               'bajada': 'el que se termina y se repone'},
              {'icono': 'cohete', 'titulo': 'Cómo lanzar tu marca',
               'bajada': 'el lanzamiento paso a paso'},
              {'icono': 'suscripcion', 'titulo': 'Suscripción desde el día 1',
               'bajada': 'armado desde el minuto cero'},
          ]})

    sobre('abajo', saltar=17, elementos=[
        {'clase': 'tarjeta', 'en': 6, 'n': 1, 'icono': 'suscripcion',
         'titulo': 'Desde el minuto 1', 'bajada': 'el modelo armado'},
        {'clase': 'tarjeta', 'en': 13, 'n': 2, 'icono': 'reloj',
         'titulo': 'Sin frenar nada', 'bajada': 'de lo que ya tenés'},
    ])

    sobre('derecha', saltar=16, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'sin frenar lo que tenés', 'bajada': 'si ya tenés una marca'}},
    ])

    pleno('claro', saltar=12, tam=46, en_titular=[0, 2],
          titular={'antes': 'segundo', 'clave': 'tres regalos en vivo'},
          dibujo={'clase': 'trio', 'en': 3, 'dur': 2.2, 'items': [
              {'icono': 'filtro', 'titulo': 'Agente que filtra productos',
               'bajada': 'antes de salir a correrlos'},
              {'icono': 'cohete', 'titulo': 'Estrategia para escalar',
               'bajada': 'a más de un millón por día'},
              {'icono': 'robot', 'titulo': 'IA que te arma los creativos',
               'bajada': 'en automático, sin editor'},
          ]})

    sobre('derecha', saltar=15, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'regalo 1', 'bajada': 'el agente que filtra tus productos'}},
    ])

    sobre('derecha', saltar=19, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'regalo 2', 'bajada': 'la estrategia para escalar estable'}},
    ])

    pleno('claro', saltar=15, tam=42, en_titular=[0, 2],
          titular={'antes': 'regalo 3', 'clave': 'la IA que arma tus creativos'},
          dibujo={'clase': 'abanico', 'n': 7, 'en': 3, 'dur': 1.7})

    sobre('derecha', saltar=14, elementos=[
        {'clase': 'titular', 'en': 1,
         't': {'clave': 'sin renovar creativos', 'bajada': 'ni pagarle a un editor'}},
    ])

    sobre('abajo', saltar=21, elementos=[
        {'clase': 'tarjeta', 'en': 6,  'n': 1, 'icono': 'cohete',
         'titulo': 'Si arrancás de cero', 'bajada': 'el camino desde el día 1'},
        {'clase': 'tarjeta', 'en': 12, 'n': 2, 'icono': 'dinero',
         'titulo': 'Si ya facturás', 'bajada': 'cómo sumarlo en paralelo'},
    ])

    # ====================== EL CIERRE ======================
    sobre('derecha', saltar=16, elementos=[
        {'clase': 'titular', 'en': 3,
         't': {'clave': 'dejá de buscar winners', 'bajada': 'y de renovar creativos'}},
    ])

    pleno('claro', saltar=16, tam=46, en_titular=[0, 1, None, 9],
          titular={'antes': 'registrate', 'clave': 'en el formulario de acá abajo',
                   'bajada': 'y te llevás el acceso a la clase privada'},
          dibujo={'clase': 'trio', 'en': 2, 'dur': 2.0, 'items': [
              {'icono': 'calendario', 'titulo': 'Martes 15', 'bajada': 'a las 18 h'},
              {'icono': 'gente', 'titulo': 'Clase privada', 'bajada': 'en vivo, con regalos'},
              {'icono': 'nieve', 'titulo': 'Modelo completo', 'bajada': 'de principio a fin'},
          ]})

    pleno('claro', saltar=9, tam=46, en_titular=[0, 2],
          titular={'antes': 'nos vemos', 'clave': 'el martes 15'},
          dibujo={'clase': 'fecha', 'dia': '15', 'mes': 'martes', 'hora': '18 h',
                  'en': 3, 'dur': 1.6})

    # ------------------------------------------------------------------------
    # Los tiempos salen de las palabras, no se escriben a mano.
    # ------------------------------------------------------------------------
    escenas = []
    for k, (spec, t0) in enumerate(crudas):
        desde = 0.0 if k == 0 else max(0.0, t0 - ANTICIPO)
        if escenas:
            desde = max(desde, escenas[-1]['desde'] + 0.6)
            escenas[-1]['hasta'] = round(desde, 3)
        spec['desde'] = round(desde, 3)
        # lo primero de la escena entra EN el arranque, no 0,3 s después: si no,
        # cada escena abría con un cuadro vacío y eran tres segundos en total
        momentos = []
        if spec.get('titular'):
            momentos += [spec['titular'][k] for k in ('tAntes', 'tClave', 'tDespues', 'tBajada')
                         if spec['titular'].get(k) is not None]
        if spec.get('dibujo', {}).get('desde') is not None:
            momentos.append(spec['dibujo']['desde'])
        for el in spec.get('elementos', []):
            if el.get('desde') is not None:
                momentos.append(el['desde'])
        if momentos:
            primero = min(momentos)
            if primero > spec['desde']:
                corre = primero - spec['desde']
                if spec.get('titular'):
                    for k in ('tAntes', 'tClave', 'tDespues', 'tBajada'):
                        if spec['titular'].get(k) == primero:
                            spec['titular'][k] = spec['desde']
                if spec.get('dibujo', {}).get('desde') == primero:
                    spec['dibujo']['desde'] = spec['desde']
                for el in spec.get('elementos', []):
                    if el.get('desde') == primero:
                        el['desde'] = spec['desde']
        escenas.append(spec)

    ult = L.p[L.i - 1]
    escenas[-1]['hasta'] = round(ult.get('e', ult['s'] + 0.4) + desfase + COLA, 3)

    # Nada puede quedar cortado a mitad de la animación. Cada cosa necesita su
    # entrada (0,65 s), lo que tarde su dibujo, y medio segundo de lectura. Si no
    # entra antes de que termine la escena, se adelanta; y si aun así no entra, se
    # le acorta el dibujo. Sin esto «de Estados Unidos» tenía 0,46 s y la red del
    # modelo de suscripción quedaba a medio trazar.
    ENTRADA, LECTURA = 0.65, 0.5
    for spec in escenas:
        fin, ini = spec['hasta'], spec['desde']

        def acomodar(t, extra=0.0):
            necesita = ENTRADA + extra + LECTURA
            return round(max(ini, min(t, fin - necesita)), 3) if fin - ini >= necesita else ini

        if spec.get('titular'):
            for k in ('tAntes', 'tClave', 'tDespues', 'tBajada'):
                if spec['titular'].get(k) is not None:
                    spec['titular'][k] = acomodar(spec['titular'][k])
        d = spec.get('dibujo')
        if d and d.get('desde') is not None:
            dur = d.get('dur', 1.2)
            sobra = fin - acomodar(d['desde'], dur) - ENTRADA - LECTURA
            if sobra < dur:
                d['dur'] = round(max(0.5, sobra), 2)
            d['desde'] = acomodar(d['desde'], d.get('dur', dur))
        for el in spec.get('elementos', []):
            if el.get('desde') is not None:
                el['desde'] = acomodar(el['desde'])


    return ({'video': video, 'duracion': escenas[-1]['hasta'], 'desde': 0,
             'anchoToma': 1920, 'desfase': desfase, 'escenas': escenas}, L.avisos)


if __name__ == '__main__':
    variante = sys.argv[1] if len(sys.argv) > 1 else 'apertura1'
    carpeta = CRUDOS + 'reels/' + BASE + '/'
    video = f'{BASE}-corte-{variante}.mp4'
    plan, avisos = construir(carpeta, video, variante)
    destino = carpeta + f'vsl-props-{variante}.json'
    json.dump(plan, open(destino, 'w'), ensure_ascii=False, indent=1)
    avatar = {'apertura1': 'Genesis Lite', 'apertura2': 'Genesis OS'}.get(variante, '?')
    print(f'  (desfase del cuerpo contra apertura1: {plan["desfase"]:+.3f}s)')
    print(f'{variante} · {avatar} · {len(plan["escenas"])} escenas · {plan["duracion"]}s  ->  {destino}')
    manu = pantalla = 0.0
    for e in plan['escenas']:
        d = e['hasta'] - e['desde']
        # en las escenas «sobre» Manu también está, con el gráfico encima
        if e['tipo'] == 'pleno':
            pantalla += d
        else:
            manu += d
        extra = ''
        if e['tipo'] == 'pleno' and e.get('titular'):
            extra = '  «' + e['titular'].get('clave', '') + '»'
        elif e['tipo'] == 'sobre':
            extra = '  ' + str(len(e['elementos'])) + ' encima'
        print(f'  {e["desde"]:>6.2f}-{e["hasta"]:>6.2f}  {d:>5.2f}s  {e["tipo"]:<7}{extra}')
    tot = manu + pantalla
    print(f'  Manu en pantalla {manu:.1f}s ({100*manu/tot:.0f}%) · '
          f'gráfico pleno {pantalla:.1f}s ({100*pantalla/tot:.0f}%)')
    if avisos:
        print('\nAvisos (el texto escrito no coincide con lo que dice):')
        for a in avisos:
            print('  ·', a)
