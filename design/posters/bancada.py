"""One station of the shop per barber: the black-framed mirror, the turf shelf with that barber's tools, and the
name embroidered like on the work vests.   python3 bancada.py out.png [scale%] [samples] simoes|ricardo|vaga"""
from lib import *
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
WHO=sys.argv[4]; rng=np.random.default_rng({'simoes':1,'ricardo':2,'vaga':3}[WHO]); s=start((.85,.92,.85),.42); TMP='/tmp/bancada_%s'%WHO
# ---- wall, mirror ----
w=mat('wall',(.085,.155,.068),.7); noise_bump(w,30,.22,8,.008); mesh('wall',[(-9,0,-9),(9,0,-9),(9,0,9),(-9,0,9)],[(0,1,2,3)],w)
iw,ih=2.3,2.36; zc=.52; fr=.075; blk=mat('blk',(.012,.012,.012),.42)
for sz,lc in(((iw+2*fr,.13,fr),(0,-.07,zc+ih/2+fr/2)),((iw+2*fr,.13,fr),(0,-.07,zc-ih/2-fr/2)),((fr,.13,ih),(-iw/2-fr/2,-.07,zc)),((fr,.13,ih),(iw/2+fr/2,-.07,zc))): box('fr',sz,lc,blk,.012)
if WHO=='vaga':        # the shop behind, and the frog pointing at whoever is looking
    a=Image.open(REPO+'/assets/images/gallery/interior.webp').convert('RGB').crop((430,0,1600,1200)).transpose(Image.FLIP_LEFT_RIGHT).resize((1170,1200)); A=np.asarray(a).astype(float); A=np.dstack([nd.gaussian_filter(A[...,i],5) for i in range(3)])*.82
    a=Image.fromarray(A.astype(np.uint8)); f=Image.open(REPO+'/assets/images/brand/frog-cv.webp').convert('RGBA'); k=1010/f.height; f=f.resize((int(f.width*k),1010),Image.LANCZOS)
    sh=Image.new('RGBA',a.size); sh.paste((8,14,8,130),(180,225),f.getchannel('A')); sh=Image.fromarray(np.dstack([nd.gaussian_filter(np.asarray(sh)[...,i].astype(float),18 if i==3 else 0) for i in range(4)]).astype(np.uint8),'RGBA'); a.paste(sh,(0,0),sh); a.paste(f,(165,205),f); ph=a
else:                  # their own photo, untouched; only the painted white corner is filled with the backdrop
    ph=Image.open(REPO+f'/assets/images/team/{WHO}.webp').convert('RGB'); A=np.asarray(ph).astype(float); m=np.zeros(A.shape[:2],bool); m[:335,:245]=A[:335,:245].min(2)>196; m=nd.binary_dilation(m,iterations=9); m[340:]=False
    ok=(~m).astype(float); 
    for sg in(14,34,80):
        F=np.dstack([nd.gaussian_filter(A[...,i]*ok,sg)/np.maximum(nd.gaussian_filter(ok,sg),1e-6) for i in range(3)]); good=nd.gaussian_filter(ok,sg)>.12
        if sg==14: B=F.copy(); done=good
        else: B[~done&good]=F[~done&good]; done|=good
    B=np.dstack([nd.gaussian_filter(B[...,i],9) for i in range(3)]); sm=nd.gaussian_filter(m.astype(float),2.5)[...,None]; sm=np.maximum(sm,m[...,None]); A=A*(1-sm)+(B+rng.normal(0,1.6,A.shape[:2]+(1,)))*sm; ph=Image.fromarray(A.clip(0,255).astype(np.uint8))
