"""Hot Towel: the shop seen in a steamed-up mirror, the words wiped with a finger."""
import numpy as np, random, sys, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__))
R=os.environ.get('REPO',os.path.abspath(HERE+'/../..')); out=sys.argv[1]
random.seed(7); rng=np.random.default_rng(7)
W,H=960,1200; K=2
photo=Image.open(R+'/assets/images/gallery/interior.webp').convert('RGB').crop((430,0,1390,1200))
P=np.asarray(photo).astype(float)
P=P[:,::-1]                                   # it is a mirror
# finger strokes, on a 0..1 letter box
L={'H':[[(0,0),(.03,.5),(-.02,1)],[(.95,-.03),(.98,.5),(.93,1.03)],[(.02,.52),(.5,.47),(.95,.5)]],
 'O':[[(.55,0),(.1,.14),(-.02,.55),(.2,.95),(.6,1.0),(.98,.7),(.97,.3),(.7,.02),(.46,.01)]],
 'T':[[(-.05,.04),(.5,0),(1.08,.02)],[(.52,.02),(.5,.5),(.53,1.02)]],
 'W':[[(0,0),(.12,.55),(.27,1),(.42,.6),(.52,.3),(.64,.65),(.76,1),(.9,.5),(1.03,-.04)]],
 'E':[[(.95,0),(.4,.02),(.03,.03),(.0,.5),(.02,.98),(.5,1.0),(.98,.97)],[(.03,.49),(.4,.47),(.8,.48)]],
 'L':[[(0,-.02),(.03,.5),(.02,.98),(.5,1.0),(.95,.96)]]}
def curve(p):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,60,endpoint=False):
            a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
m=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(m); ends=[]
def write(ch,x,y,w,h,r):
    for s in L[ch]:
        c=curve(s)*[w,h]+[x,y]; f=rng.uniform(0,6)
        for i,(a,b) in enumerate(c):
            u=i/len(c); rr=r*(1+.1*np.sin(u*7+f)-.16*u)
            d.ellipse([(a-rr)*K,(b-rr)*K,(a+rr)*K,(b+rr)*K],fill=255)
        ends.append((c[-1][0],c[-1][1],r)); lo=c[c[:,1].argmax()]; ends.append((lo[0],lo[1],r))
for ch,x,y,w,h in [('H',120,150,190,350),('O',392,172,196,330),('T',668,146,200,352)]: write(ch,x,y,w,h,29)
for ch,x,y,w,h in [('T',84,660,128,262),('O',254,672,122,250),('W',420,656,190,268),('E',664,668,92,252),('L',806,654,84,266)]: write(ch,x,y,w,h,21)
# drips from where the finger stopped
beads=[]
for (x,y,r) in ends:
    for _ in range(rng.integers(0,3)):
        px=x+rng.uniform(-r*.7,r*.7); py=y+r*.5; n=rng.uniform(40,250)*(1 if rng.random()<.6 else 1.5); w=rng.uniform(2.5,5); yy=py
        while yy<min(py+n,H+20):
            px+=rng.normal(0,.35); ww=w*(1+.25*np.sin(yy/17)); d.ellipse([(px-ww)*K,(yy-ww)*K,(px+ww)*K,(yy+ww)*K],fill=255); yy+=1.5
        beads.append((px,yy,w*1.9))
for x,y,r in beads: d.ellipse([(x-r)*K,(y-r*1.25)*K,(x+r)*K,(y+r*1.25)*K],fill=255)
M=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(float)/255
# condensation: tiny droplets, uneven thickness
def noise(s): n=nd.gaussian_filter(rng.standard_normal((H,W)),s); return (n-n.mean())/n.std()
thick=np.clip(.66+.05*noise(90)+.03*noise(22),0,.86)
blur=np.dstack([nd.gaussian_filter(P[...,i],20) for i in range(3)])
haze=np.array([214,222,214.])
fog=blur*(1-thick[...,None])+haze*thick[...,None]
grain=np.clip(noise(.6),-2.2,2.2)*4+np.clip(noise(2.6)-1.1,0,2)*9; fog+=grain[...,None]
# bigger beads caught in the fog
hh=np.zeros((H,W))
for _ in range(900):
    x,y,r=rng.uniform(0,W),rng.uniform(0,H),rng.gamma(2,.9)+.8; a,b=int(x),int(y); q=int(r+2)
    ys,xs=np.mgrid[max(0,b-q):min(H,b+q+1),max(0,a-q):min(W,a+q+1)]; hh[ys,xs]=np.maximum(hh[ys,xs],np.sqrt(np.clip(1-((xs-x)**2+(ys-y)**2)/r**2,0,1))*r)
wet=nd.gaussian_filter(M,1.0)*4+hh*.8+nd.gaussian_filter(M*rng.random((H,W)),2.2)*3
gy,gx=np.gradient(wet)
Y,X=np.mgrid[0:H,0:W].astype(float)
S=np.dstack([nd.map_coordinates(P[...,i],[Y-gy*9,X-gx*9],order=1,mode='nearest') for i in range(3)])
S=S*.8+4*(1-S/255)
A=np.clip(M+np.clip(hh/2,0,1)*.75,0,1)[...,None]
I=fog*(1-A)+S*A
rim=nd.gaussian_filter(M,5)-M; I+=np.clip(rim,0,1)[...,None]*18                      # water pushed to the edge of the stroke
I+=np.clip(-gy*1.0-gx*.5,-1.4,1.4)[...,None]*20
sm=nd.gaussian_filter(rng.random((H,W)),(1,9)); sm=(sm-sm.mean())/sm.std(); I+=(sm*M*2)[...,None]    # finger smear
v=1-.28*(((X-W/2)/W)**2+((Y-H/2)/H)**2)*2; I*=v[...,None]
Image.fromarray(I.clip(0,255).astype(np.uint8)).save(out)
