"""The audience of the reviews section: people in the shop's cape seen from behind, nodding (or not).
python3 cabecas.py out_prefix.png [scale%] [samples] <variant> [first frame] [last frame]
Frames 0-6 nod forward, 7-11 turn the head. cabecas_folha.py packs them into one sheet."""
from lib import *
from scipy import ndimage as nd
WHO=sys.argv[4]; A=int(sys.argv[5]) if len(sys.argv)>5 else 0; B=int(sys.argv[6]) if len(sys.argv)>6 else 6
PALE,OLIVE,TAN,BROWN,DEEP=(.62,.36,.26),(.50,.28,.18),(.36,.185,.11),(.17,.08,.045),(.075,.036,.022)
BLACK,DARK,CHEST,FAIR,BLOND,GREY,RED=(.008,.007,.007),(.022,.013,.009),(.07,.034,.018),(.20,.11,.05),(.55,.40,.20),(.36,.36,.36),(.24,.07,.022)
# skin, hair, fade start, fade end (heights on the skull), length on top, length low, curl, how far it lies down, extras
V={'fade':(OLIVE,DARK,-.30,.62,.30,0,.25,.6,''),'taper':(PALE,CHEST,-.62,.05,.24,.05,.05,.95,''),'rapado':(DEEP,BLACK,-.6,-.35,.035,.02,0,.2,''),
 'afro':(BROWN,BLACK,-.38,.35,.36,0,1,.05,''),'caracois':(TAN,DARK,-.30,.55,.46,0,.75,.35,''),'louro':(OLIVE,BLOND,-.32,.5,.17,0,.12,.45,''),
 'mullet':(OLIVE,DARK,-.95,-.4,.34,.42,.12,1.15,'mullet'),'careca':(PALE,CHEST,9,10,.0,0,0,0,'bald'),'grisalho':(PALE,GREY,-.6,-.1,.17,.05,.05,.95,''),
 'crianca':(PALE,FAIR,-.6,-.05,.27,.05,.08,.95,'kid'),'risco':(TAN,BLACK,-.36,.42,.13,0,0,.4,'lines'),'coque':(OLIVE,CHEST,-.7,-.6,.2,.2,0,1.5,'bun'),'ruivo':(PALE,RED,-.45,.3,.32,.02,.4,.6,'')}
skin,hair,z0,z1,Lt,Ll,curl,lay,extra=V[WHO]; rng=np.random.default_rng(sorted(V).index(WHO)+11); s=start((.9,.95,.9),.55)
s.render.film_transparent=True; s.render.resolution_x=240; s.render.resolution_y=264; s.render.threads_mode='FIXED'; s.render.threads=1; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True
# ---- head, neck and ears fused into one skin ----
def ico(fn,n=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n,radius=1); o=bpy.context.object; p=np.array([v.co[:] for v in o.data.vertices]); p=fn(p); o.data.vertices.foreach_set('co',p.ravel()); o.data.update(); return o
def skull(p):
    x,y,z=p.T.copy(); low=np.clip(-z,0,1); X=x*.76*(1-.22*low**1.5)*(1+.04*np.clip(z,0,1)); Y=y*.95; back=np.clip(-y,0,1); Y+=back*low**1.3*.42; Z=z*1.0; Z=np.where((z<0)&(y<0),Z*(1-.18*back),Z); return np.column_stack([X,Y,Z])
def neck(p):
    x,y,z=p.T; r=np.hypot(x,y)+1e-9; f=np.minimum(1,1.9*np.sqrt(np.clip(1-z**2,0,1)))/r; Z=-1.05+z*.95; fl=1+.35*np.clip(-(Z+1.15),0,1)**1.4; return np.column_stack([x*f*.50*fl,y*f*.48*fl+.12-.10*(Z+.5),Z])
def ear(sx):
    def fn(p):
        x,y,z=p.T; q=np.column_stack([x*.055+.03*(y**2),y*.17,z*.265*(1-.12*(z<0))]); a=.62; X=q[:,0]*math.cos(a)+-q[:,1]*math.sin(a); Y=q[:,0]*math.sin(a)*1+q[:,1]*math.cos(a); return np.column_stack([sx*(.80-X*1),.10+Y*-1*-1-.02,q[:,2]-.10+.0])
    return fn
