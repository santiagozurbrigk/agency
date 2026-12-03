import sys,re
sys.path.insert(0,'.')
from md2html import conv
base='/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/nutricion/'
def body(f):
    md=open(base+f).read()
    md=re.sub(r'^# .*\n','',md,count=1)  # drop doc title
    return conv(md)
cal,wsp,mail=body('calendario-y-regalos.md'),body('whatsapp-nutricion.md'),body('emails-nutricion.md')
tpl=open('tpl.html').read()
wins=body('wins-discord.md')
videos=body('videos-a-grabar.md')
out=tpl.replace('{{VIDEOS}}',videos).replace('{{WINS}}',wins).replace('{{CAL}}',cal).replace('{{WSP}}',wsp).replace('{{MAIL}}',mail)
open(base+'nutricion-15-12.html','w').write(out)
print(len(out))
