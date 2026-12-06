# -*- coding: utf-8 -*-
"""Corrige los subtitulos: solo lo que Whisper escribio mal, nunca lo que Manu dijo.

Alinear contra el guion escrito sirve para ENCONTRAR los candidatos, no para aplicarlos:
el guion esta en voseo y Manu tutea la mitad del tiempo, asi que pisarlo con el guion
haria justo lo que hay que evitar, que el subtitulo no diga lo que se escucha.

Entonces se aplica una lista curada: marcas, terminos del nicho y palabras que no
existen. Lo demas queda como se oye.
"""
import json, os, re, sys, unicodedata

# una palabra -> una palabra
PALABRA = {
    'wiener': 'winner', 'winer': 'winner', 'winar': 'winner', 'wieners': 'winners',
    'winers': 'winners', 'winars': 'winners',
    'bruins': 'Grüns', 'grunz': 'Grüns', 'gruns': 'Grüns', 'grounds': 'Grüns',
    'ima': 'IM8', 'em8': 'IM8',
    'sspa': 'CPA', 'spa': 'CPA', 'cpi': 'CPA', 'epa': 'CPA',
    'testigo': 'testeo', 'testido': 'testeo', 'testigos': 'testeos', 'testar': 'testear',
    'reponar': 'reponer', 'suelda': 'suelta', 'piaste': 'pegaste', 'volvies': 'volvés',
    'calar': 'escalar', 'escargarla': 'escalarla', 'rendable': 'rentable',
    'arrasnúa': 'renueva', 'arremota': 'renueva', 'arrenueva': 'renueva',
    'reanuda': 'renueva', 'reanuncia': 'renueva', 'renova': 'renueva',
    'preventirás': 'Tirás', 'díseme': 'decime', 'maracón': 'marca',
    'arrátate': 'Anotate', 'andate': 'Anotate', 'mirad': 'mirá',
    'sobretodo': 'sobre todo', 'mentoria': 'mentoría', 'metodo': 'método',
    'adidas': 'Ads', 'e-m8': 'IM8', 're-compras': 'recompras', 'destino': 'testeo', 'suscriptos': 'suscriptos',
}
# varias palabras -> varias palabras
FRASE = [
    ('la gente que filtra',   'el agente que filtra'),
    ('a la gente que filtra', 'al agente que filtra'),
    ('una gente que filtra',  'un agente que filtra'),
    ('en la gente que filtra','el agente que filtra'),
    ('la gente que te filtra','el agente que te filtra'),
    ('una gente que te',      'un agente que te'),
    ('una gente que no',      'un agente que no'),
    ('tengo una gente',       'tengo un agente'),
    ('te voy a arreglar',     'te voy a regalar'),
    ('voy a arreglar',        'voy a regalar'),
    ('estoy a regalar',       'te voy a regalar'),
    ('se le evita',           'se le debita'),
    ('atleti green',          'Athletic Greens'),
    ('trete de greens',       'Athletic Greens'),
    ('asillar en casa',       'si arrancás'),
    ('tuicomars',             'tu ecommerce'),
]


