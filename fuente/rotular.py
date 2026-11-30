import sys,json,numpy as np
exec(open('/home/claude/work/materiales_iso.py').read().split("class Q(")[0].replace("open(B+'index.html','w').write(s)",""))
W,H=json.load(open(B+'wh.json'))
exec("def proj"+open('/home/claude/work/materiales_iso.py').read().split("def proj")[1])
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
TX='#424D22'; LN='#595959'
base=[('PISO DE TECA','8 × 1,8 cm',(1.0,1.30,1.2)),
      ('PILOTES DE EUCALIPTO','Ø 10 cm, con Stacon',(0.05,0.55,0.28)),
      ('VIGAS Y VIGUETAS','pino 4 × 8 quemado',(2.5,1.24,0.02)),
      ('DIAGONALES','pino 4 × 8 quemado',(2.47,0.86,0.62)),
      ('DIAGONAL 4 × 4','a lo largo, polín',(2.05,0.80,0.21)),
      ('PERNOS Y TORNILLOS','acero galvanizado',(0.05,1.18,0.225))]
bar=[('LISTONES BARANDA','pino 4 × 8, en pares',(2.45,1.95,-0.04)),
     ('PASAMANOS','teca 8 × 2 cm',(1.6,2.11,0.01)),
     ('VARILLAS','corrugada 12 mm',(0.6,1.557,-0.04))]
cx=None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
for o,items in (('0',base),('1',base+bar)):
    im=Image.open(B+'r%s.png'%o).convert('RGB'); a=np.array(im); nz=np.where((a<245).any(2))
    y0,y1,x0,x1=nz[0].min(),nz[0].max(),nz[1].min(),nz[1].max(); pad=40
    cw,ch=x1-x0+2*pad,y1-y0+2*pad; crop=Image.new('RGB',(cw,ch),'white'); crop.paste(im.crop((x0,y0,x1+1,y1+1)),(pad,pad))
    pts=[]
    for t1,t2,P in items:
        px,py=proj(P); pts.append((px-x0+pad,py-y0+pad,t1,t2))
    pts.sort(key=lambda t:t[1]); n=len(pts); top=pts[:n//2]; bot=pts[n//2:]
    RH=96; colw=cw//2
    th=((len(top)+1)//2)*RH+20; bh=((len(bot)+1)//2)*RH+20
    out=Image.new('RGB',(cw,ch+th+bh),'white'); out.paste(crop,(0,th)); d=ImageDraw.Draw(out)
    TX_=[]
    for band,lst,yb in (('t',top,0),('b',bot,th+ch)):
        cols=[[p for p in lst if p[0]<cw/2],[p for p in lst if p[0]>=cw/2]]
        if not cols[0] or not cols[1]:
            lst2=sorted(lst,key=lambda t:t[0]); h=(len(lst2)+1)//2; cols=[lst2[:h],lst2[h:]]
        th_=max(len(c) for c in cols)
        for ci,cl in enumerate(cols):
            cl=sorted(cl,key=lambda t:t[1],reverse=(band=='t'))
            for r,(ax,ay,t1,t2) in enumerate(cl):
                tx=20+ci*colw; ty=(yb+20+(th_-1-r)*RH) if band=='t' else (yb+20+r*RH)
                w=max(d.textlength(t1,font=FB),d.textlength(t2,font=F))
                lx=tx+min(w,colw-40)/2; ly=ty+RH-18 if band=='t' else ty-4
                d.line([(ax,ay+th),(lx,ly)],fill=LN,width=3); d.ellipse([ax-9,ay+th-9,ax+9,ay+th+9],fill=LN)
                TX_.append((tx,ty,w,t1,t2))
    for tx,ty,w,t1,t2 in TX_:
        d.rectangle([tx-6,ty-4,tx+w+6,ty+78],fill='white')
        d.text((tx,ty),t1,font=FB,fill=TX); d.text((tx,ty+40),t2,font=F,fill=LN)
    nombre='materiales_sin.jpg' if o=='0' else 'materiales_baranda.jpg'
    out.save('/home/claude/deck-de-avistamiento/img/'+nombre,quality=88); print(nombre,out.size)
