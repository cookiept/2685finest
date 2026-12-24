"""The 5,0 behind the wall of answers (Avaliações), traced from Antonio Bold.   python3 cinco_zero.py Antonio.ttf out.svg"""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
INK,PALE='#3b5236','#cbd5c6'
f=TTFont(sys.argv[1])
if 'fvar' in f: f=instancer.instantiateVariableFont(f,{'wght':700})
gs=f.getGlyphSet(); cm=f.getBestCmap(); x=0; items=[]; B=[]
for ch in '5,0':
    g=cm[ord(ch)]; b=BoundsPen(gs); gs[g].draw(b); B.append((x+b.bounds[0],b.bounds[1],x+b.bounds[2],b.bounds[3])); items.append((g,x)); x+=gs[g].width
X0,Y0,X1,Y1=min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B)
k=1000/(X1-X0); H=round((Y1-Y0)*k); p=SVGPathPen(gs,ntos=lambda v:str(round(v)))
for g,x in items: gs[g].draw(TransformPen(p,(k,0,0,-k,(x-X0)*k,Y1*k)))
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {H}" preserveAspectRatio="none"><path fill="{PALE}" d="M0 0h1000v{H}H0z"/><path fill="{INK}" d="{p.getCommands()}"/></svg>\n'); print(H)
