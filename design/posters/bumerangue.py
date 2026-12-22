"""Quem volta, ganha: a barber's comb shaped like a boomerang, caught by a strobe on its way back."""
from lib import *
rng=np.random.default_rng(2); s=start((.8,.9,.8),.5); s.cycles.max_bounces=12
# outline: two arms at an obtuse angle, teeth along the inside
A=math.radians(33); arm=2.35; sp=.62; tl=.72
def side(sgn):
    d=np.array([sgn*math.cos(A),-math.sin(A)]); n=np.array([-sgn*math.sin(A)*1.0*1,-math.cos(A)]); return d,n   # along the arm, and inwards
dR,nR=side(1); dL,nL=side(-1); apex=np.array([0,.95])
out=[]
def arc(c,r,a0,a1,k=12): return [tuple(c+r*np.array([math.cos(a),math.sin(a)])) for a in np.linspace(a0,a1,k)]
tip=lambda d,n:(apex+d*arm+n*(sp*.5))
outer=[tuple(apex+d*t) for d,t in((dL,arm),(dL,.35))]+[tuple(apex*0+np.array([0,.95-.035]))]+[tuple(apex+d*t) for d,t in((dR,.35),(dR,arm))]
def rounded(d,n,sgn):   # blunt round end of an arm
    c=tip(d,n); base=math.atan2(-n[1],-n[0]); return [tuple(c+sp*.5*(math.cos(q)*(-n)+math.sin(q)*d)) for q in np.linspace(0,math.pi,18)]
inner=[]
def teeth(d,n,flip):
    pts=[]; k=15; a0=.93; pit=(arm-.12-a0)/k
    for i in range(k):
        t0=a0+i*pit; w=pit*.56; L=tl*(1-.28*(i/k)**2); b=apex+n*sp
        pts+=[tuple(b+d*t0),tuple(b+d*(t0+w*.16)+n*(L-.05)),tuple(b+d*(t0+w*.5)+n*L),tuple(b+d*(t0+w*.84)+n*(L-.05)),tuple(b+d*(t0+w))]
    return pts if not flip else pts[::-1]
pts=[tuple(apex+dL*.3),(0,.87),tuple(apex+dR*.3)]+rounded(dR,nR,1)+teeth(dR,nR,True)+[tuple(apex+(nR+nL)/2*sp*1.18)]+teeth(dL,nL,False)+rounded(dL,nL,-1)[::-1]
def shell(alpha):
    m=mat('sh%d'%(alpha*100),(.8,.33,.05),.12,trans=.55,coat=.6,ior=1.5); t=m.node_tree; N=t.nodes.new; c=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=3; n.inputs['Distortion'].default_value=1.1
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.4; e[0].color=(.035,.01,.004,1); e[1].position=.6; e[1].color=(.95,.42,.07,1); k=e.new(.5); k.color=(.42,.12,.02,1)
    t.links.new(c.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],bsdf(m).inputs['Base Color'])
    if alpha<1: bsdf(m).inputs['Alpha'].default_value=alpha
    return m
def comb(loc,rot,sc,alpha):
    e=link(bpy.data.objects.new('e',None)); o=poly('comb',pts,.09,shell(alpha),.025); o.parent=e
    if alpha==1:
        gold=mat('gold',(.95,.83,.5),.3,.85); a=math.atan2(dR[1],dR[0])
        for t,d,n,r in(('QUEM VOLTA',dL,nL,-a),('GANHA',dR,nR,a)):
            p=apex+d*1.24+n*sp*.5; q=text(t,'Barlow',.5,gold,.008,.002,(p[0],p[1],.075),(0,0,r),space=1.04); q.parent=e
    e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3
# the loop: away to the upper right, round, and back to the hand
H=7
for i in range(H):
    u=i/(H-1); a=math.radians(-62+236*u); x=.22+1.6*math.cos(a); z=1.72+1.32*math.sin(a); sc=.17+.2*u**1.2; dep=.55-.4*u
    comb((x,-dep,z),(math.pi/2,-u*math.radians(500)+.5,0),sc,.2+.55*u)
comb((-.04,-1.5,-1.18),(math.radians(84),math.radians(-9),math.radians(4)),.93,1)
w=mat('wall',(.10,.185,.08),.75); noise_bump(w,26,.25,8,.01); mesh('wall',[(-9,.5,-9),(9,.5,-9),(9,.5,9),(-9,.5,9)],[(0,1,2,3)],w)
area((-3.6,-5.2,5.2),(0,0,.2),.35,620,(1,.95,.86)); area((4,-4,-1),(0,0,0),3,110,(.85,.95,1)); area((0,-1.0,-6),(0,-1.2,-1),3,90,(1,.8,.5))
camera((0,-11.5,.35),(0,0,.18),85); s.view_settings.look='AgX - Medium High Contrast'; render()
