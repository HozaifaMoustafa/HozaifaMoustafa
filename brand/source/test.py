import json
g=json.load(open('geo.json'))
BG={'d':'#13162e','l':'#f4efe2'}; INK={'d':'#f4efe2','l':'#13162e'}; DUST={'d':'#5c5f8f','l':'#b9b4c9'}; ACC={'d':'#f7a989','l':'#d9694a'}
COL={'star':{'name':'Starlight (current)','d':('#f4efe2',.30),'l':('#13162e',.17)},
     'red':{'name':'Red','d':('#e0574b',.62),'l':('#c9443a',.42)},
     'blue':{'name':'Blue','d':('#4f86e0',.62),'l':('#2f62b8',.40)}}
STARS={'none':'No star','node':'Star on the top-right point','tip':'Star at the feather tip'}
STEMS='M201,180 L209,458 M401,168 L409,446'
ENDS=[(201,180),(209,458),(401,168),(409,446)]
def star4(x,y,r,f): return f'<path d="M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z" fill="{f}"/>'
def full(c,st,p,bg=True):
    fc,fo=COL[c][p]; q=g['Q']
    s=f'<rect width="600" height="600" fill="{BG[p]}"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{DUST[p]}"/>' for x,y,r in [(90,180,4),(545,330,4),(320,550,4),(520,530,3)]) if bg else ''
    s+=f'<path d="{g["VANE"]}" fill="{fc}" fill-opacity="{fo}"/><path d="{g["SHAFT"]}" fill="{INK[p]}"/><circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{q[2]:.1f}" fill="{INK[p]}"/>'
    s+=f'<path d="{STEMS}" stroke="{INK[p]}" stroke-width="16" stroke-linecap="round" fill="none"/>'
    pts=ENDS+[tuple(g['NL']),tuple(g['NR'])]
    if st=='node': pts=[pt for pt in pts if pt!=(401,168)]
    s+=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="{INK[p]}"/>' for x,y in pts)
    if st=='node': s+=f'<circle cx="401" cy="168" r="60" fill="none" stroke="{ACC[p]}" stroke-width="6" opacity=".55"/><circle cx="401" cy="168" r="30" fill="{BG[p]}"/>'+star4(401,168,48,ACC[p])
    if st=='tip':
        x,y=g['TIP']; s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{BG[p]}" opacity=".9"/>'+star4(round(x,1),round(y,1),34,ACC[p])
    return s
def small(c,st,p,feather=True):
    fc,fo=COL[c][p]
    s=f'<rect width="600" height="600" fill="{BG[p]}"/>'+(f'<path d="{g["VANE"]}" fill="{fc}" fill-opacity="{min(.85,fo*1.3)}"/>' if feather else '')
    s+=f'<path d="{STEMS}" stroke="{INK[p]}" stroke-width="58" stroke-linecap="round" fill="none"/><path d="{g["CROSS"]}" stroke="{INK[p]}" stroke-width="50" stroke-linecap="round" fill="none"/>'
    ends=ENDS if st!='node' else [e for e in ENDS if e!=(401,168)]
    s+=''.join(f'<circle cx="{x}" cy="{y}" r="50" fill="{INK[p]}"/>' for x,y in ends)
    if st=='node': s+=f'<circle cx="401" cy="168" r="66" fill="{BG[p]}"/>'+star4(401,168,92,ACC[p])
    if st=='tip':
        x,y=g['TIP']; s+=star4(round(x,1),round(y,1),70,ACC[p])
    return s
def svg(inner,size=None):
    wh=f' width="{size}" height="{size}"' if size else ''
    return f'<svg viewBox="0 0 600 600"{wh} role="img" aria-label="mark">{inner}</svg>'
def matrix(p):
    h='<div class="mx"><div></div>'+''.join(f'<div class="ch">{STARS[s]}</div>' for s in STARS)
    for c in COL:
        h+=f'<div class="rh">{COL[c]["name"]}</div>'+''.join(f'<div class="t">{svg(full(c,s,p))}</div>' for s in STARS)
    return h+'</div>'
rows=''
for c in COL:
    for s in STARS:
        rows+=f'''<div class="row"><div class="rn"><b>{COL[c]["name"]}</b><span>{STARS[s]}</span></div>
<div class="av">{svg(full(c,s,"d"),96)}{svg(full(c,s,"d"),64)}{svg(small(c,s,"d"),40)}{svg(full(c,s,"l"),64)}</div>
<div class="fav">{svg(full(c,s,"d"),48)}{svg(small(c,s,"d"),32)}{svg(small(c,s,"d",False),16)}</div>
<div class="lock d">{svg(full(c,s,"d",False),48)}<div><b>Hozaifa Moustafa</b><span>Data · film · stories</span></div></div>
<div class="lock">{svg(full(c,s,"l",False),48)}<div><b>Hozaifa Moustafa</b><span>Data · film · stories</span></div></div></div>'''
open('test.html','w').write(open('test_tpl.html').read().replace('{{MD}}',matrix('d')).replace('{{ML}}',matrix('l')).replace('{{ROWS}}',rows))
