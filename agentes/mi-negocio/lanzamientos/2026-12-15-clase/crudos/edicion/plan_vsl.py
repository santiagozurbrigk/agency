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


def construir(carpeta, video, variante='apertura1'):
    pal = palabras_del_corte(carpeta, video)
    L = Lector(pal)
    crudas = []     # (escena, índice de su primera palabra)

    def cuando(ini, en):
        """El segundo en que Manu dice la palabra número `en` de esta escena."""
        return round(pal[min(ini + en, len(pal) - 1)]['s'], 3)

    def camara(saltar=None, hasta=None):
        ini = L.i
        L.saltar_hasta(hasta) if hasta else L.saltar(saltar)
        crudas.append(({'tipo': 'camara'}, ini))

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
        crudas.append(({'tipo': 'sobre', 'zona': zona, 'elementos': elementos}, ini))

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
        crudas.append((e, ini))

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

    # ------------------------------------------------------------------------
    # Los tiempos salen de las palabras, no se escriben a mano.
    # ------------------------------------------------------------------------
    escenas = []
    for k, (spec, ini) in enumerate(crudas):
        desde = 0.0 if k == 0 else max(0.0, pal[ini]['s'] - ANTICIPO)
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
    escenas[-1]['hasta'] = round(ult.get('e', ult['s'] + 0.4) + COLA, 3)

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
             'anchoToma': 1920, 'escenas': escenas}, L.avisos)


if __name__ == '__main__':
    variante = sys.argv[1] if len(sys.argv) > 1 else 'apertura1'
    carpeta = CRUDOS + 'reels/' + BASE + '/'
    video = f'{BASE}-corte-{variante}.mp4'
    plan, avisos = construir(carpeta, video, variante)
    destino = carpeta + f'vsl-props-{variante}.json'
    json.dump(plan, open(destino, 'w'), ensure_ascii=False, indent=1)
    avatar = {'apertura1': 'Genesis Lite', 'apertura2': 'Genesis OS'}.get(variante, '?')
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
