"""Onde os sapos viram principes: the shop's black bandana cape, where the paisleys are tadpoles on their way to a crown."""
import numpy as np, math, sys, os, subprocess, base64
from PIL import Image
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); FONTS=os.environ.get('FONTS',HERE+'/fonts'); out=os.path.abspath(sys.argv[1]); rng=np.random.default_rng(9)
B='#000'; W='#fff'; o=[]
def P(d,f=W,s=None,w=0): return f'<path d="{d}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if s else '')+'/>'
def C(x,y,r,f=W,s=None,w=0): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}"' if s else '')+'/>'
def spine(t,curl): return np.array([-1.0*t+.0*t, 0*t]).T if curl==0 else np.column_stack([-1.05*t+.42*t**3.2, curl*(.62*t**2.1)])
def outline(curl,k,tail=1):
    """tadpole: round head at the origin, tail curling away; k scales its thickness"""
    t=np.linspace(0,tail,46); s=spine(t,curl); d=np.gradient(s,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.column_stack([-d[:,1],d[:,0]])
    w=k*.30*np.where(t<.16,np.sqrt(np.clip(1-((t-.16)/.30)**2,0,1)),(1-(t-.16)/.84)**1.25*.93+.07*(1-t)); a=s+n*w[:,None]; b=s-n*w[:,None]
    h=[(s[0][0]+w[0]*.95*math.cos(q),s[0][1]+w[0]*math.sin(q)) for q in np.linspace(-math.pi/2,math.pi/2,14)]
    return np.vstack([h,a[::1] if a[0][1]>0 else b,(b if a[0][1]>0 else a)[::-1]]),s,n,w
pd=lambda p,S:'M'+'L'.join(f'{x*S:.1f} {y*S:.1f}' for x,y in p)+'Z'
def leg(p,S,w): return P('M'+'L'.join(f'{x*S:.1f} {y*S:.1f}' for x,y in p),'none',W,w)
def toes(x,y,a,S,r=.05,l=.13): return ''.join(leg([(x,y),(x+l*math.cos(a+q),y+l*math.sin(a+q))],S,S*.028)+C((x+l*math.cos(a+q))*S,(y+l*math.sin(a+q))*S,r*S*.55) for q in(-.6,0,.6))
def tadpole(x,y,ang,S,curl=1,stage=0,plain=False):
    g=[]; tail=[1,1,.62][stage]
    if stage>=1:
        for s in(-1,1): g+=[leg([(-.34,s*.16),(-.5,s*.42),(-.3,s*.5)],S,S*.075),toes(-.3,s*.5,s*.5,S)]
    if stage>=2:
        for s in(-1,1): g+=[leg([(-.02,s*.2),(.1,s*.42),(.26,s*.36)],S,S*.065),toes(.26,s*.36,-s*.1,S)]
    a,sp,n,w=outline(curl,1,tail); g.append(P(pd(a,S)))
    if not plain:
        b=outline(curl,.78,tail*.9)[0]; g.append(P(pd(b,S),'none',B,S*.022)); c=outline(curl,.42,tail*.62)[0]; c=c+[-.05,0]; g.append(P(pd(c,S),B)); e=outline(curl,.2,tail*.4)[0]+[-.08,0]; g.append(P(pd(e,S)))
        for i in range(24,42,4): g.append(C(sp[i][0]*S,sp[i][1]*S,w[i]*S*.42,B))
        for s in(-1,1): g+=[C(.13*S,s*.15*S,.062*S,W,B,S*.02),C(.145*S,s*.155*S,.026*S,B)]
        # scalloped dots that follow the back, like on a paisley
        q=outline(curl,1.42,tail*.86)[0][16:-3:5]; g+=[C(u*S,v*S,.021*S) for u,v in q]
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'+''.join(g)+'</g>'
def frog(x,y,S):
    g=[]
    for s in(-1,1):
        hind=[(s*.42,.62),(s*1.18,.18),(s*.72,.98),(s*1.22,1.16)]; fore=[(s*.55,-.2),(s*1.02,.02),(s*.98,-.5)]
        for p,w in((hind,.3),(fore,.21)): g+=[leg(p,S,S*w),P('M'+'L'.join(f'{a*S:.1f} {b*S:.1f}' for a,b in p),'none',B,S*.035).replace('/>',' stroke-dasharray="1 13"/>')]
        for p,a0 in(((s*1.22,1.16),.25 if s>0 else math.pi-.25),((s*.98,-.5),-math.pi/2+s*.25)):
            for q in(-.62,-.2,.2,.62): u,v=p[0]+.34*math.cos(a0+q),p[1]+.34*math.sin(a0+q); g+=[leg([p,(u,v)],S,S*.075),C(u*S,v*S,S*.07)]
    body='M0 {0}C{1} {0} {2} {3} {4} {5}C{6} {7} {8} {9} 0 {9}C-{8} {9} -{6} {7} -{4} {5}C-{2} {3} -{1} {0} 0 {0}Z'
    f=lambda k:body.format(*[round(v*S*k,1) for v in(-.98,.5,.7,-.72,.72,-.3,.8,.3,.52,.98)]); g.append(P(f(1),W,B,S*.03))
    for s in(-1,1): g+=[C(s*.47*S,-.74*S,.23*S,W,B,S*.03),C(s*.49*S,-.76*S,.12*S,B),C(s*.52*S,-.8*S,.04*S)]
    g+=[P(f(.84),'none',B,S*.03),P(f'M{-.36*S} {-.34*S}Q0 {-.06*S} {.36*S} {-.34*S}','none',B,S*.05)]
    for r in range(5):      # spots on the back
        for c in range(5-abs(r-2)): g.append(C((c-(4-abs(r-2))/2)*.24*S,(-.02+r*.18)*S,(.055 if (r+c)%2 else .034)*S,B))
    cr=[(-.46,-1.02),(-.58,-1.62),(-.27,-1.34),(0,-1.76),(.27,-1.34),(.58,-1.62),(.46,-1.02)]; g.append(P(pd(np.array(cr),S),W,B,S*.04)); g+=[C(a*S,b*S-S*.05,S*.085) for a,b in(cr[1],cr[3],cr[5])]
    g.append(P(f'M{-.4*S} {-1.14*S}Q0 {-1.06*S} {.4*S} {-1.14*S}','none',B,S*.05)); g+=[P(f'M{a*S} {-1.32*S}l{.05*S} {.07*S}l{-.05*S} {.07*S}l{-.05*S} {-.07*S}z',B) for a in(-.3,0,.3)]
    return f'<g transform="translate({x} {y})">'+''.join(g)+'</g>'
# border: a hem line and a row of frogspawn
for i,(q,w) in enumerate(((26,5),(78,3))): o.append(f'<rect x="{q}" y="{q}" width="{960-2*q}" height="{1200-2*q}" fill="none" stroke="#fff" stroke-width="{w}"/>')
def eggs(x0,y0,x1,y1,n):
    for i in range(n): t=i/(n-1); x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; o.extend([C(x,y,15.5,'none',W,3.4),C(x+rng.uniform(-3,3),y+rng.uniform(-3,3),6.2)])
eggs(52,52,908,52,23); eggs(52,1148,908,1148,23); eggs(52,90.9,52,1109,27); eggs(908,90.9,908,1109,27)
# medallion, from the outside in: spawn, tadpoles, back legs, front legs, prince
cx,cy=480,606
o+= [C(cx,cy,366,'none',W,3),C(cx,cy,224,'none',W,3)]
for i in range(60): a=i/60*2*math.pi; o.append(C(cx+354*math.cos(a),cy+354*math.sin(a),4))
n=13
for i in range(n):      # one lap, one life: the stage grows as you go round
    a=i/n*2*math.pi-math.pi/2+.12; st=0 if i<5 else 1 if i<9 else 2; r=296; o.append(tadpole(cx+r*math.cos(a),cy+r*math.sin(a),math.degrees(a)+90+8,[116,122,128][st],-1,st))
for i in range(44): a=i/44*2*math.pi; o.append(P(f'M{cx+224*math.cos(a-.05):.1f} {cy+224*math.sin(a-.05):.1f}Q{cx+202*math.cos(a):.1f} {cy+202*math.sin(a):.1f} {cx+224*math.cos(a+.05):.1f} {cy+224*math.sin(a+.05):.1f}'))
o.append(frog(cx,cy+28,102))
# corners
for sx,sy in((-1,-1),(1,-1),(-1,1),(1,1)):
    o.append(f'<g transform="translate({480+sx*352} {606+sy*318}) scale({-sx} {-sy})">'+tadpole(0,0,-150,84,1,0)+'</g>')
f64=base64.b64encode(open(FONTS+'/Gotisch.ttf','rb').read()).decode()
tx=lambda t,y,s,w:f'<text x="480" y="{y}" font-family="G" font-size="{s}" fill="#fff" text-anchor="middle" textLength="{w}" lengthAdjust="spacingAndGlyphs">{t}</text>'
o+=[tx('Onde os sapos',204,150,740),tx('viram príncipes',1092,146,760)]
html=f'<style>@font-face{{font-family:G;src:url(data:font/ttf;base64,{f64})}}body{{margin:0;background:#000}}</style><svg width="960" height="1200" viewBox="0 0 960 1200">{"".join(o)}</svg>'
open('/tmp/bandana.html','w').write(html)
subprocess.run(['node','-e','const{chromium}=require("playwright");(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:960,height:1200},deviceScaleFactor:2});await p.goto("file:///tmp/bandana.html");await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:"/tmp/bandana.png"});await b.close()})()'],check=True)
# ---- cloth ----
I=np.asarray(Image.open('/tmp/bandana.png').convert('L')).astype(float)/255; H,Wd=I.shape; Y,X=np.mgrid[0:H,0:Wd].astype(float)
def N(s,sy=None): n=nd.gaussian_filter(rng.standard_normal((H//4,Wd//4)),(s/4 if sy is None else sy/4,s/4)); n=nd.zoom(n,4,order=1)[:H,:Wd]; return (n-n.mean())/n.std()
h=np.zeros((H,Wd))     # height of the cloth: creases from being folded, soft waves
for c,ax in((Wd*.335,0),(Wd*.668,0),(H*.232,1),(H*.572,1),(H*.822,1)):
    q=(X if ax==0 else Y)-c-6*np.sin((Y if ax==0 else X)/310); h+=(9*np.exp(-np.abs(q)/16)-7*np.exp(-(q/90)**2))*(1 if c not in(Wd*.668,H*.572) else -1)
h+=N(230)*16+N(90)*3.2; gy,gx=np.gradient(nd.gaussian_filter(h,2))
I=nd.map_coordinates(I,[Y+gy*22+N(26)*1.1,X+gx*22+N(26)*1.1],order=1,mode='constant')
ink=np.clip((nd.gaussian_filter(I,1.7)+N(5)*.035-.42)/.16,0,1)                       # ink bleeds a little into the cotton
warp=.5+.5*np.sin(X*math.pi/2.5+N(40)*.6); weft=.5+.5*np.sin(Y*math.pi/2.5+N(40)*.6); chk=((np.floor(X/2.5)+np.floor(Y/2.5))%2); weave=np.where(chk>0,warp,weft)
ink*=np.clip(.86+.1*weave+N(60)*.035,0,1)
base=np.array([25,27,26.])+(weave*13-5)[...,None]; white=np.array([226,222,208.])+(weave*20-12)[...,None]
R=base*(1-ink[...,None])+white*ink[...,None]
light=1+np.clip(-(gx*.75+gy*.9)*1.5,-.5,.55); R=R*light[...,None]+np.clip(light-1,0,1)[...,None]*13
R*=(1.04-.2*(((X/Wd)-.35)**2+((Y/H)-.3)**2))[...,None]
Image.fromarray(R.clip(0,255).astype(np.uint8)).resize((960,1200),Image.LANCZOS).save(out)
