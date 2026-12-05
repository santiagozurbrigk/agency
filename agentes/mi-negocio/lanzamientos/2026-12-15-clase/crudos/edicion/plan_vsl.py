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

# Cuánto antes de su primera palabra entra cada escena. Con 0,3 s termina de
# entrar justo cuando Manu la dice; sin esto llegaba tarde y se notaba.
ANTICIPO = 0.30
COLA = 0.55          # lo que sigue la última escena después de la última palabra

# Recortes sobre la toma de 1920x1080. Medido sobre la toma, no a ojo: la remera
# va de x=502 a x=1235 (centro en 868) y la cabeza arranca en y=164.
PLANOS = {
    'abierto': None,
    'medio':   {'x': 218, 'y': 45,  'ancho': 1300},
    'cerrado': {'x': 398, 'y': 95,  'ancho': 940},
}


# Lo que se muestra sale de lo que Manu realmente dice, no de lo que yo escriba:
# las dos aperturas tienen diferencias («podés» en una, «puedes» en la otra) y el
# gráfico tiene que coincidir con el audio. Esto solo arregla el voseo y lo que
# el oído automático escribe mal.
CORRECCIONES = {
    'puedes': 'podés', 'podes': 'podés', 'necesitas': 'necesitás', 'necesitan': 'necesitás',
    'tenes': 'tenés', 'queres': 'querés',
    'arrancas': 'arrancás', 'facturas': 'facturás', 'como': 'cómo',
    'cual': 'cuál', 'tu': 'tu', 'grabate': 'grabate',
}


def mostrar(dicha, escrita):
    """Qué palabra se dibuja: la dicha, corregida, salvo que lo escrito sea igual."""
    base = CORRECCIONES.get(normal(dicha))
    if base is None:
        return dicha if normal(dicha) != normal(escrita) else escrita
    # respetamos la mayúscula inicial de lo que venía
    return base.capitalize() if dicha[:1].isupper() else base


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


