"""Shaving foam seen from above, for the gallery. Tiles both ways. python3 espuma.py out.png [scale%] [samples]"""
from lib import *
from scipy import ndimage as nd
X,Y=1024,512; rng=np.random.default_rng(85); yy,xx=np.mgrid[:Y,:X].astype(np.float32)
def noise(sg,seed):       # smooth, periodic, -1..1
    r=np.random.default_rng(seed).normal(0,1,(Y,X)); r=nd.gaussian_filter(r,sg,mode='wrap'); return r/np.abs(r).max()
# the hand that spread it: everything is dragged a little by a slow swirl
dx,dy=noise(60,1)*46+noise(22,3)*9, noise(60,2)*30+noise(22,4)*9
wx,wy=(xx+dx)%X,(yy+dy)%Y
def puffs(n,r0,r1,flat,k):  # soft union of flattened balls
    acc=np.zeros((Y,X)); 
    for _ in range(n):
        cx,cy,r=rng.uniform(0,X),rng.uniform(0,Y),rng.uniform(r0,r1); ax=rng.uniform(1.0,1.9); th=rng.normal(0,.5)
        a=np.abs(wx-cx); a=np.where(a>X/2,a-X,a)*np.sign(wx-cx); b=np.abs(wy-cy); b=np.where(b>Y/2,b-Y,b)*np.sign(wy-cy)
        u=(a*math.cos(th)+b*math.sin(th))/ax; v=-a*math.sin(th)+b*math.cos(th); d=(u*u+v*v)/(r*r)
        acc+=np.exp(np.where(d<1.6,flat*r*np.sqrt(np.clip(1.6-d,0,None))+rng.uniform(0,r*.15),-1e3)/k)
    return k*np.log(acc+1)
h=puffs(150,34,74,.42,4.5)+.55*puffs(420,12,26,.4,2.2)+.35*puffs(900,5,10,.4,1.2)
h=nd.gaussian_filter(h,1.6,mode='wrap')+noise(34,9)*7
PX=8/X; h=h*PX
s=start((.93,.98,1),.56); s.render.resolution_x=2048; s.render.resolution_y=1024
W=X+1+80; H=Y+1+80; iy=(np.arange(H)-40)%Y; ix=(np.arange(W)-40)%X; Z=h[np.ix_(iy,ix)]
gx,gy=np.meshgrid((np.arange(W)-40)*PX-4,2-(np.arange(H)-40)*PX); V=np.column_stack([gx.ravel(),gy.ravel(),Z.ravel()]).astype(np.float32)
i=(np.arange(H-1)[:,None]*W+np.arange(W-1)).ravel(); F=np.column_stack([i,i+W,i+W+1,i+1]).astype(np.int32)
d=bpy.data.meshes.new('f'); d.vertices.add(len(V)); d.vertices.foreach_set('co',V.ravel()); d.loops.add(F.size); d.loops.foreach_set('vertex_index',F.ravel()); d.polygons.add(len(F)); d.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); d.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); d.update(); d.validate()
m=mat('foam',(.93,.94,.93),.62,sss=.6); bsdf(m).inputs['Subsurface Radius'].default_value=(.12,.12,.12); bsdf(m).inputs['Subsurface Scale'].default_value=.35; noise_bump(m,38,.28,3,.012)
d.materials.append(m); link(bpy.data.objects.new('f',d))
l=bpy.data.lights.new('s','SUN'); l.energy=1.75; l.angle=.35; l.color=(1,.985,.95); o=link(bpy.data.objects.new('s',l)); o.location=(-5,7,5.4); aim(o,(0,0,0))
c=camera((0,0,20),(0,0,0),50); c.rotation_euler=(0,0,0); c.data.type='ORTHO'; c.data.ortho_scale=8; s.view_settings.view_transform='Standard'; render()
