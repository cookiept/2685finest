"""Packs the frames of cabecas.py into the sheet used by main.js: seven rows of moving heads and, under them, one row of
capes, which never move and go on down so the next row of people covers their end.   python3 cabecas_folha.py <frames folder> out.webp"""
import sys, numpy as np
from PIL import Image
CUTS=['fade','taper','rapado','afro','caracois','louro','mullet','careca','grisalho','crianca','risco','coque','ruivo']   # same order as WEIGHTS in main.js
W,H,CUT,LONG=240,264,166,230                       # cell of a frame; where head and cape part; height of the cape row
S=Image.new('RGBA',(W*(len(CUTS)+1),CUT*7+LONG))
def frame(n,k): return Image.open(f'{sys.argv[1]}/{n}-{k:02d}.png').convert('RGBA')
for c,n in enumerate(CUTS):
    for k in range(7): S.paste(frame(n,k).crop((0,0,W,CUT-4)),(c*W,k*CUT+4))      # 4 clear px between cells
    body=frame(n,0).crop((0,CUT-8,W,H-3)); S.paste(body,(c*W,7*CUT+4)); y0=7*CUT+4+body.height; strip=body.crop((0,body.height-6,W,body.height-5)); rest=S.height-y0
    for i in range(rest):                          # the hem: a little wider and darker as it goes down
        k=1+.09*min(1,i/40); r=strip.resize((int(W*k)//2*2,1),Image.BILINEAR); r=r.crop(((r.width-W)//2,0,(r.width+W)//2,1)); a=np.asarray(r).astype(float); a[...,:3]*=1-.22*i/rest; S.paste(Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'),(c*W,y0+i))
for k in range(5): S.paste(frame('fade',k+7).crop((0,0,W,CUT-4)),(len(CUTS)*W,k*CUT+4))
S.save(sys.argv[2],quality=84,method=6,alpha_quality=90); print(S.size)
