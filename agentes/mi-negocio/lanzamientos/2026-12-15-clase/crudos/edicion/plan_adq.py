# -*- coding: utf-8 -*-
"""Qué captura lleva cada anuncio de adquisición y anclada a qué.

Los testimonios salen de las marcas [CAPTURA: ...] de los guiones; el archivo se elige
por la cifra, con el README de testimonios/alumnos. La cifra se busca como la dice Manu
en la grabacion, no como la escribe el guion.
"""
T = '/home/user/agency/agentes/mi-negocio/testimonios/alumnos/'

# cifra que dice -> archivo de la captura
POR_CIFRA = {
    '5,9':  T + '03-dashboard-104-ordenes-5.9M-facturacion.png',
    '6,4':  T + '04-dashboard-111-ordenes-6.4M-facturacion.png',
    '10,4': T + '05-dashboard-192-ordenes-10.4M-facturacion.png',
    '9,5':  T + '06-dashboard-177-ordenes-9.5M-facturacion.png',
    '1,7':  T + '07-dashboard-34-ordenes-1.7M-facturacion.png',
    '34,2': T + 'jose/jose-01-615-ordenes-34.2M-facturacion.png',
    '18,3': T + 'jose/jose-04-331-ordenes-18.3M-facturacion.png',
    '16,2': T + 'jose/jose-06-288-ordenes-16.2M-facturacion.png',
    '810':  T + 'jose/jose-07-1nov-810-ordenes-45.0M-facturacion.png',
    '25':   T + 'jose/jose-04-331-ordenes-18.3M-facturacion.png',   # margen +25%, ganancia +49%
}
# la de Andres Kette ($6,6M) queda afuera: muestra la marca del dashboard y su nombre,
# y el README pide taparlos y pedirle permiso.
SIN_PERMISO = {'6,6'}

# por creativo: las cifras de testimonio que nombra, en orden
TESTIMONIOS = {
    '12': ['10,4'], '13': ['18,3'], '14': ['810'],  '16': ['25'],
    '17': ['6,4'],  '18': ['5,9'],  '19': ['1,7'],  '20': ['6,6'],
    '21': ['9,5'],  '22': ['6,4'],  '23': ['34,2'], '24': ['16,2'],
    '27': ['10,4'], '29': ['1,7'],
}
# donde Manu YA muestra los regalos en el iPad o la notebook: no va tarjeta
MUESTRA_REGALOS = {'10', '12', '13', '14', '15'}

# Donde Manu dice la cifra distinto al guion, el ancla va a mano: en el 27 dice "32%"
# (el margen del alumno) y no "10,4", y en el 29 dice "43%" y nunca el monto.
ANCLA = {('27', '10,4'): '32%', ('29', '1,7'): '43%'}