parts=[ico(skull),ico(neck),ico(ear(1),4),ico(ear(-1),4)]
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); H=bpy.context.object
r=H.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.022; m=H.modifiers.new('s','SMOOTH'); m.iterations=5; m.factor=.5
me=bpy.data.meshes.new_from_object(H.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(H); head=link(bpy.data.objects.new('head',me)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.empty_like(P); me.vertices.foreach_get('normal',N.reshape(-1)) if False else None; N=np.array([v.normal[:] for v in me.vertices])
# ---- where hair grows and how long ----
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def scalp(p):
    x,y,z=p.T; line=np.where(y<0,-.60+.10*(np.abs(x)/.5)**2,0); line=np.where(y>=-.05,.16,line); sidey=smooth(-.35,-.05,y); line=-.60+.10*(np.abs(x)/.5)**2*(y<0)+sidey*.74
    if extra=='mullet': line-=.18*(1-sidey)
    ears=(np.abs(x)>.70)&(z<.22)&(z>-.42)&(y>-.2); return smooth(line-.015,line+.035,z+.0)*(~ears)
def length(p):
    z=p[:,2]+.10*np.clip(p[:,1],-1,0)*0; g=smooth(z0,z1,z); L=Ll+(Lt-Ll)*g**1.5
    if extra=='mullet': L=np.where(z<.1,.42*np.clip((.35-np.abs(p[:,0]))/.2,.1,1)*(p[:,1]<0)+.05,Lt)
    return L
def carve(p):      # three razor lines in the fade
    if extra!='lines': return np.zeros(len(p))
    d=np.min([np.abs(p[:,2]-(-.02+.13*i)-.45*(p[:,0]-.1)) for i in range(3)],0); return (d<.022)*(p[:,0]>.05)*(p[:,1]<.4)
den=scalp(P); fd=smooth(z0-.08,z0+.75*(z1-z0),P[:,2])**.8 if Ll==0 else np.ones(len(P)); den=den*fd*(1-carve(P))
if extra=='bald': den=scalp(P)*smooth(.12,-.15,P[:,2])*.35
sk,hc=np.array(skin),np.array(hair); under=.75 if hair not in(BLOND,GREY,FAIR,RED) else .55
c=sk*(1-den[:,None]*under)+hc*1.3*den[:,None]*under; red=smooth(.72,.86,np.abs(P[:,0]))*(P[:,2]<.25); c=c*(1+red[:,None]*np.array([.18,-.08,-.1]))
at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.column_stack([c,np.ones(len(c))]).astype(np.float32).ravel())
ms=mat('skin',skin,.48,sss=.12); bsdf(ms).inputs['Subsurface Radius'].default_value=(.12,.04,.02); t=ms.node_tree; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='c'; t.links.new(a.outputs['Color'],bsdf(ms).inputs['Base Color']); me.materials.clear(); me.materials.append(ms)
if extra=='bald': bsdf(ms).inputs['Roughness'].default_value=.3
# ---- strands ----
tri=np.array([[v for v in f.vertices][:3] for f in me.polygons]); cen=P[tri].mean(1); nor=N[tri].mean(1); nor/=np.linalg.norm(nor,axis=1)[:,None]
w=scalp(cen)*(cen[:,2]>-.95); dn=(smooth(z0-.08,z0+.75*(z1-z0),cen[:,2])**.8 if Ll==0 else 1)*(1-carve(cen)); 
if extra=='bald': w=w*smooth(.12,-.25,cen[:,2])*.5; dn=1
w=w*np.maximum(dn,0); n=30000; i=rng.choice(len(w),n,p=w/w.sum()); R=cen[i]+rng.normal(0,.013,(n,3)); nn=nor[i]
R-=nn*(np.einsum('ij,ij->i',R-cen[i],nn))[:,None]; L=length(R)*rng.uniform(.72,1.12,n); L=np.maximum(L,.028)
K=9 if curl>.3 else 6; tt=np.linspace(0,1,K); crown=np.array([.05,-.28,.95]); flow=R-crown; flow-=nn*np.einsum('ij,ij->i',flow,nn)[:,None]; flow/=np.linalg.norm(flow,axis=1)[:,None]+1e-6
sw=np.cross(nn,flow); d=flow+sw*(.35+rng.normal(0,.35,n))[:,None]
if extra=='bun': knot=np.array([0,-.78,.62]); d=knot-R; d-=nn*np.einsum('ij,ij->i',d,nn)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
Q=np.empty((n,K,3)); lie=min(lay,1.4)
for k,u in enumerate(tt):
    out=u*(1-.55*min(lie,1)*u); side=lie*u**1.25; Q[:,k]=R+nn*(L*out*(1-.42*min(lie,1.3)))[:,None]+d*(L*side*.85)[:,None]+rng.normal(0,.010,(n,3))*u*(L[:,None]>.08)
if curl>.05:
    cl=rng.integers(0,260,n) if curl<1 else np.arange(n); ph=(np.sin(R@np.array([9.1,7.3,5.7]))*3+rng.normal(0,.5,n)) if curl<1 else rng.uniform(0,6.28,n); am=curl*(.055 if curl<1 else .028); fr=(9 if curl<1 else 15)
    for k,u in enumerate(tt): q=ph+u*fr; Q[:,k]+=((sw*np.cos(q)[:,None]+nn*np.sin(q)[:,None]*.8+flow*np.sin(q*.7)[:,None]*.4)*am*min(1,u*2.2))*(L/max(Lt,.01))[:,None]
if extra=='mullet':
    low=np.clip((.1-R[:,2]),0,.5)*2; low*=R[:,1]<0
    for k,u in enumerate(tt): Q[:,k,2]-=low*u*.22; Q[:,k,1]-=low*u*.05
mh=mat('hair',hair,.42); bsdf(mh).inputs['Specular IOR Level'].default_value=.55
if hair!=BLOND: pass
extraQ=[]
if extra=='bun':
    m=9000; th=rng.uniform(0,6.28,m); r0=.20*np.sqrt(rng.uniform(.3,1,m)); g=np.linspace(0,1,9); a0=rng.uniform(0,6.28,m); tilt=rng.normal(0,.25,m); X=np.empty((m,9,3))
    for k,u in enumerate(g): an=a0+u*2.2; e=np.sin(tilt+u*.4)*.12; X[:,k]=np.column_stack([np.cos(an)*r0,-.98+np.cos(th)*.11+e*.3,.72+np.sin(an)*r0*.95+e])
    extraQ.append(X)
# ---- the movement: the neck bends, the head follows ----
def move(p,root,pitch,yaw):
    w=smooth(-1.25,-.45,root[...,2])[...,None]; piv=np.array([0,.12,-.85]); q=p-piv; a=-pitch*w[...,0]; b=yaw*w[...,0]; y,z=q[...,1]*np.cos(a)-q[...,2]*np.sin(a),q[...,1]*np.sin(a)+q[...,2]*np.cos(a); x=q[...,0]*np.cos(b)-y*np.sin(b); y=q[...,0]*np.sin(b)+y*np.cos(b); return np.stack([x,y,z],-1)+piv
if extra=='bald': Q=Q[:7000]; R=R[:7000]; n=7000
O=strands('hair',Q,.0062 if Lt>.05 else .005,mh); E=[strands('x',X,.0065,mh) for X in extraQ]
def pose(pitch,yaw):
    me.vertices.foreach_set('co',move(P,P,pitch,yaw).astype(np.float32).ravel()); me.update(); O.data.attributes['position'].data.foreach_set('vector',move(Q,np.repeat(R[:,None],K,1),pitch,yaw).astype(np.float32).ravel()); O.data.update_tag()
    for o,X in zip(E,extraQ): o.data.attributes['position'].data.foreach_set('vector',move(X,np.full_like(X,.5),pitch,yaw).astype(np.float32).ravel()); o.data.update_tag()
# ---- white neck strip and the cape ----
def ring(prof,m,n=140,fold=0,ph=0):
    v=[]; 
    for (rx,ry,z,dr) in prof:
        for i in range(n):
            a=i/n*2*math.pi; ca,sa=math.cos(a),math.sin(a); e=.82 if rx>.9 else 1; X=math.copysign(abs(ca)**e,ca); Y=math.copysign(abs(sa)**e,sa); f=fold*max(0,rx-.8)*(math.sin(a*9+ph+z*.8)*.6+math.sin(a*17+ph*2.3)*.35+.5*math.sin(a*5+z*2.2)); v.append((X*(rx+f),.16+Y*(ry+f)+dr,z-dr*0-.0*abs(ca)))
    F=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]; o=mesh('ring',v,F,m,True); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.025; return o