# Correcciones de un anuncio en particular, de la revision del 6/12.
#
# Van por FRASE y no por segundo. La revision anota el segundo del video editado
# y palabras.json esta en el reloj de la toma cruda, asi que casar por tiempo
# obligaria a invertir el mapeo de tramos; la frase equivocada, en cambio, es
# unica dentro de su anuncio y no se mueve si se rehace el corte.
#
# Las que la revision marco «escuchar el audio» se resolvieron escuchando con
# escuchar.py, no copiando el guion. El caso repetido es la linea de la clase:
# en el 11, el 19 y el 20 el modelo oye «te dieron una clase gratis» las tres
# veces, y en «el martes 15 a las 18 horas ___ una clase gratis 100% en vivo»
# lo unico que cierra es «te doy una clase gratis».
PUNTUAL = {
    '11': [
        ('marcas ¿por eso el martes',   'marcas por eso el martes'),
        ('100% en vivo?',               '100% en vivo'),
        ('de bajas mensual',            'de bajas mensuales'),
        ('nadie se suscriba',           'nadie se suscribe'),
        ('asi congelaron marcas',       'así crearon marcas'),
        ('18 horas pudieron a clase gratis', '18 horas te doy una clase gratis'),
        ('que te hara dar a todos tus creativos', 'que te renovará todos tus creativos'),
        ('todo esto en argentina',      'todo esto en Argentina'),
    ],
    '12': [
        ('si no sabes que te dice',     'si no sabés qué te dice'),
        ('ahi no me dices si alguien',  'ahí no medís si alguien'),
        ('una sola vez me dices si',    'una sola vez, medís si'),
        ('de pesos por 100% estable',   'de pesos por día 100% estable'),
        ('asi si asistis',              'así que si asistís'),
    ],
    '16': [
        ('se le cobran automatico',     'se le cobra en automático'),
        ('una base de ahi estan',       'una base de clientes ahí están'),
        ('el sistema que usan mis marcas', 'el sistema que uso en mis marcas'),
    ],
    '17': [
        ('este video le va a quedar mal', 'Este video les va a caer mal'),
        ('y en martes 15',              'y el martes 15'),
        ('el panel de mis mes por mes', 'el panel de mis marcas mes por mes'),
        ('regalar a gente que filtre tus productos', 'regalar al agente que filtra tus productos'),
    ],
    '18': [
        ('este es su voz',              'Este sos vos'),
        ('un producto esperas tres dias','un producto, esperás tres días'),
    ],
    '19': [
        ('te llega anotate ahi',        'te llega todo'),
        ('de martes 15',                'el martes 15'),
        ('18 horas te dieron una clase gratis', '18 horas te doy una clase gratis'),
    ],
    '20': [
        ('son los que me gracias',      'son los que me compran gracias'),
        ('18 horas te daran una clase gratis', '18 horas te doy una clase gratis'),
        ('un producto winner todo lo que', 'un producto winner. Todo lo que'),
        ('de un producto winner y para', 'de un producto winner y para'),
        ('absolutamente todo asi te registras', 'absolutamente todo si te registrás'),
    ],
    '21': [
        ('te dijeron que haces el mes siguiente', 'te dijeron qué hacés el mes siguiente'),
    ],
    '23': [
        ('ya vivis de el e-commerce',   'ya vivís del e-commerce'),
        ('asi como tengo 3943 clientes', 'así como tengo 3.943 clientes'),
        ('para vivir del ecom de verdad','para vivir del ecom de verdad'),
        ('porque son tuyos el martes',  'porque son tuyos. El martes'),
        ('winner y crees que',          'winner y creés que'),
        ('18 horas te dieron una clase gratis', '18 horas te doy una clase gratis'),
    ],
    '15': [
        ('y en la cuarta ¿si? en mi marca', 'y en la cuarta, en mi marca'),
    ],
    '22': [
        ('meses 3943 suscriptores',      'meses. 3.943 suscriptores'),
    ],
    '24': [
        ('y es que ¿sabes cuanto te entra', 'y es que sabés cuánto te entra'),
        ('el mes que viene?',            'el mes que viene'),
        ('un piso ya sabes cuantos',     'un piso. Ya sabés cuántos'),
    ],
    '25': [
        ('si dejas de subir creativos',  'si dejás de subir creativos'),
    ],
    '26': [
        ('un 40% de esto es gracias',   'un 40% de margen. Esto es gracias'),
        ('si asistis regalo el sistema','si asistís te regalo el sistema'),
        ('y te veo hoy',                'y te veo ahí'),
    ],
    '27': [
        ('buscarlos completamente desde y asi como', 'buscarlos completamente desde cero. Y así como'),
        ('asi si asistis',              'así que si asistís'),
        ('seguramente apagas la campana','seguramente apagás la campaña'),
    ],
    '28': [
        # escuchado con escuchar.py: dice «pasa al reves. Cada cliente se suma
        # al anterior»; al subtitulo le faltaba la palabra y el punto, y por eso
        # juntaba dos frases en un bloque
        ('los meses pasa al cada cliente', 'los meses pasa al revés. Cada cliente'),
    ],
    '29': [
        ('hoy en dia yo tenes corriendo','hoy en día ya tenés corriendo'),
    ],
    '30': [
        ('que es un cobre automatico',  'que es un cobro automático'),
        ('el que llega ultimo pierde ¿por que? porque pegas',
         'el que llega último pierde. Por qué. Porque pegás'),
    ],
    '31': [
        ('teste el nicho de quimicos',  'Testé el nicho de químicos'),
        ('testear quimicos ganar',      'testear químicos para ganar'),
        ('de pesos por 100% estable',   'de pesos por día 100% estable'),
        ('asi si asistis',              'así que si asistís'),
    ],
}

