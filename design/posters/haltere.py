"""Tonik + 2685: a dumbbell whose bar is a barber pole."""
from lib import *
s=start((1,.9,.88),.35)
def ring(r,z,n=128): return [(r*math.cos(i/n*2*math.pi),r*math.sin(i/n*2*math.pi),z) for i in range(n)]
def lathe(name,prof,m,n=160):
    v=[p for r,z in prof for p in ring(r,z,n)]; f=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]
    o=mesh(name,v,f+[tuple(range(n))[::-1],tuple(range((len(prof)-1)*n,len(prof)*n))],m); return bevel(o,.03,3)
rub=mat('rub',(.018,.018,.019),.55); noise_bump(rub,90,.25,3,.01); chrome=mat('ch',(.86,.86,.86),.14,1); cream=mat('cr',(.92,.9,.83),.5); red=mat('red',(.62,.018,.012),.4)
def plate(z0,h,up):
    s_=1 if up else -1; pr=[(1.5,0),(1.62,.06),(1.62,h-.06),(1.5,h),(1.38,h),(1.34,h-.07),(.78,h-.07),(.74,h),(.36,h)]
    lathe('plate',[(r,z0+(z if up else h-z)) for r,z in (pr if up else pr[::-1])],rub)
plate(2.22,.46,True); plate(-2.68,.46,False)
lathe('inner1',[(1.12,1.88),(1.2,1.92),(1.2,2.16),(1.12,2.22)],rub); lathe('inner2',[(1.12,-2.22),(1.2,-2.16),(1.2,-1.92),(1.12,-1.88)],rub)
for z in(1.73,-1.89): lathe('col',[(.66,z),(.72,z+.03),(.72,z+.13),(.66,z+.16)],chrome)
lathe('hub',[(.34,2.2),(.34,2.76),(.28,2.81)],chrome)
# pole: striped core in a glass tube
def stripe():
    m=mat('st',rough=.45); t=m.node_tree; N=t.nodes.new; c=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); a=N('ShaderNodeMath'); a.operation='ARCTAN2'; t.links.new(c.outputs['Object'],x.inputs[0]); t.links.new(x.outputs[1],a.inputs[0]); t.links.new(x.outputs[0],a.inputs[1])
    d=N('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=2*math.pi; t.links.new(a.outputs[0],d.inputs[0]); z=N('ShaderNodeMath'); z.operation='MULTIPLY'; z.inputs[1].default_value=.62; t.links.new(x.outputs[2],z.inputs[0])
    p=N('ShaderNodeMath'); p.operation='ADD'; t.links.new(d.outputs[0],p.inputs[0]); t.links.new(z.outputs[0],p.inputs[1]); q=N('ShaderNodeMath'); q.operation='FLOORED_MODULO'; q.inputs[1].default_value=1; t.links.new(p.outputs[0],q.inputs[0])
    r=N('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].position=0; e[0].color=(.6,.015,.01,1); e[1].position=.25; e[1].color=(.9,.88,.8,1)
    for ps,co in((.5,(.045,.12,.035,1)),(.75,(.9,.88,.8,1))): k=e.new(ps); k.color=co
    t.links.new(q.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],bsdf(m).inputs['Base Color']); t.links.new(r.outputs[0],bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value=.35; return m
lathe('core',[(.44,-1.8),(.44,1.8)],stripe()); lathe('glass',[(.56,-1.8),(.56,1.8)],mat('gl',(1,1,1),.02,trans=1,ior=1.3))
# lettering moulded on the top plate
def circ(r,z):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; sp=c.splines.new('POLY'); sp.points.add(359); sp.use_cyclic_u=True
    for i,p in enumerate(sp.points): a=math.pi*1.5-i/360*2*math.pi; p.co=(r*math.cos(a),r*math.sin(a),0,1)
    o=link(bpy.data.objects.new('c',c)); o.location=(0,0,z); o.hide_render=True; return o
def around(t,r,mid,size,m,flip=False):
    # one letter at a time, so the spacing is ours
    f=bpy.data.fonts.load(FONTS+'/Antonio.ttf',check_existing=True); ws=[]
    for ch in t:
        o=text(ch if ch!=' ' else 'I','Antonio',size,m,.006,.004); bpy.context.view_layer.update(); ws.append((o,(o.dimensions.x if ch!=' ' else size*.22)+size*.13)); 
        if ch==' ': o.hide_render=True
    tot=sum(w for _,w in ws); a=-tot/2
    for o,w in ws:
        an=(a+w/2)/r; a+=w; th=mid-an if not flip else mid+an
        o.location=(r*math.cos(th),r*math.sin(th),2.625); o.rotation_euler=(0,0,th-math.pi/2 if not flip else th+math.pi/2)
around('TREINA NA TONIK',1.04,math.pi/2,.52,cream); around('CORTA NA 2685',1.04,-math.pi/2,.52,cream,True)
# gym floor: black rubber with coloured flecks, and a red wall
fl=mat('fl',(.02,.02,.02),.7); t=fl.node_tree; v=t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=44; v.inputs['Randomness'].default_value=1; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=(.022,.022,.022,1); e[1].position=.88; e[1].color=(.35,.35,.33,1); k=e.new(.95); k.color=(.5,.02,.015,1)
c=t.nodes.new('ShaderNodeTexCoord'); x=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(c.outputs['Object'],v.inputs['Vector']); t.links.new(v.outputs['Color'],x.inputs[0]); t.links.new(x.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],bsdf(fl).inputs['Base Color'])
mesh('floor',[(-12,-12,-2.68),(12,-12,-2.68),(12,5,-2.68),(-12,5,-2.68)],[(0,1,2,3)],fl); wl=mat('wall',(.56,.02,.014),.6); noise_bump(wl,14,.15); mesh('wall',[(-14,3.6,-2.68),(14,3.6,-2.68),(14,3.6,16),(-14,3.6,16)],[(0,1,2,3)],wl)
area((-4.5,-4,7),(0,0,0),2.2,900,(1,.96,.9)); area((5,-2,3),(0,0,0),2.5,260,(1,.85,.8)); area((-3,-6,.5),(0,0,0),.5,160,sy=5)
camera((.9,-7.0,8.9),(0,.02,.42),70); s.view_settings.look='AgX - Medium High Contrast'; render()
