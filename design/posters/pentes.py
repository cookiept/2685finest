"""5,0: clipper guards number 5 and 0 on the shop's green turf counter, the comma is a lock of hair."""
from lib import *
rng=np.random.default_rng(3); s=start((.75,.85,1),.45)
def guard(n,x,y,rot,col):
    pl=mat('pl'+n,col,.32,coat=.3); noise_bump(pl,220,.05); wh=mat('w'+n,(.93,.92,.86),.5)
    e=bpy.data.objects.new('g'+n,None); link(e); ps=[]
    def rr(w,h,r,cx=0,cy=0):
        q=[]
        for a,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for t in np.linspace(0,math.pi/2,9): q.append((cx+sx*(w/2-r)+r*math.cos(t+a*math.pi/2),cy+sy*(h/2-r)+r*math.sin(t+a*math.pi/2)))
        return q
    ps.append(poly('body',rr(1.78,1.7,.16,0,.62),.34,pl,.05))
    ps.append(poly('lip',rr(1.9,.2,.09,0,1.46),.5,pl,.05))
    ps.append(poly('ramp',rr(1.8,.34,.1,0,-.3),.5,pl,.06))
    tt=np.linspace(0,1,16)     # teeth: flat blades that rise and taper to a rounded tip
    top=[(-.36-1.25*t,.25*(1-t**1.7)+.05) for t in tt]; bot=[(-.36-1.25*t,-.25+.24*t**2) for t in tt]
    for i in range(14):
        o=poly('tooth',top+bot[::-1],.052,pl,.014); o.rotation_euler=(math.pi/2,0,math.pi/2); o.location=(-.84+i*.1292,0,0); ps.append(o)
    ps.append(text(n,'Antonio',2.02,wh,.05,.014,(0,.7,.24)))
    for o in ps: o.parent=e
    e.location=(x,y,.42); e.rotation_euler=(math.radians(-3),0,rot); return e
guard('5',-1.17,.34,math.radians(4),(.012,.014,.013)); guard('0',1.19,.18,math.radians(-5),(.012,.014,.013))
# turf
n=150000 if PCT>50 else 70000
root=np.column_stack([rng.uniform(-3,3,n),rng.uniform(-3.6,3.6,n),np.zeros(n)]); a=rng.uniform(0,6.28,n); L=rng.uniform(.2,.34,n); lean=rng.uniform(.03,.17,n)
k=5; t=np.linspace(0,1,k); P=np.zeros((n,k,3)); P[:,:,0]=root[:,None,0]+np.cos(a)[:,None]*lean[:,None]*t**2; P[:,:,1]=root[:,None,1]+np.sin(a)[:,None]*lean[:,None]*t**2; P[:,:,2]=L[:,None]*t
g1=mat('g1',(.05,.19,.045),.45); g2=mat('g2',(.09,.27,.06),.45); strands('t1',P[::2],.011,g1); strands('t2',P[1::2],.011,g2)
mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],mat('f',(.015,.05,.015),.9))
# the comma: a dark lock, thick at the head, curling to a point
hair=mat('hair',(.02,.011,.007),.28); blond=mat('blond',(.62,.42,.17),.32); u=np.linspace(0,1,30); m=5200; C=np.column_stack([.02+.2*np.sin(u*2.7)-.42*u**2,-1.2-1.15*u,.62+.05*np.sin(u*3)])
wd=.31*np.clip(np.sin(np.clip(u*1.2+.16,0,1)*math.pi),0,1)**.7*(1-u*.8)+.004
th=rng.uniform(0,6.28,m); rr_=np.sqrt(rng.random(m)); ph=rng.uniform(0,6.28,m); Q=np.zeros((m,30,3)); wob=.012*np.sin(u[None]*9+ph[:,None])
Q[:,:,0]=C[None,:,0]+rr_[:,None]*np.cos(th)[:,None]*wd+wob; Q[:,:,1]=C[None,:,1]+rng.normal(0,.03,m)[:,None]; Q[:,:,2]=C[None,:,2]+rr_[:,None]*np.sin(th)[:,None]*wd*.8
strands('lock',Q,.0065,blond)
# clippings that fell around
m=520; c=np.column_stack([rng.uniform(-2.2,2.2,m),rng.uniform(-2.8,2.8,m),rng.uniform(.3,.36,m)]); a=rng.uniform(0,6.28,m); l=rng.uniform(.06,.24,m); b=rng.normal(0,2.2,m); v=np.linspace(-.5,.5,7); an=a[:,None]+b[:,None]*v
Q=np.zeros((m,7,3)); Q[:,:,0]=c[:,None,0]+np.cumsum(np.cos(an),1)*l[:,None]/7; Q[:,:,1]=c[:,None,1]+np.cumsum(np.sin(an),1)*l[:,None]/7; Q[:,:,2]=c[:,None,2]; strands('clip',Q[::2],.0055,hair); strands('clip2',Q[1::2],.0055,blond)
area((-4.6,3.6,4.6),(0,0,0),2.2,520,(1,.95,.88)); area((4,-1,4),(0,0,0),3,90,(.8,.9,1)); area((0,5,3),(0,0,.4),4,130,sy=.4)
camera((0,-1.1,8.6),(0,-.22,.2),62); s.view_settings.look='AgX - Medium High Contrast'; render()