def construir(carpeta, video):
    pal = palabras_del_corte(carpeta, video)
    L = Lector(pal)
    crudas = []     # (escena, índice de su primera palabra)

    def texto(fondo, lineas, icono=None):
        ini = L.i
        ls = [L.linea(t, x) for t, x in lineas]
        e = {'tipo': 'texto', 'fondo': fondo, 'lineas': [l for l in ls if l]}
        if icono:
            e['icono'] = icono
        crudas.append((e, ini))

    def cifra(fondo, antes, numero, salta, despues, simbolo=None):
        ini = L.i
        a = L.linea('chico', antes) if antes else None
        L.saltar(salta)
        d = L.linea('chico', despues) if despues else None
        e = {'tipo': 'cifra', 'fondo': fondo, 'cifra': numero}
        if simbolo:
            e['simbolo'] = simbolo
        if a:
            e['antes'] = a
        if d:
            e['despues'] = d
        crudas.append((e, ini))

    def tarjetas(fondo, titulo, items, saltar, retrasos):
        """retrasos: a cuántas palabras del arranque se nombra cada tarjeta, para
        que entre cuando la dice sea cual sea la apertura."""
        ini = L.i
        t = L.linea('chico', titulo) if titulo else None
        base = L.i
        for it, salto in zip(items, retrasos):
            if base + salto < len(pal):
                it['desde'] = pal[base + salto]['s']
        L.saltar(saltar)
        e = {'tipo': 'tarjetas', 'fondo': fondo, 'items': items}
        if t:
            e['titulo'] = t
        crudas.append((e, ini))

    def camara(plano, saltar=None, hasta=None):
        ini = L.i
        if hasta:
            L.saltar_hasta(hasta)
        else:
            L.saltar(saltar)
        e = {'tipo': 'camara'}
        if PLANOS[plano]:
            e['recorte'] = PLANOS[plano]
        crudas.append((e, ini))

    # ------------------------------------------------------------------------
    # El guión. Reparto medido sobre la referencia (hook4, 312 s): 53% gráfico y
    # 47% cámara, alternando cada 7,6 s; en su primer tramo, 64/36 cada 5,5 s.
    # El hook va a cámara.
    # ------------------------------------------------------------------------
    camara('abierto', hasta='suscripción')                    # EL HOOK
    tarjetas('oscuro', None, saltar=19, retrasos=[0, 5, 12], items=[
        {'icono': 'producto',  'titulo': 'Sin depender', 'bajada': 'de un winner'},
        {'icono': 'creativos', 'titulo': 'Sin renovar',  'bajada': 'creativos todos los días'},
        {'icono': 'testeo',    'titulo': 'Sin testear',  'bajada': 'a ciegas'},
    ])
    texto('oscuro', [
        ('chico',   'Y lo más importante,'),
        ('gigante', 'sin romper nada'),
        ('chico',   'de lo que hoy en día ya tenés corriendo.'),
    ])
    camara('abierto', saltar=15)                              # se presenta, 275 millones
    cifra('oscuro', antes='con un', numero='40%', salta=2, despues='de margen,')
    cifra('oscuro', antes='con', numero='3.943', salta=1,
          despues='clientes que me compran todos los meses de manera automática en Argentina.')
    camara('abierto', saltar=16)                                # las marcas de Estados Unidos
    texto('claro', [
        ('chico',   'En los siguientes'),
        ('gigante', '60 segundos'),
        ('chico',   'te voy a mostrar como puedes replicarlo para vos en tu marca'),
    ], icono='reloj')
    tarjetas('claro', 'sin importar', saltar=13, retrasos=[2, 7], items=[
        {'icono': 'suscripcion', 'titulo': 'Arrancás', 'bajada': 'de cero'},
        {'icono': 'dinero',      'titulo': 'Facturás', 'bajada': '50 millones al mes'},
    ])
    camara('abierto', saltar=22)
    texto('oscuro', [
        ('chico',   'La mayoría piensa que para escalar'),
        ('gigante', 'necesitas encontrar un winner nuevo'),
        ('chico',   'todo el tiempo o mismo sacar creativos nuevos todas las semanas.'),
    ])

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
        escenas.append(spec)
    ult = L.p[L.i - 1]
    escenas[-1]['hasta'] = round(ult.get('e', ult['s'] + 0.4) + COLA, 3)

    return ({'video': video, 'duracion': escenas[-1]['hasta'], 'desde': 0,
             'anchoToma': 1920, 'escenas': escenas}, L.avisos)


if __name__ == '__main__':
    variante = sys.argv[1] if len(sys.argv) > 1 else 'apertura1'
    carpeta = CRUDOS + 'reels/' + BASE + '/'
    video = f'{BASE}-corte-{variante}.mp4'
    plan, avisos = construir(carpeta, video)
    destino = carpeta + f'vsl-props-{variante}.json'
    json.dump(plan, open(destino, 'w'), ensure_ascii=False, indent=1)
    avatar = {'apertura1': 'Genesis Lite', 'apertura2': 'Genesis OS'}.get(variante, '?')
    print(f'{variante} · {avatar} · {len(plan["escenas"])} escenas · {plan["duracion"]}s  ->  {destino}')
    graf = cam = 0.0
    for e in plan['escenas']:
        d = e['hasta'] - e['desde']
        cam, graf = (cam + d, graf) if e['tipo'] == 'camara' else (cam, graf + d)
        print(f'  {e["desde"]:>6.2f}-{e["hasta"]:>6.2f}  {d:>5.2f}s  {e["tipo"]}'
              + (f'  «{e.get("cifra")}»' if e['tipo'] == 'cifra' else ''))
    print(f'  gráfico {graf:.1f}s ({100*graf/(graf+cam):.0f}%) · '
          f'cámara {cam:.1f}s ({100*cam/(graf+cam):.0f}%)')
    if avisos:
        print('\nAvisos (el texto escrito no coincide con lo que dice):')
        for a in avisos:
            print('  ·', a)