W0,H0=ph.size; cw=int(H0*iw/ih); x0=(W0-cw)//2; ph=ph.crop((x0,0,x0+cw,H0)); ph.save(TMP+'.png')
q=np.asarray(ph).astype(float)/255; g=q.mean(2,keepdims=True); q=np.clip(g+(q-g)*1.06,0,1)**1.27; Image.fromarray((q*255).astype(np.uint8)).save(TMP+'.png')
gl=picture(TMP+'.png',.04,.36); bsdf(gl).inputs['Coat Weight'].default_value=.5; bsdf(gl).inputs['Coat Roughness'].default_value=.02
quad([(-iw/2,-.03,zc-ih/2),(iw/2,-.03,zc-ih/2),(iw/2,-.03,zc+ih/2),(-iw/2,-.03,zc+ih/2)],gl)
# ---- real ivy growing in over the frame: the whole arch, each strand ended where only its stem crosses ----
def ivy(flip,left,right):
    A=np.asarray(Image.open(REPO+'/assets/images/plants/ivy-arch.webp').convert('RGBA')).copy(); a=A[...,3]
    a[left:,:232]=0; a[438:,232:560]=0; a[165:300,555:632]=0; Y,X=np.mgrid[:a.shape[0],:a.shape[1]]; a[(np.abs(X-(525+(Y-66)*.35))<9)&(Y>62)&(Y<205)]=0; a[right:,700:]=0
    l,n=nd.label(a>60,np.ones((3,3))); z=nd.sum(a>60,l,range(n+1)); a[~nd.binary_dilation((z>900)[l]&(l>0),iterations=2)]=0
    p=TMP+'_ivy.png'; Image.fromarray(np.pad(A,((2,2),(2,2),(0,0)))).save(p); wd=3.12; h=wd*A.shape[0]/A.shape[1]; u,v=(1,0) if flip else (0,1)
    o=quad([(-wd/2,0,-h),(wd/2,0,-h),(wd/2,-.10,0),(-wd/2,-.10,0)],picture(p,.5,0,True),((u,0),(v,0),(v,1),(u,1))); o.location=(0,-.2,2.2)
ivy(WHO=='ricardo',*{'simoes':(547,478),'ricardo':(547,478),'vaga':(547,640)}[WHO])
# ---- shelf with the green turf ----
SZ=-.94; D=.86; box('shelf',(3.02,D,.12),(0,-D/2,SZ-.06),mat('sh',(.022,.022,.022),.5),.012)
n=90000 if PCT>50 else 45000; r=np.column_stack([rng.uniform(-1.49,1.49,n),rng.uniform(-D+.02,-.02,n),np.full(n,SZ)]); a=rng.uniform(0,6.28,n); L=rng.uniform(.035,.06,n); t=np.linspace(0,1,4); P=r[:,None]+np.stack([np.cos(a)[:,None]*.03*t**2,np.sin(a)[:,None]*.03*t**2,L[:,None]*t],2); G=mat('g',(.06,.22,.05),.5); strands('turf',P,.0036,G)
T=SZ+.03
chrome=mat('ch',(.85,.85,.86),.16,1); brass=mat('br',(.83,.58,.24),.25,1); black=mat('bk',(.014,.014,.015),.38,coat=.3); bone=mat('bn',(.86,.84,.77),.45)
def group(objs,loc,rot=(0,0,0),sc=1):
    e=link(bpy.data.objects.new('e',None)); [setattr(o,'parent',e) for o in objs]; e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3
up=(math.pi/2,0,0)
def outline(half): return [(x,z) for x,z in half]+[(-x,z) for x,z in half[::-1]]
def clipper(body,trim,label=None):
    o=[]; b=poly('b',outline([(.12,0),(.155,.06),(.15,.3),(.135,.5),(.165,.72),(.2,.86),(.2,.93)]),.16,body,.055); b.rotation_euler=up; o.append(b)
    p=poly('lid',outline([(.075,.1),(.09,.16),(.082,.48),(.115,.74),(.13,.8)]),.04,trim,.018); p.rotation_euler=up; p.location=(0,-.115,0); o.append(p)
    o.append(box('blade',(.42,.12,.11),(0,-.01,1.0),chrome,.01)); o.append(box('blade2',(.36,.05,.07),(0,-.085,.995),chrome,.008))
    for i in range(17): q=poly('t',[(-.0085,0),(.0085,0),(.004,.07),(-.004,.07)],.05,chrome,.001); q.rotation_euler=up; q.location=(-.196+i*.0245,-.02,1.05); o.append(q)
    for sx in(-1,1): o.append(lathe('sc',[(.018,0),(.018,.012)],chrome,24,(sx*.11,-.112,1.0),(math.pi/2,0,0),.003))
    o.append(tube('lever',[(.2,-.02,.9),(.25,-.03,.84),(.25,-.03,.66)],.017,chrome)); o.append(box('sw',(.05,.03,.09),(0,-.16,.34),black,.012)); return o
def guard(num,k=1.0):
    o=[]; b=poly('b',[(-.17,0),(.17,0),(.17,.19),(-.17,.19)],.08,black,.012); b.rotation_euler=up; o.append(b); o.append(text(num,'Antonio',.17,bone,.003,.001,(0,-.056,.1),up))
    for i in range(9): q=poly('t',[(-.007,0),(.007,0),(.004,.2),(-.004,.2)],.07,black,.002); q.rotation_euler=up; q.location=(-.156+i*.039,0,.19); o.append(q)
    return o
