import re,html,sys
def inline(t,refs):
    t=html.escape(t,quote=False)
    t=re.sub(r'`([^`]+)`',r'<code>\1</code>',t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])',r'<em>\1</em>',t)
    def ref(m):
        u=refs.get(m.group(2).lower())
        return f'<a href="{u}" target="_blank" rel="noopener">{m.group(1)}</a>' if u else m.group(0)
    t=re.sub(r'\[([^\]]+)\]\[([^\]]+)\]',ref,t)
    t=re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',r'<a href="\2" target="_blank" rel="noopener">\1</a>',t)
    t=re.sub(r'(?<!["=>])(https?://[^\s<)]+)',r'<a href="\1" target="_blank" rel="noopener">\1</a>',t)
    return t
def conv(md):
    lines=md.split('\n')
    refs={}
    keep=[]
    for l in lines:
        m=re.match(r'^\[([^\]]+)\]:\s*(\S+)$',l)
        if m: refs[m.group(1).lower()]=m.group(2)
        else: keep.append(l)
    lines=keep; out=[]; i=0
    def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:60]
    while i<len(lines):
        l=lines[i]
        if not l.strip(): i+=1; continue
        m=re.match(r'^(#{1,4})\s+(.*)',l)
        if m:
            n=len(m.group(1)); txt=m.group(2)
            out.append(f'<h{n} id="{slug(txt)}">{inline(txt,refs)}</h{n}>'); i+=1; continue
        if l.strip()=='---': out.append('<hr>'); i+=1; continue
        if l.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i+=1
            h=rows[0]; body=[r for r in rows[2:]]
            s='<div class="tw"><table><thead><tr>'+''.join(f'<th>{inline(c,refs)}</th>' for c in h)+'</tr></thead><tbody>'
            for r in body: s+='<tr>'+''.join(f'<td>{inline(c,refs)}</td>' for c in r)+'</tr>'
            out.append(s+'</tbody></table></div>'); continue
        if l.startswith('>'):
            blk=[]
            while i<len(lines) and lines[i].startswith('>'):
                blk.append(lines[i][1:].lstrip()); i+=1
            paras=[];cur=[]
            for b in blk:
                if b=='' : 
                    if cur: paras.append(cur); cur=[]
                else: cur.append(b)
            if cur: paras.append(cur)
            inner=''.join('<p>'+'<br>'.join(inline(x,refs) for x in p)+'</p>' for p in paras)
            out.append(f'<div class="msg"><button class="cp" type="button">Copiar</button>{inner}</div>'); continue
        if re.match(r'^\s*([*-]|\d+\.)\s+',l):
            ordered=bool(re.match(r'^\s*\d+\.',l)); items=[]
            while i<len(lines) and re.match(r'^\s*([*-]|\d+\.)\s+',lines[i]):
                items.append(re.sub(r'^\s*([*-]|\d+\.)\s+','',lines[i]).rstrip()); i+=1
            tag='ol' if ordered else 'ul'
            out.append(f'<{tag}>'+''.join(f'<li>{inline(x,refs)}</li>' for x in items)+f'</{tag}>'); continue
        para=[]
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|>|\||---$|\s*([*-]|\d+\.)\s)',lines[i]):
            para.append(lines[i].rstrip()); i+=1
        out.append('<p>'+'<br>'.join(inline(x,refs) for x in para)+'</p>')
    return '\n'.join(out)
if __name__=='__main__':
    print(conv(open(sys.argv[1]).read()))
