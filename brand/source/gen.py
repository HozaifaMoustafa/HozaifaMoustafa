import math, json, sys
S=0.88; A=math.radians(-35.2); TX,TY=59,494
def G(x,y):
    X,Y=x*S,y*S
    return (TX+X*math.cos(A)-Y*math.sin(A), TY+X*math.sin(A)+Y*math.cos(A))
def ys(x): return 16*math.sin(2*math.pi*(x-295)/600)          # shaft centreline (local), same "~" bend as the sketch
def dys(x): return 16*2*math.pi/600*math.cos(2*math.pi*(x-295)/600)
def norm(x):
    d=dys(x); l=math.hypot(1,d); return (-d/l, 1/l)            # local normal pointing to +y (lower / trailing side)
def off(x,w):
    nx,ny=norm(x); return (x+nx*w, ys(x)+ny*w)
STEMS=[((201,180),(209,458)),((401,168),(409,446))]
def stem_x(stem,y):
    (x1,y1),(x2,y2)=stem; return x1+(x2-x1)*(y-y1)/(y2-y1)
def hit(stem):   # local x where the shaft crosses a stem
    lo,hi=0,600
    f=lambda x: (lambda p: p[0]-stem_x(stem,p[1]))(G(x,ys(x)))
    for _ in range(60):
        m=(lo+hi)/2
        if f(lo)*f(m)<=0: hi=m
        else: lo=m
    return (lo+hi)/2
XL,XR=hit(STEMS[0]),hit(STEMS[1])
Q0,V0,TIP=55,120,588          # quill end, vane start, tip (local x)
# ---- vane: lopsided, narrow leading edge (-y), wider trailing edge (+y), sharp tip, 2 splits on trailing edge
def prof(t,peak,pk):          # smooth width profile 0..1
    if t<pk: return peak*math.sin(math.pi/2*t/pk)**0.8
    u=(t-pk)/(1-pk); return peak*(1-u**1.7)**0.9
N=90; up=[]; lo=[]
for i in range(N+1):
    t=i/N; x=V0+(TIP-V0)*t
    up.append(off(x,-prof(t,38,0.38)))
    lo.append(off(x, prof(t,62,0.45)))
up[0]=lo[0]=(V0,ys(V0)); up[-1]=lo[-1]=(TIP,ys(TIP))
def split(pts,t0,depth,back):
    # cut a V into the trailing edge, angled back toward the quill like a parted barb
    i=int(t0*N); x,y=pts[i]; sx,sy=V0+(TIP-V0)*t0, ys(V0+(TIP-V0)*t0)
    ix,iy=x+(sx-x)*depth-back, y+(sy-y)*depth
    return i,(ix,iy)
cuts=[split(lo,0.48,0.55,30),split(lo,0.68,0.5,24)]
lo2=[];skip=set()
for ci,_ in cuts: skip|={ci+1,ci+2}
for i,p in enumerate(lo):
    if i in skip: continue
    lo2.append(p)
    for ci,(ix,iy) in cuts:
        if i==ci: lo2.append((ix,iy))
path_pts=up+list(reversed(lo2))
gl=[G(*p) for p in path_pts]
VANE='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in gl)+'Z'
# ---- shaft: one continuous tapered stroke, quill -> crossbar -> tip
def w_at(x):                  # global width
    if x<XL: return 7+9*((x-Q0)/(XL-Q0))**1.3        # 7 at quill end, 16 at left stem
    if x<=XR: return 16
    return 16*max(0,(TIP-6-x)/(TIP-6-XR))**0.85      # taper to a point
xs=[Q0+(TIP-6-Q0)*i/200 for i in range(201)]
L=[];R=[]
for x in xs:
    w=w_at(x)/S/2; L.append(G(*off(x,-w))); R.append(G(*off(x,w)))
qx,qy=G(Q0,ys(Q0)); r=w_at(Q0)/2
SHAFT='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in L)+' L'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in reversed(R))+'Z'
CROSS='M'+' L'.join(f'{G(x,ys(x))[0]:.1f},{G(x,ys(x))[1]:.1f}' for x in [XL+(XR-XL)*i/40 for i in range(41)])
NL,NR=G(XL,ys(XL)),G(XR,ys(XR))
TIPG=G(TIP,ys(TIP))
json.dump(dict(TIP=TIPG,VANE=VANE,SHAFT=SHAFT,CROSS=CROSS,Q=[qx,qy,r],NL=NL,NR=NR),open(sys.argv[1],'w'))
print(NL,NR)
