"""Procura-se barbeiro: the job ad shaved into the back of a head. The last O is still only drawn in white pencil."""
from lib import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
rng=np.random.default_rng(5); s=start((.8,.86,.8),.35)
# head: a superellipsoid that narrows into the neck. Camera looks along +y at the back.
def surf(x,z):
    """depth y of the head for front coordinates x,z (nan outside)"""
    w=np.where(z>-.2,1.42,1.42-.42*(lambda t:t*t*(3-2*t))(np.clip((-.2-z)/1.3,0,1))); r=1-np.abs(x/w)**2.3-np.where(z>.1,np.abs((z-.1)/1.62)**2.4,0)
    neck=.42*np.clip((-.5-z)/.9,0,1)**1.2
    return -1.35*np.sqrt(np.clip(r,0,None))+neck, r>0
N=360; X,Z=np.meshgrid(np.linspace(-1.42,1.42,N),np.linspace(-2.6,1.72,N)); Y,ok=surf(X,Z)
idx=np.arange(N*N).reshape(N,N); f=[(idx[i,j],idx[i,j+1],idx[i+1,j+1],idx[i+1,j]) for i in range(N-1) for j in range(N-1) if ok[i,j] and ok[i,j+1] and ok[i+1,j] and ok[i+1,j+1]]
# lettering mask in front coordinates: 400 px per unit
S=400; MW,MH=int(2.84*S),int(4.32*S); px=lambda x:(x+1.42)*S; pz=lambda z:(1.72-z)*S
def draw(t,z,w,h,out=None):
    ft=ImageFont.truetype(FONTS+'/Barlow.ttf',500); b=ft.getbbox(t); im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(im).text((20-b[0],20-b[1]),t,font=ft,fill=255)
    return im.resize((int(w*S),int(h*S)),Image.LANCZOS)