ring([(.535,.505,-.98,0),(.55,.52,-1.06,0),(.57,.54,-1.16,0),(.60,.57,-1.26,0)],mat('strip',(.86,.86,.84),.8))
cp=mat('cape',(.052,.090,.045),.78); bsdf(cp).inputs['Specular IOR Level'].default_value=.3; noise_bump(cp,2.6,.5,3,.12)
wd=1.62; pr=[(.585,.555,-1.09,0),(.60,.57,-1.13,0),(.62,.585,-1.20,0)]
for u in np.linspace(.04,1,22): a=u*math.pi/2; pr.append((.62+(wd-.62)*math.sin(a)**1.15,.585+(.98-.585)*math.sin(a),-1.20-.95*(1-math.cos(a))**.92-.18*u,0))
for z in np.linspace(-2.5,-4.2,10): pr.append((wd+.05*(-z-2.3),.98+.06*(-z-2.3),z,0))
ring(pr,cp,260,.085,float(rng.uniform(0,6)))
area((-3.2,-4.5,5.5),(0,0,-.3),2.6,520,(1,.975,.94)); area((4,-1.5,3.5),(0,0,-.2),1.6,170,(.92,.97,1)); area((0,4,4.5),(0,0,.3),2.5,260)
kid=.86 if extra=='kid' else 1
el=math.radians(13); D=16; ty=-.52; cam=camera((0,-D*math.cos(el),ty+D*math.sin(el)),(0,0,ty),50); cam.data.type='ORTHO'; cam.data.ortho_scale=3.62/kid; 
if kid<1: cam.location.z+=.22; 
s.render.pixel_aspect_x=1; s.view_settings.look='AgX - Medium High Contrast'
for k in range(A,B+1):
    pose(*((math.radians(31)*k/6,0) if k<7 else (math.radians(3),math.radians(34)*(k-6)/5))); s.render.filepath=OUT.replace('.png','-%02d.png'%k); render()
