"""The receipt printer that the price list comes out of (Servicos section). Transparent 1800x1000; the page draws the
paper from the slot down, and the heading and the print button on the front."""
from lib import *
s=start((1,1,1),.5); s.render.resolution_x=1800; s.render.resolution_y=1000; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
# 1 unit = 200 px: x -4.5..4.5, z -2.5..2.5. The slot is at z = SL.
SL=-1.12
body=mat('body',(.024,.05,.019),.34,coat=.35); noise_bump(body,160,.05,3,.004); dark=mat('dk',(.012,.013,.012),.38); pit=mat('pit',(.002,.002,.002),.9); steel=mat('st',(.72,.74,.73),.22,1); paper=mat('pp',(.9,.9,.88),.75); core=mat('co',(.42,.3,.18),.8); btn=mat('bt',(.75,.77,.72),.35,coat=.4); brass=mat('br',(.83,.56,.2),.2,1)
up=(math.pi/2,0,0)
def rr(w,h,r,n=12):       # rounded rectangle outline
    o=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        o+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return o
def slab(w,h,r,d,z,y,m,bev,holes=(),x=0): o=poly('s',rr(w,h,r),d,m,bev,holes); o.rotation_euler=up; o.location=(x,y,z); return o
# the paper roll in its cradle behind the lid
R=1.02; c=lathe('roll',[(.02,-3.72),(R-.03,-3.72),(R,-3.69),(R,3.69),(R-.03,3.72),(.02,3.72)],paper,160,(0,.75,1.28),(0,math.pi/2,0),.01)
for i in range(16): lathe('lay',[(R-.03-.045*i,-3.73),(R-.036-.045*i,-3.73)],core,96,(0,.75,1.28),(0,math.pi/2,0),0)
for x in(-3.98,3.98): lathe('cap',[(.02,-.13),(1.1,-.13),(1.14,-.09),(1.14,.09),(1.1,.13),(.02,.13)],dark,128,(x,.75,1.28),(0,math.pi/2,0),.02)
# body, lid seam, front
slab(8.56,3.5,.42,1.1,-.5,.35,body,.12)
slab(8.05,1.9,.2,.05,.12,-.32,body,.03)
q=rr(7.86,1.71,.13); q=[((q[-1][0]+q[0][0])/2,0)]+q+[((q[-1][0]+q[0][0])/2,0)]; tube('trim',[(x,-.385,z+.12) for x,z in q],.014,brass)
# the mouth: a dark recess, the slot in it and the serrated tear bar above
slab(8.05,.62,.12,.06,SL-.02,-.3,dark,.03); box('pit',(7.75,.06,.13),(0,-.36,SL+.0),pit,0)
W=7.7; N=64; q=[(-W/2,.2),(-W/2,0)]
for i in range(N): q+=[(-W/2+(i+.5)*W/N,-.085),(-W/2+(i+1)*W/N,0)]
q+=[(W/2,.2)]; o=poly('bar',q,.03,steel,.006); o.rotation_euler=(math.pi/2-.25,0,0); o.location=(0,-.42,SL+.1)
for x in(-3.6,3.6): lathe('scr',[(.02,-.02),(.055,-.02),(.055,.01),(.04,.025),(.02,.025)],steel,48,(x,-.46,SL+.24),up,.004)
# the print button and a status light
for x in(-3.42,):
    lathe('ring',[(.27,-.03),(.36,-.03),(.36,.02),(.34,.04),(.29,.04),(.27,.02)],dark,96,(x,-.36,.12),up,.008); lathe('btn',[(.02,-.03),(.275,-.03),(.275,.045),(.25,.07),(.02,.075)],btn,96,(x,-.36,.12),up,.012)
lathe('led',[(.02,-.02),(.05,-.02),(.05,.02),(.02,.035)],mat('led',(.25,1,.2),.3,emit=2.2),48,(-3.42,-.36,-.42),up,.004)
area((-5,-7,7),(0,0,0),3,1250,(1,.98,.95)); area((6,-5,1),(0,0,-1),1.5,300,sy=5); area((0,-7,-3.4),(0,0,-1.4),9,200,sy=.8); area((0,-3,6),(0,0,1),8,260,sy=1)
c=camera((0,-40,2.2),(0,0,0),50); c.data.type='ORTHO'; c.data.ortho_scale=9; s.view_settings.look='AgX - Medium High Contrast'; render()
