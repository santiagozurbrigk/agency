import re,json
md=open('/home/user/agency/agentes/mi-negocio/lanzamientos/2026-12-15-clase/nutricion/whatsapp-nutricion.md').read()
lines=md.split('\n')
days=[];cur=None;time='';pending_video=None;mode=None
def newday(key,label,date,sub=''):
    global cur; cur={'key':key,'label':label,'date':date,'sub':sub,'info':[],'msgs':[]}; days.append(cur)
def add(m):
    m.setdefault('t',time); cur['msgs'].append(m)
DAYMAP={
 'Bienvenida':('bienvenida','Bienvenida','Al entrar al grupo'),
 'DÍA 1':('d1','Mié 9','Miércoles 9 de diciembre'),'DÍA 2':('d2','Jue 10','Jueves 10 de diciembre'),
 'DÍA 3':('d3','Vie 11','Viernes 11 de diciembre'),'DÍA 4':('d4','Sáb 12','Sábado 12 de diciembre'),
 'DÍA 5':('d5','Dom 13','Domingo 13 de diciembre'),'DÍA 6':('d6','Lun 14','Lunes 14 de diciembre'),
 'DÍA 7':('d7','Mar 15 · Clase','Martes 15 de diciembre'),
}
i=0
def clean(s):
    s=re.sub(r'\*\*(.+?)\*\*',r'\1',s); return s
while i<len(lines):
    l=lines[i]
    if l.startswith('## '):
        h=l[3:]
        if h.startswith('Checklist'): break
        for k,(key,lab,date) in DAYMAP.items():
            if h.startswith(k):
                sub=h.split('·',2)[-1].strip() if '·' in h else ''
                newday(key,lab,date,sub.strip('«»')); time=''; mode=None
        i+=1; continue
    if cur is None: i+=1; continue
    if l.startswith('### Post-clase'):
        newday('post','Post-clase','Después de la clase'); time=''; i+=1; continue
    if l.startswith('### Durante'):
        mode='durante'; cur['msgs'].append({'k':'sep','text':'Durante la clase · lo manda el equipo cuando aparece cada diapositiva'}); i+=1; continue
    if l.startswith('### Después'):
        mode=None; cur['msgs'].append({'k':'sep','text':'Después de la clase'}); i+=1; continue
    if l.startswith('### Antes'): i+=1; continue
    m=re.match(r'^(?:### |\*\*)(.+?)(?:\*\*)?$',l)
    hm=re.match(r'^(?:### |\*\*)((?:\d{1,2}:\d{2}(?: a \d{1,2}:\d{2})?|Al cerrar|30 minutos después|Esa noche|Miércoles 16/12 · \d+:\d+|Jueves 17/12 · \d+:\d+|Viernes 18/12 · \d+:\d+|\[FECHA DE CIERRE\] · \d+:\d+))\s*·?\s*(.*?)(?:\*\*)?$',l)
    if l.startswith(('### ','**')) and hm:
        if pending_video and not pending_video.get('long'): add(dict(pending_video)); pending_video=None
        t=hm.group(1); rest=hm.group(2)
        mm=re.search(r'(\d{1,2}:\d{2})',t); 
        time=mm.group(1) if mm else t
        if 'Miércoles 16' in t and not any(x.get('text')=='Miércoles 16 de diciembre' for x in cur['msgs']): cur['msgs'].append({'k':'date','text':'Miércoles 16 de diciembre'})
        if 'Jueves 17' in t: cur['msgs'].append({'k':'date','text':'Jueves 17 de diciembre'})
        if 'Viernes 18' in t and not any(x.get('text','').startswith('Viernes 18') for x in cur['msgs']): cur['msgs'].append({'k':'date','text':'Viernes 18 de diciembre · cierra a las 23:59'})
        if 'FECHA DE CIERRE' in t and not any(x.get('text')=='[Fecha de cierre]' for x in cur['msgs']): cur['msgs'].append({'k':'date','text':'[Fecha de cierre]'})
        if t in ('Al cerrar','30 minutos después','Esa noche'): time={'Al cerrar':'19:35','30 minutos después':'20:05','Esa noche':'22:00'}[t]
        if '🎥' in rest:
            d=re.search(r'\(([^)]*)\)',rest); dur=d.group(1) if d else ''
            kind='note' if re.search(r'[Nn]ota',rest) else 'video'
            title=re.sub(r'^🎥\s*','',rest); title=re.sub(r'\s*\([^)]*\)','',title).split(':',1)[-1].strip(' «»') if ':' in title else ''
            pending_video={'k':kind,'dur':dur,'title':title.replace('+ texto','').strip(),'t':time}
            if 'largo' in rest: pending_video['long']=True; mode='longvideo'
            # day 7 selfies with Guion: get guion
        elif '🔗' in rest or '📝' in rest or '🖼️' in rest or '🎁' in rest: pending_video=None
        i+=1; continue
    if cur['key']=='bienvenida' and l.startswith('Si el grupo se recicla'): cur['rs']=len(cur['msgs'])
    if l.startswith('Grupo abierto') or l.startswith('### 17:00 a 18:00'): pass
    # bienvenida meta
    if l.startswith('**Nombre del grupo:**'): cur['group']=l.split(':**')[1].strip(); i+=1; continue
    if l.startswith('**Descripción del grupo:**'): cur['desc']=l.split(':**')[1].strip(); i+=1; continue
    if re.match(r'^\*\*(Creencias? que se rompen?|Objetivo|Regalos?):\*\*',l):
        cur['info'].append(clean(l)); i+=1; continue
    mb=re.match(r'^\*\*Antes de mandarla:\*\*\s*«(.+)»',l)
    if mb: add({'k':'text','text':mb.group(1)}); i+=1; continue
    if l.startswith('🖼️'):
        tx=l[2:].strip().lstrip('️').strip(); tx=re.sub(r'^\*\*[^*]*:\*\*\s*','',tx)
        sm=re.match(r'Slide (p\d{3}) · (.*)',tx); cm=re.match(r'Captura ([a-z0-9_-]+\.jpg) · (.*)',tx)
        if sm: add({'k':'img','text':sm.group(2),'src':'capturas-webinar/'+sm.group(1)+'.jpg','lab':'Slide '+sm.group(1)+' del webinar'})
        elif cm: add({'k':'img','text':cm.group(2),'src':'capturas-webinar/'+cm.group(1),'lab':('Captura del regalo' if cm.group(1).startswith('mapa') else 'Captura de la comunidad')})
        else: add({'k':'img','text':tx})
        i+=1; continue
    if l.startswith('🎥'):
        tx=l[1:].strip(); d=re.search(r'(\d+ s)',tx)
        add({'k':'video','dur':d.group(1) if d else '','title':tx,'caption':''}); i+=1; continue
    if l.startswith('**Respuesta por privado'):
        cur['msgs'].append({'k':'trigger','text':'Por privado, a cada uno que escribe PRODUCTO · lo manda el equipo'}); i+=1; continue
    if l.startswith('**Respuesta automática'):
        mm2=re.match(r'^\*\*(.+?)\*\*\s*(.*)$',l)
        cur['msgs'].append({'k':'trigger','text':mm2.group(1)+' · la manda WhatsApp Business por privado'}); i+=1; continue
    if l.startswith('Guion:') and pending_video:
        g=re.search(r'«(.+)»',l); pending_video['script']=g.group(1) if g else ''
        if pending_video.get('k')=='video' and 'selfie' in (pending_video.get('title','')+'selfie'):
            pass
        i+=1; continue
    if l.startswith(('**Guion','Guion (modo Manu):')) and not re.search(r'«.+»',l):
        mode='longvideo'; i+=1; continue
    if l.startswith('**Texto'):
        mode='caption'; i+=1; continue
    if l.startswith('>') and mode=='longvideo':
        while i<len(lines) and lines[i].startswith('>'): i+=1
        continue
    if l.startswith('>'):
        if mode=='caption': mode=None
        blk=[]
        while i<len(lines) and lines[i].startswith('>'):
            blk.append(lines[i][1:].lstrip()); i+=1
        text='\n'.join(blk).strip()
        text=re.sub(r'\n{2,}','\n\n',text)
        text=clean(text)
        if pending_video:
            v=dict(pending_video); v.pop('long',None); v['caption']=text; add(v); pending_video=None
        else: add({'k':'text','text':text})
        continue
    if l.startswith('|') and mode=='durante':
        cells=[c.strip() for c in l.strip().strip('|').split('|')]
        if cells[0] not in ('Cuando aparece','---') and not set(cells[0])<=set('-'):
            cur['msgs'].append({'k':'trigger','text':'Cuando aparece: '+clean(cells[0])})
            if cells[1] and cells[1]!='—': cur['msgs'].append({'k':'img','text':'Captura: '+cells[1],'t':'','from':'equipo'})
            txt=cells[2]
            q=re.findall(r'«(.+?)»',txt)
            body='\n\n'.join(q) if q else txt
            lk=re.search(r'\+ (\[LINK [A-ZÁÉÍÓÚ ]+\])',txt)
            if lk: body+=' '+lk.group(1) if body.endswith(('👉','👇')) else '\n'+lk.group(1)
            elif '+ link' in txt: body+=' [LINK CLASE]' if body.endswith('👉') else '\n[LINK CLASE]'
            cur['msgs'].append({'k':'text','text':body,'t':'','from':'equipo'})
            if '@all aparte' in txt: cur['msgs'].append({'k':'text','text':'@all','t':'','from':'equipo'})
        i+=1; continue
    if l.startswith('- ') and cur['key']=='d6' and time=='17:00':
        i+=1; continue
    i+=1
