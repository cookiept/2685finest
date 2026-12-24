"""Quem volta, ganha: the shaving mug as the winner's cup, lather over the rim and the brush still in it."""
from lib import *
from scipy import ndimage as nd
s=start((.95,.97,1),.5); rng=np.random.default_rng(8)
gold=mat('gold',(.86,.55,.17),.17,1); blk=mat('blk',(.012,.013,.012),.16,coat=.5); lath=mat('lath',(.84,.85,.83),.6,sss=.12); noise_bump(lath,16,.5,8,.05)
# tiled wall and shelf
tile=mat('tile',(.8,.82,.8),.1,coat=.4); grout=mat('gr',(.035,.05,.035),.9); mesh('w',[(-9,1.6,-9),(9,1.6,-9),(9,1.6,9),(-9,1.6,9)],[(0,1,2,3)],grout)
for j in range(-5,9):
    for i in range(-5,6): box('t',(1.24,.12,.6),(i*1.28+(.64 if j%2 else 0),1.6,j*.64+.02),tile,.035,(rng.normal(0,.006),0,rng.normal(0,.006)))
box('shelf',(14,4.6,.3),(0,0,-2.55),mat('sh',(.045,.1,.036),.35,coat=.3),.03)
# plinth with the words in gold
box('p0',(3.5,1.7,.2),(0,0,-2.3),blk,.04); box('p1',(3.2,1.45,1.72),(0,0,-1.36),blk,.05); box('p2',(2.5,1.4,.16),(0,0,-.44),blk,.04)
text('QUEM VOLTA,','Antonio',.62,gold,.02,.006,(0,-.735,-.93),(math.pi/2,0,0),space=1.03); text('GANHA','Antonio',1.06,gold,.025,.007,(0,-.735,-1.62),(math.pi/2,0,0),space=1.06)
# cup
prof=[(.02,-.36),(.72,-.36),(.76,-.3),(.7,-.22),(.36,-.12),(.2,.04),(.17,.2),(.26,.27),(.26,.35),(.17,.42),(.3,.56),(.78,.78),(1.06,1.12),(1.17,1.56),(1.2,2.02),(1.27,2.1),(1.27,2.18),(1.19,2.18),(1.13,2.0),(1.0,1.5),(.02,1.4)]
def dense(p,k=8):          # round the outline
    p=np.array(p); t=np.arange(len(p)); u=np.linspace(0,len(p)-1,(len(p)-1)*k+1); q=np.column_stack([np.interp(u,t,p[:,i]) for i in(0,1)]); return [tuple(x) for x in nd.gaussian_filter1d(q,2.6,axis=0,mode='nearest')]
lathe('cup',dense(prof),gold,160,bev=0.001); 
for z in(1.02,1.86): lathe('ring',[(1.0+.0*z,z-.03),((1.04 if z<1.5 else 1.215),z-.03),((1.07 if z<1.5 else 1.235),z),((1.04 if z<1.5 else 1.215),z+.03),(1.0,z+.03)],gold,160,bev=.008)
for sg in(-1,1):
    t=np.linspace(0,1,60); K=np.array([(1.12,1.8),(1.5,2.12),(1.98,2.0),(2.0,1.45),(1.62,1.08),(1.2,.98),(.8,1.0),(.55,1.0)]); u=np.linspace(0,len(K)-1,90); q=nd.gaussian_filter1d(np.column_stack([np.interp(u,range(len(K)),K[:,i]) for i in(0,1)]),7,axis=0,mode='nearest')
    tube('h',[(sg*x,0,z) for x,z in q],.095,gold,1+.25*np.cos(np.linspace(0,2*np.pi,90)))
# lather: soft blobs melted together, one run down the front
mb=bpy.data.metaballs.new('m'); mb.resolution=.05; mb.render_resolution=.028; mb.threshold=.35; mb.materials.append(lath); link(bpy.data.objects.new('m',mb))
def blob(x,y,z,r): e=mb.elements.new(); e.co=(x,y,z); e.radius=r
for a in np.linspace(0,2*np.pi,15)[:-1]: blob(.95*math.cos(a),.95*math.sin(a),2.36+rng.uniform(-.03,.06),.5+rng.uniform(-.05,.07))
for a in np.linspace(.3,2*np.pi+.3,9)[:-1]: blob(.5*math.cos(a),.5*math.sin(a),2.5+rng.uniform(-.05,.1),.62)
blob(0,0,2.55,.8); blob(-.12,-.05,2.88,.55); blob(-.2,-.08,3.12,.34); blob(-.12,-.1,3.3,.2)
for (a,l,r) in((-2.2,.34,.17),(-1.88,.16,.2),(-1.25,.22,.16),(-.98,.44,.17),(-2.75,.2,.18)):      # runs over the rim, thin with a drop at the end
    for z in np.arange(2.24,2.24-l,-.05): blob(1.27*math.cos(a),1.27*math.sin(a),z,r)
    blob(1.27*math.cos(a),1.27*math.sin(a),2.24-l,r*1.25)
# brush, handle up
e=link(bpy.data.objects.new('e',None)); wood=mat('wood',(.075,.16,.055),.18,coat=.8)
b=[lathe('hd',dense([(.02,1.62),(.2,1.6),(.27,1.45),(.25,1.2),(.16,.98),(.15,.86),(.24,.7),(.27,.55),(.25,.46),(.02,.46)],10),wood,96,bev=.001),lathe('fe',[(.255,.36),(.275,.38),(.275,.5),(.255,.52)],gold,96,bev=.008)]
n=7000; r=np.sqrt(rng.uniform(0,1,n)); a=rng.uniform(0,6.283,n); t=np.linspace(0,1,5); R=r[:,None]*(.23+.2*np.sin(t*1.7)); P=np.stack([R*np.cos(a)[:,None],R*np.sin(a)[:,None],.4-t*(.95-.2*r[:,None]**2)],2)+rng.normal(0,.006,(n,1,3)); b.append(strands('br',P,.006,mat('hair',(.62,.52,.38),.5)))
for o in b: o.parent=e
e.location=(.52,-.1,2.86); e.rotation_euler=(.12,.62,0)
area((-4.5,-5,6),(0,0,1),3,900,(1,.98,.94)); area((5,-3,3),(0,0,1),2,260,(.93,1,.95),sy=5); area((-1,-7,1.5),(0,0,0),1.2,170,sy=6); area((0,-5,9),(0,0,0),3,110)
camera((.0,-13.5,2.6),(0,0,.8),79); s.view_settings.look='AgX - Medium High Contrast'; render()
