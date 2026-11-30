import json
P='index.html';s=open(P).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:70];s=s.replace(a,b)
css='''.vers{position:absolute;left:0;right:0;bottom:6px;max-width:760px;margin:0 auto;padding:0 20px;display:flex;align-items:flex-end;flex-wrap:wrap;list-style:none;font-size:14px;letter-spacing:.04em;line-height:1.2}
.vers li{border-left:1px solid rgba(66,77,34,.28)}.vers li:first-child{border-left:0}
.vers a{display:block;padding:2px 9px 3px;color:var(--oliva);opacity:.5;text-decoration:none;border-bottom:1.5px solid transparent}
.vers li:first-child a{padding-left:0}
.vers a.on{opacity:1;font-weight:600;border-bottom-color:var(--oliva)}
.vers a.vig.on{font-size:18px}
.cubierta.con-vers{padding-bottom:58px}
.aviso-ver{background:#7B7C52;color:#fff;font-size:13px;padding:8px 20px;text-align:center}
.aviso-ver a{color:#fff;font-weight:600;margin-left:6px}
.bpdf{display:block;margin:26px 0 0;background:#6E7B45;color:#fff;text-align:center;font-size:15px;letter-spacing:.03em;padding:15px 12px;text-decoration:none}
.bpdf:hover{background:#5d6939}
'''
rep("</style>",css+"</style>")
rep('    <p class="pie">Valores con materiales y mano de obra. El material del deck se envía junto con el material restante de la cabaña.</p>\n',
    '    <p class="pie">Valores con materiales y mano de obra. El material del deck se envía junto con el material restante de la cabaña.</p>\n    <a class="bpdf" id="bpdf" href="propuesta.pdf" download="Deck_de_avistamiento_propuesta.pdf">Descargar propuesta en PDF</a>\n')
rep('<body>','<body data-raiz="./" data-ver="">')
js='''
/* Versiones aprobadas: pestañas al pie de la portada (desde 2 versiones). ?demo muestra 8 de prueba */
(function(){
  var raiz=document.body.dataset.raiz||'./',esta=document.body.dataset.ver||'';
  function pinta(L){var demo=/[?&]demo\\b/.test(location.search);
    if(demo)L=[8,7,6,5,4,3,2,1].map(function(n){return {n:n,ruta:n===8?'':'#v'+n};});
    if(!L||L.length<2)return;
    L=L.slice().sort(function(a,b){return b.n-a.n;});
    var cub=document.querySelector('.cubierta'),ul=document.createElement('ul');ul.className='vers';
    var act=demo?(location.hash.replace('#v','')||'8'):(esta||String(L[0].n));
    L.forEach(function(v,i){var li=document.createElement('li'),a=document.createElement('a');a.textContent='V'+v.n;
      a.href=demo?(i?'?demo#v'+v.n:'?demo'):(raiz+(v.ruta||''));if(i===0)a.classList.add('vig');if(String(v.n)===String(act))a.classList.add('on');
      if(demo)a.addEventListener('click',function(e){e.preventDefault();history.replaceState(null,'',a.href);[].forEach.call(ul.querySelectorAll('a'),function(x){x.classList.toggle('on',x===a);});});
      li.appendChild(a);ul.appendChild(li);});
    cub.appendChild(ul);cub.classList.add('con-vers');
    if(!demo&&esta&&String(L[0].n)!==esta){var d=document.createElement('div');d.className='aviso-ver';d.innerHTML='Estás viendo la V'+esta+', una versión anterior.<a href="'+raiz+'">Ver la vigente</a>';document.body.insertBefore(d,document.body.firstChild);}}
  fetch(raiz+'versiones.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():{versiones:[]};}).then(function(d){pinta(d.versiones);}).catch(function(){pinta([]);});
})();
'''
rep("</script>\n</body>",js+"</script>\n</body>")
open(P,'w').write(s)
json.dump({"versiones":[{"n":1,"ruta":"","fecha":"2026-11-29"}]},open('versiones.json','w'),ensure_ascii=False,indent=1)
