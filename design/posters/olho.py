"""Vamos ate ti: what you see through your own door's peephole."""
from lib import *
from PIL import Image
from scipy import ndimage as nd
s=start((1,.95,.85),.12); cream=mat('cream',(.78,.74,.62),.8); noise_bump(cream,30,.1)
# tiled half wall, as in the stairs of an older building here: painted with numpy, a tile repeats but no two glazes match
rng=np.random.default_rng(4); T=96; yy,xx=np.mgrid[0:T,0:T]/T
def tile():
    q=np.minimum(xx,1-xx); r=np.minimum(yy,1-yy); d=np.hypot(xx-.5,yy-.5); c=np.hypot(q,r); a=np.arctan2(yy-.5,xx-.5)
    return ((d<.3+.1*np.cos(4*a))&(d>.22+.09*np.cos(4*a)))|(d<.09)|((c<.3)&(c>.22))|(c<.1)
g=tile(); rows=[]
for i in range(12):
    r=[]
    for j in range(24):
        w=np.array([226,226,214])+rng.normal(0,5); b=np.array([44,92,58])+rng.normal(0,9); im=np.where(np.roll(g,rng.integers(-2,3,2),(0,1))[...,None],b,w).astype(float); im[:2]=im[-2:]=140; im[:,:2]=im[:,-2:]=140; r.append(im)
    rows.append(np.hstack(r))