# Lo que la revision marco y en los datos YA esta bien. Puede ser que lo haya
# leido del video viejo, o que el subtitulo se vea distinto de como quedo
# guardado. No se toca a ciegas: queda anotado para mirarlo en el render nuevo.
YA_ESTABA = [
    ('30', 'no tenes',  'en palabras.json dice «al mes tenés», ya con acento'),
    ('31', 'no pegas',  'no aparece esa frase en el anuncio'),
    ('31', 'exploto',   'en palabras.json dice «si no explotó», ya con acento'),
    ('10', 'haciendo',  'la revision dudaba entre «haciendo» y «hablando»; falta escuchar'),
]

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ]', '', t)

MINUSCULA = {'winner', 'winners', 'testeo', 'testeos', 'testear', 'reponer', 'suelta',
             'escalar', 'escalarla', 'rentable', 'renueva', 'método', 'mentoría',
             'debita', 'agente'}

def como_estaba(nuevo, viejo, arranca_frase=False):
    """Respeta el signo final. La mayuscula solo si de verdad arranca la frase: Whisper
    escribe «Wiener» con mayuscula porque lo toma por un nombre propio."""
    cola = re.search(r'[.,;:!?»)]+$', viejo)
    if viejo[:1].isupper() and (arranca_frase or nuevo.lower() not in MINUSCULA):
        nuevo = nuevo[:1].upper() + nuevo[1:]
    return nuevo + (cola.group(0) if cola else '')

def repartir_ajustado(viejas, nuevas):
    """Reparte los tiempos cambiando lo menos posible.

    `repartir` a secas estira TODAS las palabras de la frase sobre el mismo
    tramo. Cuando la correccion agrega una palabra, eso corre las de al lado, y
    si el corte tiene un empalme ahi al lado, la palabra corrida cae en el hueco
    entre dos tramos y desaparece del video: paso en el 28, donde «Cada cliente»
    se fue al hueco entre 22,21 y 22,495 y de paso dejo al zoom sin su frase.

    Asi que las palabras del principio y del final que no cambian conservan su
    tiempo exacto, y solo se reparte el pedazo del medio que si cambio.
    """
    nv, nn = [norm(w['w']) for w in viejas], [norm(w) for w in nuevas]
    i = 0
    while i < len(nv) and i < len(nn) and nv[i] == nn[i]:
        i += 1
    j = 0
    while (j < len(nv) - i and j < len(nn) - i
           and nv[len(nv) - 1 - j] == nn[len(nn) - 1 - j]):
        j += 1
    cabeza = [{'w': nuevas[k], 's': viejas[k]['s'], 'e': viejas[k]['e']} for k in range(i)]
    cola = [{'w': nuevas[len(nn) - 1 - k], 's': viejas[len(nv) - 1 - k]['s'],
             'e': viejas[len(nv) - 1 - k]['e']} for k in range(j - 1, -1, -1)]
    medio_v, medio_n = viejas[i:len(nv) - j], nuevas[i:len(nn) - j]
    if not medio_n:
        return cabeza + cola
    if not medio_v:   # solo se agrega: se mete en el borde de la cabeza
        ancla = cabeza[-1] if cabeza else cola[0]
        medio = [{'w': w, 's': ancla['e'], 'e': ancla['e']} for w in medio_n]
        return cabeza + medio + cola
    return cabeza + repartir(medio_v, medio_n) + cola


def repartir(pal, nuevas):
    a, z = pal[0]['s'], pal[-1]['e']
    largos = [max(1, len(w)) for w in nuevas]; tot = sum(largos)
    out, t = [], a
    for w, L in zip(nuevas, largos):
        d = (z - a) * L / tot
        out.append({'w': w, 's': round(t, 3), 'e': round(min(z, t + d), 3)}); t += d
    return out

