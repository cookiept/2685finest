"""Small helpers shared by the Blender posters. Run: python3 <poster>.py out.png [scale%] [samples]"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.environ.get('REPO',os.path.abspath(HERE+'/../..')); FONTS=os.environ.get('FONTS',HERE+'/fonts')
OUT=os.path.abspath(sys.argv[1]); PCT=int(sys.argv[2]) if len(sys.argv)>2 else 100; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 128
def start(world=(.5,.5,.5),strength=.4):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.samples=SPP; c.use_denoising=True; c.device='CPU'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.max_bounces=8; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x=960; s.render.resolution_y=1200; s.render.resolution_percentage=PCT; s.render.filepath=OUT; s.render.image_settings.file_format='PNG'
    s.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    o=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],o.inputs[0])
    b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=strength; return s
def mat(name,color=(.8,.8,.8),rough=.5,metal=0,trans=0,coat=0,ior=1.45,sss=0,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF')
    if p is None:
        p=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); o=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(p.outputs[0],o.inputs[0])
    i=p.inputs; i['Base Color'].default_value=(*color,1); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal; i['IOR'].default_value=ior
    i['Transmission Weight'].default_value=trans; i['Coat Weight'].default_value=coat; i['Subsurface Weight'].default_value=sss
    if emit: i['Emission Color'].default_value=(*color,1); i['Emission Strength'].default_value=emit
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def noise_bump(m,scale=40,strength=.2,detail=6,dist=.02):
    t=m.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    c=t.nodes.new('ShaderNodeTexCoord'); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist
    t.links.new(c.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],bsdf(m).inputs['Normal']); return n
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,m=None,smooth=False):
    d=bpy.data.meshes.new(name); d.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); d.update()
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    if m: d.materials.append(m)
    return link(bpy.data.objects.new(name,d))
def bevel(o,w=.03,seg=4):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    n=o.modifiers.new('n','WEIGHTED_NORMAL'); return o
def box(name,size,loc,m,bev=.03,rot=(0,0,0)):
    x,y,z=[s/2 for s in size]; v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m); o.location=loc; o.rotation_euler=rot
    return bevel(o,bev) if bev else o
def poly(name,pts,depth,m,bev=.02,holes=()):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=depth/2; c.bevel_depth=bev; c.bevel_resolution=4
    for q in (pts,*holes):
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        for p,(x,y) in zip(s.points,q): p.co=(x,y,0,1)
    if m: c.materials.append(m)
    return link(bpy.data.objects.new(name,c))
def text(s,font,size,m,depth=.02,bev=.004,loc=(0,0,0),rot=(0,0,0),align='CENTER',space=1,follow=None):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(f'{FONTS}/{font}.ttf',check_existing=True); c.size=size; c.extrude=depth; c.bevel_depth=bev; c.bevel_resolution=2
    c.align_x=align; c.align_y='CENTER' if follow is None else 'BOTTOM_BASELINE'; c.space_character=space; c.materials.append(m)
    if follow: c.follow_curve=follow
    o=link(bpy.data.objects.new('t',c)); o.location=loc; o.rotation_euler=rot; return o
def tube(name,pts,r,m,radii=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,(p,x) in enumerate(zip(s.points,pts)): p.co=(*x,1); p.radius=radii[i] if radii is not None else 1
    if m: c.materials.append(m)
    c.use_fill_caps=True; return link(bpy.data.objects.new(name,c))
def strands(name,P,r,m):
    """P: (n,k,3) points of n hairs with k points; r: root radius (tapers)"""
    n,k,_=P.shape; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n)
    h.attributes['position'].data.foreach_set('vector',P.reshape(-1).astype(np.float32))
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.tile(np.linspace(1,.45,k)*r,n).astype(np.float32))
    h.materials.append(m); return link(bpy.data.objects.new(name,h))
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,to,size,power,color=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=color
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new('a',l)); o.location=loc; aim(o,to); return o
def camera(loc,to,lens=50,dof=None,f=4):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='HORIZONTAL'; o=link(bpy.data.objects.new('c',c)); o.location=loc; aim(o,to); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    return o
def render(): bpy.ops.render.render(write_still=True)
def lathe(name,prof,m,n=96,loc=(0,0,0),rot=(0,0,0),bev=.012,closed=False):
    v=[(r*math.cos(i/n*2*math.pi),r*math.sin(i/n*2*math.pi),z) for r,z in prof for i in range(n)]
    f=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple(range((len(prof)-1)*n,len(prof)*n))]
    d=bpy.data.meshes.new(name); d.from_pydata(v,[],f); d.update(); d.materials.append(m); o=link(bpy.data.objects.new(name,d)); o.location=loc; o.rotation_euler=rot
    return bevel(o,bev,3)
def picture(path,rough=.5,emit=0,alpha=False):
    m=mat('pic',rough=rough); t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path,check_existing=True); t.links.new(i.outputs[0],bsdf(m).inputs['Base Color'])
    if alpha: t.links.new(i.outputs[1],bsdf(m).inputs['Alpha'])
    if emit: t.links.new(i.outputs[0],bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value=emit
    return m
def quad(v,m,uv=((0,0),(1,0),(1,1),(0,1))):
    o=mesh('q',v,[(0,1,2,3)],m); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',uv[i]) for i in range(4)]; return o
