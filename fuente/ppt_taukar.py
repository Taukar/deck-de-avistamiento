# Presentación Taukar del deck a partir de est.pptx (plantilla con diapositivas ya duplicadas)
import copy
from pptx import Presentation
from pptx.util import Inches,Pt,Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from PIL import Image
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
W='/home/claude/work/ppt/';IMG=W+'img/'
p=Presentation(W+'est.pptx');S=list(p.slides)
FONT='Avenir Next LT Pro Light';GRIS=RGBColor(0x59,0x59,0x59);OLIVA=RGBColor(0x42,0x4D,0x22)
def sh(sl,name): return next(x for x in sl.shapes if x.name==name)
def borra(x): x._element.getparent().remove(x._element)
def texto(shape,parrafos,ip=0):
    """parrafos: lista de listas de (texto,negrilla). Clona pPr y rPr del párrafo ip."""
    tf=shape.text_frame;P0=tf.paragraphs[ip]._p
    r0=P0.find('{http://schemas.openxmlformats.org/drawingml/2006/main}r')
    for q in list(tf._txBody.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}p')):tf._txBody.remove(q)
    for par in parrafos:
        np=copy.deepcopy(P0)
        for c in list(np):
            if c.tag.endswith('}r') or c.tag.endswith('}endParaRPr') or c.tag.endswith('}br'):np.remove(c)
        for t,b in par:
            r=copy.deepcopy(r0);r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}t').text=t
            rp=r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
            for k in ('err',):rp.attrib.pop(k,None)
            if b:rp.set('b','1')
            else:rp.attrib.pop('b',None) if ip!=None and not b and rp.get('b')=='1' and shape.name not in('CuadroTexto 29',) else None
            np.append(r)
        tf._txBody.append(np)
def cab(sl,t1,t2,d1,d2):
    c12=sh(sl,'CuadroTexto 12');c12.width=Inches(5.75);texto(c12,[[(t1,True)]])
    for r in c12._element.iter(A+'rPr'):r.set('sz','2000')
    texto(sh(sl,'CuadroTexto 13'),[[(t2,True)]])
    a=[x for x in sl.shapes if x.has_text_frame and x.text_frame.text.strip() and x.left>Inches(5)]
    a.sort(key=lambda x:x.top);texto(a[0],[[(d1,False)]]);texto(a[1],[[(d2,False)]])
def imagen(sl,f,x,y,w,h):
    iw,ih=Image.open(f).size;k=min(w/iw,h/ih);ww,hh=iw*k,ih*k
    return sl.shapes.add_picture(f,Inches(x+(w-ww)/2),Inches(y+(h-hh)/2),Inches(ww),Inches(hh))
def caja(sl,x,y,w,h,parrafos,sz=11,col=GRIS,al=PP_ALIGN.LEFT):
    tb=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=tb.text_frame;tf.word_wrap=True
    for i,par in enumerate(parrafos):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.alignment=al;pa.space_after=Pt(6)
        for t,b in par:
            r=pa.add_run();r.text=t;r.font.size=Pt(sz);r.font.bold=b;r.font.name=FONT;r.font.color.rgb=OLIVA if b else col
    return tb
def tabla(sl,x,y,w,filas,anchos,sz=11,totales=()):
    t=sl.shapes.add_table(len(filas),len(filas[0]),Inches(x),Inches(y),Inches(w),Inches(0.32*len(filas))).table
    tbl=t._tbl;tp=tbl.tblPr;tp.set('firstRow','0');tp.set('bandRow','0')
    st=tp.find('{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId')
    if st is not None:st.text='{2D5ABB26-0587-4C30-8999-92F81FD0307C}'   # sin estilo
    for j,a in enumerate(anchos):t.columns[j].width=Inches(a)
    for i,f in enumerate(filas):
        t.rows[i].height=Inches(0.3)
        for j,v in enumerate(f):
            c=t.cell(i,j);c.text='';c.margin_left=c.margin_right=Inches(0.04);c.margin_top=c.margin_bottom=Inches(0.03)
            pa=c.text_frame.paragraphs[0];r=pa.add_run();r.text=v;r.font.name=FONT;r.font.size=Pt(sz)
            tot=i in totales;r.font.bold=tot or i==0;r.font.color.rgb=OLIVA if (tot or i==0) else GRIS
            if i==0:r.font.size=Pt(sz-2)
            if j==len(f)-1 and len(f)==2 and anchos[-1]<3:pa.alignment=PP_ALIGN.RIGHT
            c.fill.background()
    return t