def aplicar_frases(pal, pares, cambios):
    """Reemplaza frases enteras, respetando mayuscula inicial y signo final."""
    N = [norm(w['w']) for w in pal]
    out, i = [], 0
    while i < len(pal):
        hecho = False
        for viejo, nuevo in pares:
            v = [norm(x) for x in viejo.split()]
            if v and N[i:i + len(v)] == v:
                nn = nuevo.split()
                fin = re.search(r'[.,;:!?»)]+$', pal[i + len(v) - 1]['w'])
                if fin:
                    nn[-1] += fin.group(0)
                if pal[i]['w'][:1].isupper():
                    nn[0] = nn[0][:1].upper() + nn[0][1:]
                out += repartir_ajustado(pal[i:i + len(v)], nn)
                cambios.append((' '.join(x['w'] for x in pal[i:i + len(v)]), ' '.join(nn)))
                i += len(v)
                hecho = True
                break
        if not hecho:
            out.append(pal[i])
            i += 1
    return out


# Palabras que Whisper escribe en mayuscula por tomarlas por nombre propio.
# Se bajan salvo que de verdad arranquen la frase.
BAJAR = {'winner', 'winners', 'ecom', 'constantemente', 'saques', 'testeos',
         'creativos', 'suscriptores'}


def bajar_mayusculas(pal, cambios):
    for i, w in enumerate(pal):
        limpio = w['w'].strip('.,;:!?¿¡»)«(')
        if not limpio[:1].isupper() or limpio.lower() not in BAJAR:
            continue
        arranca = i == 0 or bool(re.search(r'[.!?]$', pal[i - 1]['w']))
        if arranca:
            continue
        nuevo = w['w'].replace(limpio, limpio[0].lower() + limpio[1:], 1)
        cambios.append((w['w'], nuevo))
        w['w'] = nuevo
    return pal


def corregir(pal, pref=None):
    cambios = []
    # 0. pegotes de guion: Whisper parte "e-commerce" en "e" y "-commerce"
    junto, j = [], 0
    while j < len(pal):
        if j + 1 < len(pal) and pal[j+1]['w'].startswith('-') and len(pal[j]['w']) <= 2:
            una = pal[j]['w'] + pal[j+1]['w']
            cambios.append((pal[j]['w'] + ' ' + pal[j+1]['w'], una))
            junto.append({'w': una, 's': pal[j]['s'], 'e': pal[j+1]['e']}); j += 2
        else:
            junto.append(pal[j]); j += 1
    pal = junto
    # 1a. las de este anuncio, que son mas especificas que las generales
    if pref and pref in PUNTUAL:
        pal = aplicar_frases(pal, PUNTUAL[pref], cambios)
    # 1b. frases generales
    out = aplicar_frases(pal, FRASE, cambios)
    # 2z. seguro: una correccion que agrega palabras y cuya frase de busqueda es
    # prefijo de su propio resultado duplica la palabra si se reaplica. Paso con
    # «desde cero. cero» en el 27. Mejor que avise a que pase callado.
    for i in range(1, len(out)):
        if norm(out[i]['w']) and norm(out[i]['w']) == norm(out[i - 1]['w']):
            cambios.append((f"!! palabra repetida: «{out[i-1]['w']} {out[i]['w']}»", 'REVISAR'))
    # 2a. la mayuscula de mas
    out = bajar_mayusculas(out, cambios)
    # 2. palabras sueltas
    for i, w in enumerate(out):
        k = norm(w['w'])
        if k in PALABRA and PALABRA[k].lower() != w['w'].lower().strip('.,;:!?»)'):
            arranca = i == 0 or bool(re.search(r'[.!?]$', out[i-1]['w']))
            nuevo = como_estaba(PALABRA[k], w['w'], arranca)
            cambios.append((w['w'], nuevo)); w['w'] = nuevo
    return out, cambios

if __name__ == '__main__':
    aplicar = '--aplicar' in sys.argv
    tot = 0
    for base in sorted(os.listdir('reels')):
        p = 'reels/' + base + '/palabras.json'
        if not os.path.exists(p): continue
        pal = json.load(open(p))['palabras']
        out, cambios = corregir(pal, base[:2])
        if cambios:
            tot += len(cambios)
            print(f"{base[:40]:<42} " + ' · '.join(f"«{v}»→«{n}»" for v, n in cambios[:9])
                  + (f" (+{len(cambios)-9})" if len(cambios) > 9 else ""))
        if aplicar and cambios:
            json.dump({"palabras": out}, open(p, 'w'), ensure_ascii=False, indent=1)
    print(f"\n{tot} correcciones" + (" · APLICADAS" if aplicar else " · propuesta"))