if WHO=='simoes':
    group(clipper(black,brass),(-1.1,-.42,T),(0,0,.12),1.0); group(clipper(mat('wh',(.8,.8,.77),.35,coat=.4),chrome),(-.72,-.56,T),(0,0,-.1),.76)
    pts=[(-1.1,-.3,T+.03)]+[(-1.1-.25*math.sin(q*3)-.1*q,-.3+.12*math.sin(q*5),T+.03) for q in np.linspace(0,1.2,30)]; tube('cable',pts,.018,black)
    for i,(num,x,y,rz) in enumerate((('1',.62,-.6,.12),('2',1.0,-.5,-.08),('3',1.32,-.62,-.2))): group(guard(num),(x,y,T),(math.radians(-6),0,rz),.92)
def scissors():
    o=[]
    for sx in(-1,1):
        bl=poly('bl',[(-.028,0),(.03,0),(.022,-.5),(.0,-.62),(-.02,-.5)],.012,chrome,.004); bl.rotation_euler=(math.pi/2,sx*.09,0); bl.location=(0,-.008*sx,0); o.append(bl)
        o.append(tube('sk',[(0,-.008*sx,-.02),(sx*.035,-.008*sx,.14),(sx*.075,-.008*sx,.3)],.022,chrome)); bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.021,major_segments=48,minor_segments=14,location=(sx*.105,-.008*sx,.385),rotation=up); q=bpy.context.object; q.scale=(1,1.25,1); q.data.materials.append(chrome); bpy.ops.object.shade_smooth(); o.append(q)
    o.append(lathe('piv',[(.026,0),(.026,.02)],brass,24,(0,-.02,0),(math.pi/2,0,0),.004)); return o
if WHO=='ricardo':
    J=(-1.08,-.44,T); glass=mat('gl',(.96,1,.99),.0,trans=1,ior=1.35); lathe('jar',[(.02,0),(.2,0),(.215,.03),(.215,.74),(.225,.77),(.205,.77),(.197,.74),(.197,.04),(.02,.04)],glass,96,J,bev=.004)
    lathe('liq',[(.19,.045),(.19,.5)],mat('lq',(.03,.42,.55),.0,trans=.95,ior=1.33),96,J,bev=.004)
    group(scissors(),(J[0]+.03,J[1],T+.74),(0,.14,.25),.95)
    c=poly('comb',[(-.05,0),(.05,0),(.05,.98),(-.05,.98)],.02,black,.004); c.rotation_euler=(math.pi/2,-.16,-.3); c.location=(J[0]-.05,J[1]+.05,T+.06)
    # shaving brush
    bx=(-.6,-.55,T); lathe('hd',[(.085,0),(.1,.03),(.075,.1),(.05,.16),(.075,.23),(.08,.27)],mat('hw',(.13,.045,.018),.25,coat=.6),64,bx); lathe('fer',[(.082,.27),(.082,.31)],brass,64,bx,bev=.006)
    m=5200; q=np.sqrt(rng.random(m)); a=rng.uniform(0,6.28,m); t=np.linspace(0,1,6); sp=.075+.075*np.sin(t*2.0); hgt=.3+.07*(1-q**2); P=np.stack([bx[0]+np.cos(a)[:,None]*q[:,None]*sp,bx[1]+np.sin(a)[:,None]*q[:,None]*sp,T+.3+hgt[:,None]*t],2); P+=rng.normal(0,.004,P.shape)*t[None,:,None]; strands('br1',P[::3],.0032,mat('bd',(.05,.03,.02),.6)); strands('br2',P[1::3],.0032,bone); strands('br3',P[2::3],.0032,bone)
    # rolled towels, one of them steaming hot in the caption only
    tw=mat('tw',(.86,.86,.82),.95); 
    def roll(x,z,r,ph):
        th=np.linspace(0,2*math.pi*3.6,220); rr=.02+(r-.02)*th/th[-1]; k=len(th); dpt=.56; v=[(rr[i]*math.cos(th[i]+ph),y,rr[i]*math.sin(th[i]+ph)) for y in(-dpt/2,dpt/2) for i in range(k)]; o=mesh('roll',v,[(i,i+1,k+i+1,k+i) for i in range(k-1)],tw,True); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.034; so.offset=-1; o.location=(x,-.45,z)
        m=26000 if PCT>50 else 12000; i=rng.integers(0,k-1,m); y=np.where(rng.random(m)<.55,-dpt/2+rng.normal(0,.004,m),rng.uniform(-dpt/2,dpt/2,m)); i=np.where(y>-dpt/2+.02,rng.integers(int(k*.72),k-1,m),i); q0=np.column_stack([rr[i]*np.cos(th[i]+ph)+x,y-.45,rr[i]*np.sin(th[i]+ph)+z]); q0[:,0]-=np.cos(th[i]+ph)*rng.uniform(0,.034,m)*(y<-dpt/2+.02); q0[:,2]-=np.sin(th[i]+ph)*rng.uniform(0,.034,m)*(y<-dpt/2+.02)
        dr=np.column_stack([np.cos(th[i]+ph),np.where(y<-dpt/2+.02,-1.4,0),np.sin(th[i]+ph)])*.012+rng.normal(0,.006,(m,3)); strands('fz',np.stack([q0,q0+dr],1),.0028,tw)
    R=.165; roll(.62,T+R,R,.6); roll(.62+2*R+.01,T+R,R,2.2); roll(.62+R,T+R+R*1.74,R,1.2)
