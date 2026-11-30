import json,re
P='index.html'; s=open(P).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
ISO=json.load(open('fuente/datos/iso_html.json'))
# 1. título más compacto
rep(".cubierta h1{margin:0;font-weight:400;font-size:clamp(30px,9vw,54px);line-height:1.15;letter-spacing:.24em;",".cubierta h1{margin:0;font-weight:400;font-size:clamp(30px,9vw,54px);line-height:1.15;letter-spacing:.08em;")
rep(".cubierta h1{font-size:clamp(24px,7.4vw,50px);letter-spacing:.18em}",".cubierta h1{font-size:clamp(24px,7.4vw,50px);letter-spacing:.08em}")
# 2. quitar crédito de fotos y sección materiales
rep(".credito{font-size:11px;color:#8a8478;margin-top:10px}img.muestra{object-fit:cover}\n","")
i=s.index('  <section id="materiales">'); j=s.index('  <section id="inversion">'); mat=s[i:j]; s=s[:i]+s[j:]
# 3. isométrico en "Cómo se construye"
iso_html='''    <div class="iso" id="iso">
      <div class="opciones"><button type="button" class="opc3d" data-opc="0" aria-pressed="true">Sin baranda</button><button type="button" class="opc3d" data-opc="1" aria-pressed="false">Baranda</button></div>
      <div class="iso-cuerpo"><div class="iso-txt" id="isoTxt"></div><img id="isoImg" src="img/iso_sin.jpg" width="900" height="673" alt="Isométrico del deck con los materiales señalados"><svg class="iso-lin" id="isoLin" aria-hidden="true"><defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#000"/></marker></defs></svg></div>
    </div>
'''
k=s.index('</ul>',s.index('<section id="construccion">'))+len('</ul>\n')
s=s[:k]+iso_html+s[k:]
css='''.iso{margin:22px 0 8px}
.iso-cuerpo{position:relative;display:grid;grid-template-columns:40% 1fr;column-gap:4%;align-items:start}
.iso-txt{position:relative}
.iso-txt span{position:absolute;left:0;display:block;width:fit-content;max-width:100%;line-height:1.3}
.iso-cuerpo img{width:100%;height:auto;background:#fff}
.iso-lin{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;pointer-events:none}
.iso-lin line{stroke:#000;stroke-width:1}
.presu tr.esp td{border:0;height:64px;padding:0}
.portada{width:calc(100% - 48px);max-width:980px;margin:0 auto}
#modelo{touch-action:pan-y!important}
.portada.activo #modelo,.portada.full #modelo{touch-action:none!important}
.pista{left:10px;right:auto!important;pointer-events:none}
.portada.activo .pista,.portada.full .pista{display:none}
.ampliar{position:absolute;top:8px;right:8px;width:44px;height:44px;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.92);border:1px solid var(--caqui);cursor:pointer;padding:0;color:var(--gris);z-index:2}
.ampliar svg{width:20px;height:20px}
.portada.full{position:fixed;inset:0;width:auto;max-width:none;margin:0;z-index:60;background:var(--verde-claro)}
.portada.full #modelo{height:100vh;height:100dvh;max-height:none}
body.con-full{overflow:hidden}
'''
rep("</style>",css+"</style>")
# 4. visor: sin "En el lote", botón ampliar, texto de ayuda
rep('      <button type="button" class="vista3d" data-vista="lote" aria-pressed="false">En el lote</button>\n','')
rep("              planta:{az:0.0,el:1.5607,dist:7.5,t:[1.25,1.0,1.0]},\n              lote:{az:-0.62,el:0.50,dist:26,t:[1.25,-0.3,0.5]}};","              planta:{az:0.0,el:1.5607,dist:7.5,t:[1.25,1.0,1.0]}};")
rep('<div class="pista" id="pista">Arrastra para girar</div>','<div class="pista" id="pista">Toca o haz clic en el modelo para moverlo</div>\n    <button type="button" class="ampliar" id="ampliar" aria-label="Ver en pantalla completa"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 7V2h5M13 2h5v5M18 13v5h-5M7 18H2v-5"/></svg></button>')
rep("<p>Gira con un dedo o el clic. Desplaza con dos dedos o con la rueda presionada. Acerca pellizcando o girando la rueda, hacia donde está el cursor.</p>",
    "<p>Toca o haz clic en el modelo para activarlo. Gira con un dedo o el clic, desplaza con dos dedos o con la rueda presionada y acerca pellizcando o con la rueda. Fuera del modelo la página baja normal.</p>")
rep("function libre(){botones.forEach(function(x){x.setAttribute('aria-pressed','false');});document.getElementById('pista').style.display='none';}",
    "function libre(){botones.forEach(function(x){x.setAttribute('aria-pressed','false');});}")
