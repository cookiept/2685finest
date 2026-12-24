"""The safety razor that shaves the foam off the gallery. Seen from above, transparent 640x1440, head at the top."""
from lib import *
s=start((.9,.95,.92),.5); s.render.resolution_x=640; s.render.resolution_y=1440; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
# 1 unit = 200 px: x -1.6..1.6, z -3.6..3.6
chrome=mat('ch',(.76,.79,.78),.13,1); steel=mat('st',(.6,.62,.62),.25,1); lac=mat('lac',(.03,.065,.024),.2,coat=.8); brass=mat('br',(.83,.56,.2),.2,1)
up=(math.pi/2,0,0)
def rr(w,h,r,n=12):
    o=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): o+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return o
Z=2.75
# guard bar with its scallops, the blade, and the curved cap over it
q=[(-1.46,Z+.3)]; N=22
q+=[(-1.46,Z-.42)]
for i in range(N): c=-1.4+(i+.5)*2.8/N; q+=[(c-.05,Z-.46),(c-.028,Z-.4),(c+.028,Z-.4),(c+.05,Z-.46)]
q+=[(1.46,Z-.42),(1.46,Z+.3)]
for sg in(1,-1): o=poly('guard',[(x,Z+sg*(z-Z)) for x,z in q],.09,chrome,.03); o.rotation_euler=up; o.location=(0,.12,0)
o=poly('blade',rr(2.86,.8,.05),.012,steel,.002); o.rotation_euler=up; o.location=(0,-.0,Z)
v=[];n=40;L=[(-1.42,.55),(-1.4,.8),(-1.34,.95),(-1.2,1),(1.2,1),(1.34,.95),(1.4,.8),(1.42,.55)]
for x,k in L:
    for i in range(n+1): a=math.pi*i/n; v.append((x,-.30*k*math.sin(a)+.0,Z+.355*k*math.cos(a)))
f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(L)-1) for i in range(n)]+[tuple(range(n+1)),tuple(range((len(L)-1)*(n+1),len(L)*(n+1)))[::-1]]
c=mesh('cap',v,f,chrome,True); w=c.modifiers.new('n','WEIGHTED_NORMAL')
# neck and handle, lathed along z
def rod(p,m,bev=.006,n=96): return lathe('rod',p,m,n,(0,.16,0),(0,0,0),bev)
rod([(.02,Z-.1),(.17,Z-.1),(.15,Z-.6),(.13,Z-.82),(.02,Z-.82)],chrome)
rod([(.02,1.95),(.2,1.95),(.25,1.9),(.25,1.8),(.2,1.75),(.02,1.75)],brass); 
from scipy import ndimage as nd
p=np.array([(.17,1.76),(.21,1.5),(.27,.9),(.29,0),(.26,-1.2),(.27,-2.2),(.3,-2.9),(.27,-3.2)]); u=np.linspace(0,7,90); pr=nd.gaussian_filter1d(np.column_stack([np.interp(u,range(8),p[:,i]) for i in(0,1)]),7,axis=0,mode='nearest')
rod([(.02,pr[0][1])]+[tuple(x) for x in pr]+[(.02,pr[-1][1])],lac,.001)
rod([(.02,-3.17),(.27,-3.17),(.31,-3.22),(.31,-3.32),(.24,-3.44),(.02,-3.47)],brass)
area((-4,-6,5),(0,0,1),2.5,900,(1,.98,.95)); area((4,-5,0),(0,0,0),1,260,sy=7); area((0,-6,-5),(0,0,0),4,160)
c=camera((0,-30,0),(0,0,0),50); c.data.type='ORTHO'; c.data.ortho_scale=3.2; s.view_settings.look='AgX - Medium High Contrast'; render()