if WHO=='vaga':       # an empty shelf: just the reel of thread for the name still to come
    wd=mat('reel',(.42,.22,.09),.45,coat=.3); L_=(1.02,-.5,T); lathe('r1',[(.15,0),(.15,.045),(.085,.075),(.085,.355),(.15,.385),(.15,.43),(.03,.43)],wd,64,L_)
    q=np.linspace(0,1,2600); tube('reelthread',[(L_[0]+(.125+.004*math.sin(i*37))*math.cos(u*2*math.pi*26),L_[1]+(.125+.004*math.sin(i*37))*math.sin(u*2*math.pi*26),T+.082+.266*u) for i,u in enumerate(q)],.0062,mat('th2',(.88,.88,.84),.42)); lathe('core',[(.12,.078),(.12,.352)],mat('th3',(.7,.7,.66),.7),64,L_)
# ---- the name, embroidered on black twill like the vests ----
CW,CT,CB=2.62,SZ-.03,-1.93; cy=lambda x,z:-D-.035-.035*((CT-z)/(CT-CB))*(1+.5*np.sin(x*3.1+rng_ph))-.012*np.sin(x*7+1)*((CT-z)/(CT-CB)); rng_ph=float(rng.uniform(0,6))
nx,nz=140,60; X,Z=np.meshgrid(np.linspace(-CW/2,CW/2,nx),np.linspace(CT,CB,nz)); V=[(X[i,j],cy(X[i,j],Z[i,j]),Z[i,j]) for i in range(nz) for j in range(nx)]; V+=[(x,-D+.3,CT+.012) for x in X[0]]
F=[(i*nx+j,(i+1)*nx+j,(i+1)*nx+j+1,i*nx+j+1) for i in range(nz-1) for j in range(nx-1)]+[(nz*nx+j,j,j+1,nz*nx+j+1) for j in range(nx-1)]
tw=mat('twill',(.012,.0125,.014),.82); t=tw.node_tree; wv=t.nodes.new('ShaderNodeTexWave'); wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=26; tc=t.nodes.new('ShaderNodeTexCoord'); bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.006; t.links.new(tc.outputs['Object'],wv.inputs['Vector']); t.links.new(wv.outputs[1],bp.inputs['Height']); t.links.new(bp.outputs[0],bsdf(tw).inputs['Normal']); mesh('cloth',V,F,tw,True)
thread=mat('thread',(.88,.88,.84),.42); green=mat('thg',(.20,.36,.16),.42)
def stitch_row(p0,p1,m,l=.034,gap=.022,r=.0055):
    p0,p1=np.array(p0),np.array(p1); n=int(np.hypot(*(p1-p0))/(l+gap)); d=(p1-p0)/n; u=d/np.hypot(*d); Q=[]
    for i in range(n): a=p0+d*i+rng.normal(0,.0015,2); b=a+u*l*rng.uniform(.9,1.1); Q.append([(q[0],cy(q[0],q[1])-h,q[1]) for q,h in((a,0),((a+b)/2,.007),(b,0))])
    strands('row',np.array(Q),r,m)