for d in days:
    if d['key']=='bienvenida':
        rs=d.pop('rs'); fx,rc=d['msgs'][:rs],d['msgs'][rs:]
        d['msgs']=[{'k':'trigger','text':'Solo si se recicla el grupo del 17/11 (van una vez, antes de la bienvenida)'}]+rc+[{'k':'trigger','text':'Mensaje fijado (solo este se fija)'},fx[0],{'k':'trigger','text':'Enseguida, uno abajo del otro'}]+fx[1:]
    if d['key']=='d6':
        idx=next(j for j,m in enumerate(d['msgs']) if m.get('t') in ('18:05','19:00'))
        ins=[{'k':'img','text':'Captura del aviso de las 13:00','t':'16:45'},
             {'k':'text','text':'genteee en 15 abrimos el grupo, preparen las preguntas','t':'16:45'},
             {'k':'sep','text':'17:00 a 18:00 · Grupo abierto: todos pueden escribir. Manu responde cada pregunta citándola, con una nota de video'},
             {'k':'text','text':'quedo atento genteee','t':'17:00'},
             {'k':'note','dur':'1 min','caption':'','title':'Respuesta a una pregunta (citada)','t':'17:05'},
             {'k':'text','text':'de diez gente, buenas preguntas. mañana a las 18hs, el link lo mando por acá nada más','t':'18:00'}]
        d['msgs'][idx:idx]=ins
json.dump(days,open(__import__('os').path.join(__import__('os').path.dirname(__file__),'wsp.json'),'w'),ensure_ascii=False,indent=1)
for d in days:
    print(d['key'],d['label'],len(d['msgs']),[ (m['k'],m.get('t'),(m.get('text') or m.get('caption') or m.get('title') or '')[:40]) for m in d['msgs']][:60])