# interacción: solo cuando el visor está activo (o en pantalla completa)
rep("cv.addEventListener('pointerdown',function(e){cv.setPointerCapture(e.pointerId);",
    "var por=cv.parentNode,tap=null;function activo(){return por.classList.contains('activo')||por.classList.contains('full');}\n  cv.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse'&&!activo()){tap=[e.clientX,e.clientY,performance.now()];return;}por.classList.add('activo');cv.setPointerCapture(e.pointerId);")
rep("function suelta(e){delete pts[e.pointerId];d0=0;m0=null;modo='gira';}",
    "function suelta(e){if(tap&&e.type==='pointerup'&&Math.hypot(e.clientX-tap[0],e.clientY-tap[1])<10&&performance.now()-tap[2]<500)por.classList.add('activo');tap=null;delete pts[e.pointerId];d0=0;m0=null;modo='gira';}")
rep("cv.addEventListener('wheel',function(e){e.preventDefault();","cv.addEventListener('wheel',function(e){if(!activo())return;e.preventDefault();")
extra='''
  /* Activar / desactivar el visor para no robarle el desplazamiento a la página */
  document.addEventListener('pointerdown',function(e){if(!por.contains(e.target))por.classList.remove('activo');},true);
  if('IntersectionObserver' in window)new IntersectionObserver(function(en){en.forEach(function(x){if(x.intersectionRatio<0.4)por.classList.remove('activo');});},{threshold:[0,0.4]}).observe(cv);
  /* Pantalla completa */
  var bA=document.getElementById('ampliar'),icA=bA.innerHTML,icC='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 4l12 12M16 4L4 16"/></svg>';
  function ponFull(on){por.classList.toggle('full',on);document.body.classList.toggle('con-full',on);bA.innerHTML=on?icC:icA;bA.setAttribute('aria-label',on?'Salir de pantalla completa':'Ver en pantalla completa');setTimeout(pide,60);pide();}
  bA.addEventListener('click',function(){var on=!por.classList.contains('full');
    if(on){ponFull(true);if(por.requestFullscreen)por.requestFullscreen().catch(function(){});}
    else{if(document.fullscreenElement)document.exitFullscreen();ponFull(false);}});
  document.addEventListener('fullscreenchange',function(){if(!document.fullscreenElement&&por.classList.contains('full'))ponFull(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&por.classList.contains('full')&&!document.fullscreenElement)ponFull(false);});
'''
rep("  window.addEventListener('resize',pide);","  window.addEventListener('resize',pide);"+extra)
# opción sin/con baranda: isométrico nuevo
rep("var im=document.getElementById('isoMat');if(im)im.src=opc?'img/materiales_baranda.jpg':'img/materiales_sin.jpg';","if(window.isoPon)isoPon(opc);")
isojs='''
/* Isométrico de materiales: textos a la izquierda, flechas a la derecha */
(function(){
  var D=%s,img=document.getElementById('isoImg'),tx=document.getElementById('isoTxt'),sv=document.getElementById('isoLin'),cur='0',NS='http://www.w3.org/2000/svg';
  function lay(){var d=D[cur],R=sv.getBoundingClientRect(),I=img.getBoundingClientRect(),T=tx.getBoundingClientRect();
    if(!I.width)return;
    var sp=[].slice.call(tx.children).sort(function(a,b){return a._y-b._y;}),fin=0;
    sp.forEach(function(e){var h=e.offsetHeight,y=Math.max(I.top-T.top+e._y*I.height-h/2,fin?fin+8:0);e.style.top=y+'px';fin=y+h;});
    tx.style.height=fin+'px';
    [].slice.call(sv.querySelectorAll('line')).forEach(function(l){l.remove();});
    sp.forEach(function(e){var r=e.getBoundingClientRect(),l=document.createElementNS(NS,'line');
      l.setAttribute('x1',r.right-R.left+6);l.setAttribute('y1',r.top-R.top+r.height/2);
      l.setAttribute('x2',I.left-R.left+e._x*I.width);l.setAttribute('y2',I.top-R.top+e._y*I.height);
      l.setAttribute('marker-end','url(#fl)');sv.appendChild(l);});}
  window.isoPon=function(o){cur=String(o);var d=D[cur];tx.innerHTML='';
    d.p.forEach(function(p){var e=document.createElement('span');e.textContent=p[0];e._x=p[1];e._y=p[2];tx.appendChild(e);});
    img.width=d.w;img.height=d.h;img.src=d.img;if(img.complete)lay();};
  img.addEventListener('load',lay);window.addEventListener('resize',lay);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(lay);
  isoPon(0);
})();
'''%json.dumps(ISO,ensure_ascii=False)
rep("</script>\n</body>",isojs+"</script>\n</body>")
# 5. inversión
i=s.index('    <table class="presu resumen">'); j=s.index('</table>',i)+len('</table>\n'); s=s[:i]+s[j:]
rep('    <h3 class="presu-t">Detalle</h3>\n','')
rep('      <tr><td>Baranda</td><td class="val">$ 908.000</td></tr>\n','      <tr class="esp"><td colspan="2"></td></tr>\n')
open(P,'w').write(s)