tp='/tmp/azulejo.png'; Image.fromarray(np.vstack(rows).clip(0,255).astype(np.uint8)).save(tp)
def pic(path,rough=.2,alpha=False,emit=0):
    m=mat('pic',rough=rough); t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path,check_existing=True); t.links.new(i.outputs[0],bsdf(m).inputs['Base Color'])
    if alpha: t.links.new(i.outputs[1],bsdf(m).inputs['Alpha'])
    if emit: t.links.new(i.outputs[0],bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value=emit
    return m
def quad(v,m,uv=((0,0),(1,0),(1,1),(0,1))):
    o=mesh('q',v,[(0,1,2,3)],m); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',uv[i]) for i in range(4)]; return o
az=pic(tp,.12); W=1.35; D=3.0; Ht=2.7; h=1.2     # landing: 2.7 m wide, neighbour's door 3 m away
quad([(-W,-.6,0),(-W,D,0),(-W,D,h),(-W,-.6,h)],az,((0,0),(.75,0),(.75,.5),(0,.5))); quad([(W,D,0),(W,-.6,0),(W,-.6,h),(W,D,h)],az,((0,0),(.75,0),(.75,.5),(0,.5))); quad([(-W,D,0),(W,D,0),(W,D,h),(-W,D,h)],az,((0,0),(.56,0),(.56,.5),(0,.5)))
for v in([(-W,-.6,h),(-W,D,h),(-W,D,Ht),(-W,-.6,Ht)],[(W,D,h),(W,-.6,h),(W,-.6,Ht),(W,D,Ht)],[(-W,D,h),(W,D,h),(W,D,Ht),(-W,D,Ht)],[(-W,-.6,Ht),(-W,D,Ht),(W,D,Ht),(W,-.6,Ht)]): quad(v,cream)
rail=mat('rail',(.05,.09,.04),.4)
for sx in(-1,1): box('dado',(.04,D+.6,.06),(sx*(W-.01),D/2-.3,h+.02),rail,.01)
fl=mat('floor',(.33,.3,.26),.25); n=noise_bump(fl,9,.0); t=fl.node_tree; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.2,.17,.14,1); r.color_ramp.elements[1].color=(.55,.5,.43,1); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],bsdf(fl).inputs['Base Color']); n.inputs['Scale'].default_value=34
quad([(-W,-.6,0),(W,-.6,0),(W,D,0),(-W,D,0)],fl)
wood=mat('wood',(.17,.065,.025),.35,coat=.3); box('door',(.86,.06,2.05),(.62,D-.03,1.02),wood,.01); brass=mat('br',(.85,.6,.25),.22,1)
for z in(.55,1.45): box('pan',(.6,.03,.62),(.62,D-.07,z),wood,.03)
box('frame1',(1.02,.05,.08),(.62,D-.03,2.09),rail,.01); [box('fr',(.08,.05,2.1),(.62+q*.47,D-.03,1.05),rail,.01) for q in(-1,1)]
bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,location=(.28,D-.13,1.02)); bpy.context.object.data.materials.append(brass)
box('sw',(.012,.09,.09),(-W+.01,1.7,1.36),mat('sw',(.8,.78,.7),.4),.01); box('led',(.01,.02,.02),(-W+.022,1.7,1.36),mat('led',(1,.25,.05),emit=12),0)
# his doormat faces you: he put it there
coir=mat('coir',(.36,.2,.085),.95); noise_bump(coir,300,.8,3,.01); box('mat',(1.5,.78,.03),(0,.62,.02),coir,.01)
ink=mat('ink',(.012,.02,.01),.95)
text('VAMOS','Antonio',.42,ink,.002,0,(0,.81,.04),(0,0,0),space=1.08); text('ATÉ TI','Antonio',.42,ink,.002,0,(0,.43,.04),(0,0,0),space=1.08)
nm=70000; c=np.column_stack([rng.uniform(-.75,.75,nm),rng.uniform(.23,1.01,nm),np.full(nm,.03)]); e=c+np.column_stack([rng.normal(0,.008,nm),rng.normal(0,.008,nm),rng.uniform(.006,.016,nm)]); strands('coirf',np.stack([c,e],1),.0012,coir)
# the frog, with his case
fh=1.42; fw=fh*472/1000; F=REPO+'/assets/images/brand/frog-standing.webp'; im=Image.open(F).convert('RGBA'); fp='/tmp/frog.png'; im.save(fp)
quad([(-fw/2-.05,1.24,-.012),(fw/2-.05,1.24,-.012),(fw/2-.05,1.18,fh),(-fw/2-.05,1.18,fh)],pic(fp,.6,True,.18))
al=mat('al',(.045,.10,.035),.35,.1); box('case',(.5,.24,.34),(.6,1.16,.18),al,.025,(0,0,-.25)); tube('handle',[(.50,1.18,.35),(.52,1.17,.43),(.68,1.13,.43),(.70,1.12,.35)],.014,brass); text('2685','Antonio',.2,mat('cr',(.9,.86,.72),.6),.002,0,(.572,1.037,.18),(math.pi/2,0,-.25))
area((0,1.5,2.62),(0,1.5,0),.5,52,(1,.86,.66)); area((0,.05,1.9),(0,1.2,.7),.4,11,(1,.9,.8))
c=bpy.data.cameras.new('c'); c.type='PANO'
tgt=c if hasattr(c,'panorama_type') else c.cycles
tgt.panorama_type='FISHEYE_EQUISOLID'; tgt.fisheye_lens=11.9; tgt.fisheye_fov=math.radians(178); c.sensor_width=36
o=link(bpy.data.objects.new('c',c)); o.location=(0,.0,1.12); aim(o,(0,1.4,.72)); s.camera=o; s.view_settings.look='AgX - Medium High Contrast'; render()
# optics: the brass ring of the peephole, colour fringes, soft edge, on the dark inside of the door
I=np.asarray(Image.open(OUT).convert('RGB')).astype(float); Hh,Ww=I.shape[:2]; k=Ww/960; Yg,Xg=np.mgrid[0:Hh,0:Ww].astype(float); cx,cy=Ww/2,Hh*.5; Rr=446*k
r=np.hypot(Xg-cx,Yg-cy)/Rr; o=np.zeros_like(I)
for ch,z in enumerate((1.010,1.0,.990)): o[...,ch]=nd.map_coordinates(I[...,ch],[cy+(Yg-cy)/(1+(z-1)*r**2),cx+(Xg-cx)/(1+(z-1)*r**2)],order=1,mode='nearest')
b=np.dstack([nd.gaussian_filter(o[...,i],3.2*k) for i in range(3)]); w=np.clip((r-.7)/.3,0,1)[...,None]; o=o*(1-w)+b*w; o*=(1-.75*np.clip((r-.62)/.38,0,1)**2.2)[...,None]
ga=np.arctan2(Yg-cy,Xg-cx); q=(r-1.0)/.085; on=np.clip((q+.0)*30,0,1)*np.clip((1-q)*30,0,1)      # a turned brass ring: bevel, flat, bevel
slope=np.where(q<.28,-1,np.where(q>.72,1,0)); lit=np.cos(ga+2.2); ringv=on*(.42+.16*np.cos(2*ga+4.4)+slope*lit*.38+.05*np.sin(r*900))
grain=nd.gaussian_filter1d(np.random.default_rng(1).standard_normal((Hh,Ww)),40*k,axis=0); grain/=grain.std()
door=np.dstack([np.full((Hh,Ww),q) for q in(20.,29.,18.)])*(1+.10*grain[...,None])*(1-.55*np.exp(-(np.clip(np.hypot(Xg-cx-10*k,Yg-cy-16*k)/Rr-1.075,0,9)/.05)**2))[...,None]
al_=np.clip((1.0-r)*Rr/1.5,0,1)[...,None]; o=o*al_+(door*np.clip((r-1.0)*Rr/1.5,0,1)[...,None]*(1-on[...,None])+np.dstack([ringv*232,ringv*176,ringv*92]))*(1-al_)
o+=np.random.default_rng(2).normal(0,2.2,(Hh,Ww,1)); Image.fromarray(o.clip(0,255).astype(np.uint8)).save(OUT)