M=Image.new('L',(MW,MH)); W1=2.16; a=draw('PROCURA-SE',0,W1,.56); M.paste(a,(int(px(-W1/2)),int(pz(.92))),a)
W2=2.2; b=draw('BARBEIRO',0,W2,.74); last=draw('BARBEIR',0,W2*.879,.74)
ys=int(pz(.2)); x0=int(px(-W2/2)); full=Image.new('L',(MW,MH)); full.paste(b,(x0,ys)); arr=np.asarray(full).copy()
cols=np.where(arr.max(0)>128)[0]; gaps=np.where(np.diff(cols)>4)[0]; cut=cols[gaps[-1]]+3        # where the last O starts
o=arr.copy(); o[:,:cut]=0; arr[:,cut:]=0; m=np.maximum(np.asarray(M),arr).astype(float)/255
# two shaved lines under the words, like a hard part; the second is short: the clipper stopped
L=Image.new('L',(MW,MH)); d=ImageDraw.Draw(L); q=lambda x0,x1,z,c:[(px(x),pz(z+c*(x/1.1)**2)) for x in np.linspace(x0,x1,60)]
d.line(q(-1.12,1.12,-.74,.1),fill=255,width=17); d.line(q(-1.1,.28,-.86,.1),fill=255,width=17); m=np.maximum(m,np.asarray(L)/255.)
ob=o>128; pencil=nd.gaussian_filter((nd.binary_dilation(ob,iterations=4)&~nd.binary_erosion(ob,iterations=3)).astype(float),1.3)
pencil*=np.clip(.75+.5*nd.gaussian_filter(rng.standard_normal(pencil.shape),2)*4,.25,1)
def at(A,x,z): return nd.map_coordinates(A,[pz(z),px(x)],order=1,mode='constant')
# skin: pale stubble shadow where hair is short, white pencil on top
v=np.column_stack([X.ravel(),np.nan_to_num(Y).ravel(),Z.ravel()]); skin=mesh('head',v,f,mat('skin',(.5,.27,.17),.5,sss=.12),True); bsdf(skin.data.materials[0]).inputs['Subsurface Radius'].default_value=(.1,.04,.02); noise_bump(skin.data.materials[0],60,.12,8,.01)
nose=1
# hair
n=1300000 if PCT>50 else 420000
x=rng.uniform(-1.42,1.42,n); z=np.where(np.arange(n)<n*.55,rng.uniform(-1.55,1.72,n),rng.uniform(.75,1.72,n)); y,k=surf(x,z); e=1e-3
ny=np.ones(n); gx=(surf(x+e,z)[0]-surf(x-e,z)[0])/(2*e); gz=(surf(x,z+e)[0]-surf(x,z-e)[0])/(2*e); nr=np.column_stack([gx,-np.ones(n),gz]); area_=np.linalg.norm(nr,axis=1); nr/=area_[:,None]
line=-1.12+.12*(np.abs(x)/1.2)**2+.02*np.sin(x*9)               # hairline on the neck
fade=np.clip((z-line)/.62,0,1); shaved=at(m,x,z)
keep=k&(rng.random(n)<np.clip(area_/3.2,.35,1))&(z>line+rng.normal(0,.012,n))&(shaved<.5)&(rng.random(n)<.35+.65*fade**.5)
x,y,z,nr,fade=[q[keep] for q in(x,y,z,nr,fade)]; n=len(x); print('hairs',n)
Ln=(.010+.034*fade**1.2)*rng.uniform(.75,1.1,n)
for dz in(.012,.024,.036): Ln=np.where(at(m,x,z-dz)>.5,np.minimum(Ln,dz*1.1),Ln)
# the crown whorl sits high, off centre; hair flows down and round it
cx,cz=x-.12,z-1.25; ang=np.arctan2(cz,cx); sw=np.exp(-(cx**2+cz**2)/.35); fl=np.column_stack([.25*cx*0-np.sin(ang)*sw+cx/np.hypot(cx,cz)*.5*sw,np.zeros(n),-(1-sw)+np.cos(ang)*sw+cz/np.hypot(cx,cz)*.5*sw])
fl+=rng.normal(0,.22,(n,3)); fl-=nr*(fl*nr).sum(1)[:,None]; root=np.column_stack([x,y,z]); K=4; t=np.linspace(0,1,K); P=root[:,None]+nr[:,None]*(Ln[:,None]*t*.62)[...,None]+fl[:,None]*(Ln[:,None]*t**1.5*.75)[...,None]
hair=mat('hair',(.016,.011,.009),.36); strands('hair',P,.0031,hair)
# stubble left in the shaved parts, and the pencil drawn over the hair as dust on the tips
n=70000; x=rng.uniform(-1.3,1.3,n); z=rng.uniform(-1.3,1.2,n); y,k=surf(x,z); k&=at(m,x,z)>=.5; r0=np.column_stack([x,y,z])[k]; q=np.stack([r0+[0,.002,0],r0+[0,-.004,-.003]],1); strands('stub',q,.0022,hair)
n=700000; x=rng.uniform(.4,1.3,n); z=rng.uniform(-.7,.4,n); y,k=surf(x,z); pr=at(pencil,x,z); k&=rng.random(n)<pr; r0=np.column_stack([x,y,z])[k]; dd=rng.normal(0,.0035,(len(r0),3)); dd[:,2]-=.004
gx=(surf(r0[:,0]+e,r0[:,2])[0]-surf(r0[:,0]-e,r0[:,2])[0])/(2*e); nn=np.column_stack([gx,-np.ones(len(r0)),0*gx]); nn/=np.linalg.norm(nn,axis=1)[:,None]; r1=r0+nn*rng.uniform(.03,.045,len(r0))[:,None]; strands('pencil',np.stack([r1,r1+dd],1),.003,mat('pc',(.93,.93,.9),.8))
for sx in(-1,1):       # ears
    em=skin.data.materials[0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(sx*1.43,-.02,-.3)); q=bpy.context.object; q.scale=(.10,.17,.36); q.rotation_euler=(-.12,sx*.16,sx*-.5); q.data.materials.append(em); bpy.ops.object.shade_smooth()
    tube('helix',[(sx*(1.47+.07*math.sin(a)),-.1+.03*math.cos(a),-.27+.36*math.sin(a+.25)*(1 if a<1.6 else .92)) for a in np.linspace(-1.1,2.6,40)],.045,em,[.6+.4*math.sin(i/39*math.pi) for i in range(40)])
# neck strip and the black cape
def collar(z0,z1,r,m,wob):
    A=np.linspace(math.pi,2*math.pi,160); v=[]; 
    for zz,rr in((z0,r),((z0+z1)/2,r+.03),(z1,r+wob)): v+=[(rr*.9*math.cos(a),.25+rr*.92*math.sin(a),zz+.05*math.sin(a*2)) for a in A]
    f=[(i*160+j,i*160+j+1,(i+1)*160+j+1,(i+1)*160+j) for i in range(2) for j in range(159)]; o=mesh('c',v,f,m,True); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.03; return o
collar(-1.5,-1.86,1.34,mat('strip',(.86,.87,.85),.8),.03); collar(-1.7,-3.2,1.42,mat('cape',(.012,.013,.012),.55),1.9)
wl=mat('wall',(.075,.135,.06),.8); mesh('wall',[(-9,4,-9),(9,4,-9),(9,4,9),(-9,4,9)],[(0,1,2,3)],wl)
area((-3.4,-3.6,3.6),(0,-1,.2),1.1,330,(1,.96,.9)); area((3.8,-2.2,1.2),(0,-1,0),1.8,95,(.85,.93,1)); area((0,1.5,4.2),(0,-.5,1),2,160)
camera((0,-9,.1),(0,0,-.12),104); s.view_settings.look='AgX - Medium High Contrast'; render()
