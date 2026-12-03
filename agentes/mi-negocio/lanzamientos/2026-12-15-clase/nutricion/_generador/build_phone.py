"""Rearma whatsapp-celular.html: python3 wsp2json.py && python3 videos2json.py && python3 build_phone.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
j = lambda f: json.dumps(json.load(open(os.path.join(H, f))), ensure_ascii=False).replace('</', '<\\/')
t = open(os.path.join(H, 'phone_tpl.html')).read()
open(os.path.join(H, '..', 'whatsapp-celular.html'), 'w').write(t.replace('{{DATA}}', j('wsp.json')).replace('{{VIDEOS}}', j('videos.json')))
print('ok')
