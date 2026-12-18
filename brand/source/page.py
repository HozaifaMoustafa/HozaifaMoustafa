import json
g=json.load(open('geo.json'))
P={'d':dict(bg='#13162e',ink='#f4efe2',vane=('#4f86e0',.62),dust='#5c5f8f',sm_vane=.8),
   'l':dict(bg='#f4efe2',ink='#13162e',vane=('#2f62b8',.40),dust='#b9b4c9',sm_vane=.52)}
STEMS='M201,180 L209,458 M401,168 L409,446'
ENDS=[(201,180),(209,458),(401,168),(409,446)]
def full(p,bg=True,uid=''):
    c=P[p]; q=g['Q']
    s=f'<rect width="600" height="600" fill="{c["bg"]}"/>' if bg else ''
    s+=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c["dust"]}"/>' for x,y,r in [(90,180,4),(545,330,4),(320,550,4),(520,530,3)]) if bg else ''
    s+=f'<path d="{g["VANE"]}" fill="{c["vane"][0]}" fill-opacity="{c["vane"][1]}"/>'
    s+=f'<path d="{g["SHAFT"]}" fill="{c["ink"]}"/><circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{q[2]:.1f}" fill="{c["ink"]}"/>'
    s+=f'<path d="{STEMS}" stroke="{c["ink"]}" stroke-width="16" stroke-linecap="round" fill="none"/>'
    s+=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="{c["ink"]}"/>' for x,y in ENDS+[tuple(g['NL']),tuple(g['NR'])])
    return s
def small(p,feather=True,bg=True):
    c=P[p]
    s=f'<rect width="600" height="600" fill="{c["bg"]}"/>' if bg else ''
    if feather: s+=f'<path d="{g["VANE"]}" fill="{c["vane"][0]}" fill-opacity="{c["sm_vane"]}"/>'
    s+=f'<path d="{STEMS}" stroke="{c["ink"]}" stroke-width="58" stroke-linecap="round" fill="none"/>'
    s+=f'<path d="{g["CROSS"]}" stroke="{c["ink"]}" stroke-width="50" stroke-linecap="round" fill="none"/>'
    s+=''.join(f'<circle cx="{x}" cy="{y}" r="50" fill="{c["ink"]}"/>' for x,y in ENDS)
    return s
def svg(inner,size=None,label='Hozaifa mark'):
    wh=f' width="{size}" height="{size}"' if size else ''
    return f'<svg viewBox="0 0 600 600"{wh} role="img" aria-label="{label}">{inner}</svg>'
# standalone files
for p in 'dl':
    open(f'mark-{p}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">{full(p)}</svg>')
    open(f'mark-small-{p}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">{small(p)}</svg>')
    open(f'mark-tiny-{p}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">{small(p,False)}</svg>')
def grid():
    out=''
    for p,name in [('d','On night'),('l','On light')]:
        out+=f'<div class="tile">{svg(full(p))}<div class="lbl">{name}</div></div>'
    out+=f'''<div class="uses">
<div><div class="av">{svg(full("d"),120)}{svg(full("d"),64)}{svg(small("d"),40)}</div><div class="lbl">GitHub avatar at 120, 64 and 40 px (40 uses the small version)</div></div>
<div><div class="av">{svg(full("l"),120)}{svg(full("l"),64)}{svg(small("l"),40)}</div><div class="lbl">Avatar on light</div></div>
<div><div class="fav">{svg(full("d"),48)}{svg(small("d"),32)}{svg(small("d",False),16)}</div><div class="fav" style="margin-top:10px">{svg(full("l"),48)}{svg(small("l"),32)}{svg(small("l",False),16)}</div><div class="lbl">Favicon at 48, 32 and 16 px, night and light</div></div>
</div>
<div class="uses">
<div class="lock d">{svg(full("d",False),52)}<div><b>Hozaifa Moustafa</b><span>Data · film · stories</span></div></div>
<div class="lock">{svg(full("l",False),52)}<div><b>Hozaifa Moustafa</b><span>Data · film · stories</span></div></div>
<div class="lbl">Next to your name</div>
</div>'''
    return out
def sm_row():
    return ''.join(f'<div><div class="tile">{svg(f)}</div><div class="lbl">{t}</div></div>' for f,t in [
      (full('d'),'Full mark: 48 px and up'),(small('d'),'Small: 32 px and the 40 px avatar'),(small('d',False),'Tiny: 16 px'),
      (full('l'),'Full mark on light'),(small('l'),'Small on light'),(small('l',False),'Tiny on light')])
html=open('tpl.html').read().replace('{{GRID}}',grid()).replace('{{SMALL}}',sm_row()).replace('{{BIG_D}}',svg(full('d'))).replace('{{SKETCH}}',open('sketch_inner.txt').read())
open('index.html','w').write(html)