from lxml import etree as ET
def linea(c,lados,col='9BA77A',w=9525):
    tcPr=c._tc.get_or_add_tcPr()
    for l in ('lnL','lnR','lnT','lnB'):
        for x in tcPr.findall(A+l):tcPr.remove(x)
    for l in ('lnL','lnR','lnT','lnB'):
        ln=ET.SubElement(tcPr,A+l,w=str(w if l in lados else 0),cap='flat',cmpd='sng',algn='ctr')
        if l in lados:
            sf=ET.SubElement(ln,A+'solidFill');ET.SubElement(sf,A+'srgbClr',val=col)
        else:ET.SubElement(ln,A+'noFill')
    # los bordes deben ir antes del relleno
    for x in [e for e in tcPr if not e.tag.split('}')[1].startswith('ln')]:tcPr.remove(x);tcPr.append(x)
# 1 portada
s=S[0]
texto(sh(s,'CuadroTexto 29'),[[('DECK DE',True)],[('AVISTAMIENTO',True)]])
texto(sh(s,'CuadroTexto 1'),[[('Plataforma elevada en teca',False)],[('',False)],[('Especificaciones generales:',False)],[('Deck en teca',False)],[('Baranda (opcional)',False)]],ip=1)
# numeración solo en los dos últimos
from lxml import etree
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
ps=sh(s,'CuadroTexto 1').text_frame._txBody.findall(A+'p')
num=sh(s,'CuadroTexto 1')
for q in ps[3:]:
    pp=q.find(A+'pPr');pp.set('marL','342900');pp.set('indent','-342900');etree.SubElement(pp,A+'buAutoNum').set('type','arabicPeriod')
texto(sh(s,'CuadroTexto 19'),[[('30 de noviembre de 2026',True)]])
for r in sh(s,'CuadroTexto 19')._element.iter(A+'rPr'):r.set('spc','100')
# 2 presentación y medidas
s=S[1];cab(s,'DECK DE AVISTAMIENTO','DECK','Presentación','Medidas')
texto(sh(s,'CuadroTexto 2'),[[('Una plataforma en teca de 2,50 × 2,00 m, elevada sobre la ladera.',False)],[('Se apoya en ocho pilotes de eucalipto y una estructura de pino quemado e inmunizado. Bajo el deck no hay cortes ni rellenos: el terreno queda intacto y el deck sigue la pendiente con pilotes de distinta altura.',False)]])
for q in sh(s,'CuadroTexto 2').text_frame.paragraphs:q.space_after=Pt(5)
for n in ('Imagen 5','Picture 2'):borra(sh(s,n))
imagen(s,'/home/claude/deck-de-avistamiento/img/iso_sin.jpg',0.3,2.75,4.3,3.9)
tabla(s,4.8,2.9,4.9,[['MEDIDA','DATO'],['Superficie','2,50 × 2,00 m · 5,00 m²'],['Altura del piso','0,85 a 0,87 m sobre el terreno en la fila de pilotes del volado y 0,38 a 0,43 m en la del frente de acceso'],['Piso','28 tablas de teca de 8 cm, con junta de 1 cm'],['Baranda','Opcional, de 0,85 m de alto en el volado y los dos laterales; el frente de acceso queda libre para entrar'],['Apoyos','8 pilotes de eucalipto inmunizado de Ø 10 cm, en dos filas a 1,29 m']],[1.35,3.55],sz=10)
# 3 planta
s=S[2];cab(s,'DECK DE AVISTAMIENTO','DECK','Planta','2,50 × 2,00 m')
borra(sh(s,'Imagen 25'));imagen(s,IMG+'planta.png',0.6,1.35,8.8,5.3)
caja(s,0.6,6.75,8.8,0.4,[[('Las tablas van en el sentido de los 2,00 m. Los círculos punteados son los pilotes, debajo del piso.',False)]],sz=10)
# 4 corte
s=S[3];cab(s,'DECK DE AVISTAMIENTO','DECK','Corte','Por el segundo eje de pilotes')
borra(sh(s,'Imagen 25'));imagen(s,IMG+'corte.png',0.4,1.45,9.2,5.25)
caja(s,0.6,6.75,8.8,0.4,[[('Corte transversal con el perfil real del terreno: las diagonales quedan a 5 cm del suelo.',False)]],sz=10)
# 5 cómo se construye
s=S[4];cab(s,'DECK DE AVISTAMIENTO','DECK','Cómo se construye','Especificaciones')
texto(sh(s,'CuadroTexto 2'),[[('Pilotes. ',True),('Ocho pilotes de eucalipto inmunizado de Ø 10 cm, quemados y con Stacon, enterrados 60 cm.',False)],
 [('Estructura. ',True),('Vigas, viguetas y riostras de pino de 8 × 4 cm, quemado e inmunizado con Stacon, unidas a media madera y con pernos galvanizados.',False)],
 [('Estabilidad. ',True),('En cada eje de pilotes, riostras en V y pies de amigo; a lo largo, dos diagonales de madera de 4 × 4 en la fila de pilotes del volado; todas las diagonales quedan a 5 cm del terreno.',False)],
 [('Piso. ',True),('Tablas de teca atornilladas por debajo a listones de amarre de pino fijados a las viguetas: no se ven tornillos por encima.',False)]])
