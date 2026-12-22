"""The clipper that the price list comes out of (Servicos section). Transparent 1800x1400; the page draws the paper
and crops the top of the body with the edge of the section."""
from lib import *
s=start((1,1,1),.55); s.render.resolution_x=1800; s.render.resolution_y=1400; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
# 1 unit = 200 px: x -4.5..4.5, z -2..5
body=mat('body',(.024,.05,.019),.3,coat=.4); chrome=mat('ch',(.74,.76,.75),.2,1); noise_bump(chrome,3,.03); dark=mat('dk',(.012,.013,.012),.4); brass=mat('br',(.83,.56,.2),.2,1); steel=mat('st',(.3,.31,.31),.3,1)
up=(math.pi/2,0,0)
def outline(h): return list(h)+[(-x,z) for x,z in h[::-1]]
def smooth(p,k=14,sg=9):
    from scipy import ndimage as nd
    p=np.array(p); u=np.linspace(0,len(p)-1,(len(p)-1)*k+1); return [tuple(x) for x in nd.gaussian_filter1d(np.column_stack([np.interp(u,range(len(p)),p[:,i]) for i in(0,1)]),sg,axis=0,mode='nearest')]
half=smooth([(3.98,-.62),(4.2,-.5),(4.16,0),(3.9,.7),(3.72,1.4),(3.66,2.2),(3.66,3.2),(3.66,6.5)])
o=poly('body',outline(half),.9,body,.2); o.rotation_euler=up; o.location=(0,.2,0)
tr=[(x-.34,z) for x,z in half if z>-.42]; t=tube('trim',[(x,-.462,z) for x,z in tr],.018,brass); t=tube('trim',[(-x,-.462,z) for x,z in tr],.018,brass); tube('trim',[(tr[0][0],-.462,tr[0][1]),(-tr[0][0],-.462,tr[0][1])],.018,brass)
# blades: a wide sloping plate with long teeth, and the cutter above it
N=34; W=7.92; p=W/N
def comb(z0,z1,zt,y,m,frac,tilt,dz=0):
    q=[(-W/2,z1),(-W/2,z0)]
    for i in range(N):
        c=-W/2+(i+.5)*p; h=p*frac/2; q+=[(c-h,z0),(c-h*.62,zt+.05),(c-h*.3,zt),(c+h*.3,zt),(c+h*.62,zt+.05),(c+h,z0)]
    q+=[(W/2,z0),(W/2,z1)]; o=poly('comb',q,.05,m,.014); o.rotation_euler=(math.pi/2+tilt,0,0); o.location=(0,y,dz); return o
comb(-1.2,-.5,-1.82,-.28,chrome,.62,-.2); comb(-1.12,-.62,-1.55,-.42,steel,.5,-.2)
box('clamp',(6.5,.12,.24),(0,-.52,-.78),chrome,.03,(-.2,0,0))
for x in(-2.4,2.4):
    c=lathe('screw',[(.02,-.05),(.16,-.05),(.17,.0),(.15,.05),(.02,.06)],steel,64,(x,-.62,-.78),(math.pi/2-.2,0,0),.008); box('slot',(.24,.03,.035),(x,-.685,-.79),dark,0,(-.2,.5,0))
# taper lever
q=smooth([(4.1,-.2),(4.38,.1),(4.36,.7),(4.2,1.25)],14,6); l=tube('lever',[(x,-.2,z) for x,z in q],.055,chrome); tube('tip',[(x,-.2,z) for x,z in q[-14:]],.1,dark)
area((-5,-7,7),(0,0,0),3,1300,(1,.98,.95)); area((6,-5,1),(0,0,-1),1.5,320,sy=5); area((0,-7,-3.4),(0,0,-1.4),9,260,sy=.8); area((0,-3,5),(0,0,0),8,240,sy=1)
c=camera((0,-40,1.5),(0,0,1.5),50); c.data.type='ORTHO'; c.data.ortho_scale=9; s.view_settings.look='AgX - Medium High Contrast'; render()