stitch_row((-CW/2+.05,CB+.05),(CW/2-.05,CB+.05),green)
def satin(txt,font,h,zmid,m,dense=.0068,maxw=None,xc=0,outline_only=False):
    S=700; ft=ImageFont.truetype(f'{FONTS}/{font}.ttf',int(h*S*1.36)); b=ft.getbbox(txt); im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(im).text((20-b[0],20-b[1]),txt,font=ft,fill=255)
    k=1
    if maxw and im.width/S>maxw: k=maxw*S/im.width; im=im.resize((int(im.width*k),int(im.height*k)))
    M=np.asarray(im)>128; hh,ww=M.shape; wx=lambda c:xc+(c-ww/2)/S; wz=lambda r:zmid-(r-hh/2)/S
    if outline_only:   # only the guide line so far: running stitches round each letter
        import contourpy; Q=[]
        for ln in contourpy.contour_generator(z=nd.gaussian_filter(M.astype(float),2)).lines(.5):
            if len(ln)<30: continue
            path=ln[:,::-1]
            pp=np.array(path,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pp,axis=0).T))]; a=0
            while a+15<d[-1]:
                g=np.linspace(a,a+17,4); rr_=np.interp(g,d,pp[:,0]); cc=np.interp(g,d,pp[:,1]); Q.append([(wx(c),cy(wx(c),wz(r))-hgt,wz(r)) for r,c,hgt in zip(rr_,cc,(0,.006,.006,0))]); a+=28
        strands('guide',np.array(Q),.0062,m); return
    Q=[]; st=dense*S; sl=.16        # satin: threads laid side by side across each stroke
    for lay,(sl,jit) in enumerate(((.16,.6),(.10,.9))):
        r=0.
        while r<hh+ww*sl:
            cs=np.arange(ww); rs=np.round(r-cs*sl).astype(int); on=(rs>=0)&(rs<hh); line=np.zeros(ww,bool); line[on]=M[rs[on],cs[on]]; e=np.flatnonzero(np.diff(np.r_[0,line.astype(int),0]))
            for a,b in zip(e[::2],e[1::2]):
                if b-a<4: continue
                parts=max(1,int(np.ceil((b-a)/(.13*S)))); ed=np.linspace(a,b,parts+1); 
                if parts>1: ed[1:-1]+=rng.uniform(-12,12,parts-1)
                for p,q in zip(ed[:-1],ed[1:]):
                    p-=rng.uniform(0,jit*3); q+=rng.uniform(0,jit*3); g=np.linspace(p,q,5); Q.append([(wx(c),cy(wx(c),wz(r-c*sl))-.004-lay*.004-.015*math.sin(math.pi*u)**.6,wz(r-c*sl)) for c,u in zip(g,np.linspace(0,1,5))])
            r+=st*rng.uniform(.92,1.08)
    strands('satin',np.array(Q),.0044,m)
name={'simoes':'SIMÕES','ricardo':'RICARDO','vaga':'O TEU NOME'}[WHO]
satin('2685 FINEST','Shoulders',.092,-1.10,green if WHO!='x' else thread,.0060)
satin(name,'Shoulders',.44,-1.50,thread,maxw=2.3,outline_only=WHO=='vaga')
if WHO=='vaga':       # needle and thread left hanging from the last letter
    x0,z0=1.08,-1.37; q=np.linspace(0,1,40); tube('yarn',[(x0+.10*math.sin(u*4.2)+.03*u,cy(x0,z0)-.03-.05*u,z0-.2*u**1.3) for u in q],.0065,thread); x1,y1,z1=x0+.10*math.sin(4.2)+.03,cy(x0,z0)-.08,z0-.2
    tube('needle',[(x1,y1,z1+.02),(x1-.05,y1-.005,z1-.14),(x1-.1,y1-.01,z1-.3)],.0095,chrome,[1.25,1,.12])
# ---- light: the shop's LED tubes ----
area((0,-1.7,3.1),(0,-.3,.2),3.0,95,(1,.98,.94),.25); area((-3.6,-4.4,2.4),(0,0,-.3),1.7,190,(1,.96,.9)); area((3.8,-4,.2),(0,0,-.6),2.6,60,(.88,.95,1)); area((0,-4.5,-2.6),(0,-.8,-1.4),2.5,28)
camera((0,-13.2,1.25),(0,-.2,-.005),143); s.render.resolution_y=1240; s.view_settings.look='AgX - Medium High Contrast'; render()