sh(s,'CuadroTexto 2').height=Inches(2.1)
for q in sh(s,'CuadroTexto 2').text_frame.paragraphs:q.space_after=Pt(5)
for n in ('Imagen 5','Picture 2'):borra(sh(s,n))
imagen(s,IMG+'iso_sin.png',0.4,3.7,9.2,3.5)
# 6 baranda
s=S[5];cab(s,'DECK DE AVISTAMIENTO','DECK','Baranda','Opcional')
texto(sh(s,'CuadroTexto 2'),[[('Baranda. ',True),('En el volado y los laterales, de 0,85 m sobre el piso. Parales de dos listones de pino de 4 × 8 por fuera del deck, anclados a los pilotes, con la viga pasando entre ellos y el pie de amigo llegando hasta ellos, pasamanos de teca de 8 × 2 por dentro y dos varillas corrugadas de 12 mm.',False)]])
sh(s,'CuadroTexto 2').height=Inches(1.0)
for n in ('Imagen 5','Picture 2'):borra(sh(s,n))
imagen(s,IMG+'iso_bar.png',0.4,2.55,9.2,4.7)
# 7 inversión
s=S[6];cab(s,'DECK DE AVISTAMIENTO','DECK','Inversión','Valores')
borra(sh(s,'Imagen 25'))
ti=tabla(s,1.2,1.75,7.6,[['ÍTEM','VALOR'],['Madera estructural','$ 1.127.000'],['Madera del deck','$ 1.094.000'],['Tornillería galvanizada','$ 432.000'],['Pintura de protección y varios','$ 197.000'],['Deck','$ 2.850.000'],['',''],['Deck con baranda','$ 3.730.000']],[5.6,2.0],sz=13,totales=(5,7))

for i in range(len(ti.rows)):
    for j in range(2):
        c=ti.cell(i,j)
        if i==6:linea(c,('lnT','lnB'))
        else:linea(c,('lnL','lnR','lnT','lnB'),w=19050 if i in (5,7) else 9525)
        c.margin_left=c.margin_right=Inches(0.12)
caja(s,1.2,4.75,7.6,0.8,[[('Valores con materiales y mano de obra. El material del deck se envía junto con el material restante de la cabaña.',False)]],sz=11)
p.save(W+'Deck_avistamiento_presentacion_rev1.pptx')
