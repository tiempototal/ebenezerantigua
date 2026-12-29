/* Portada del blog: categorías y buscador (blog + enseñanzas). */
(function(){
var d=document,$=function(i){return d.getElementById(i)},nav=d.querySelector('header.nav'),cas=[].slice.call(d.querySelectorAll('.ca'));
function ir(e){scrollTo({top:e.getBoundingClientRect().top+scrollY-nav.offsetHeight,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
/* un destacado con fecha pasa al final cuando su día ya pasó */
var dg=d.querySelector('.dg');dg.querySelectorAll('[data-hasta]').forEach(function(a){if(new Date()>new Date(a.dataset.hasta+'T23:59:59-06:00'))dg.appendChild(a)});
/* cada grupo muestra 12 artículos; si hay más, un botón los abre */
d.querySelectorAll('.rj[data-max]').forEach(function(r){var x=[].slice.call(r.children,+r.dataset.max);if(!x.length)return;x.forEach(function(a){a.hidden=true});
var b=d.createElement('button');b.type='button';b.className='mas';b.textContent='Ver '+x.length+' más';b.onclick=function(){x.forEach(function(a){a.hidden=false});b.remove();x[0].focus({preventScroll:true})};r.after(b)});
/* buscador */
var q=$('bq'),res=$('resultados'),tem=$('temas'),rs=$('rs'),bc=$('bc'),B=JSON.parse($('bd').textContent),ens=null,pide=false,t;
function marca(a){cas.forEach(function(x){x===a?x.setAttribute('aria-current','true'):x.removeAttribute('aria-current')})}
function limpia(){q.value='';marca();res.hidden=true;tem.hidden=false}
/* categoría: muestra solo sus artículos, con la misma tarjeta */
cas.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var c=a.dataset.c;limpia();if(!c){ir($(a.hash.slice(1)));return}
var o=B.filter(function(p){return p.c===c});marca(a);tem.hidden=true;res.hidden=false;rs.className='rj';bc.textContent=a.querySelector('b').textContent+': '+o.length+' artículos';
rs.innerHTML=o.map(function(p){return'<a class="pt" href="'+esc(p.u)+'"><span class="ph"><img src="'+esc(p.i)+'" alt=""></span><small>'+esc(p.g)+'</small><h3>'+esc(p.t)+'</h3></a>'}).join('');ir(d.querySelector('.cs'))})});
$('todo').addEventListener('click',function(){limpia();ir($('articulos'))});
function norm(x){return(x||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
function esc(x){return String(x).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function prep(p){p.a=norm(p.t+' '+p.g);p.h=p.a+' '+norm(p.e);return p}B.forEach(prep);
function traer(){if(pide)return;pide=true;fetch('/ensenanzas/buscar.json').then(function(r){return r.json()}).then(function(D){ens=D.map(function(p){return prep({t:p.t,u:'/ensenanzas/'+p.s+'/',g:'Prédica, '+p.p,e:p.g+' '+p.e,v:1})});if(q.value)ver()}).catch(function(){pide=false})}
function fila1(p){var m=p.i?'<img src="'+esc(p.i)+'" alt="" loading="lazy">':p.v?'<svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg>':esc(p.n);return'<a href="'+esc(p.u)+'"><span class="mi" aria-hidden="true">'+m+'</span><span><b>'+esc(p.t)+'</b><small>'+esc(p.g)+'</small></span></a>'}
function ver(){var w=norm(q.value).split(/\s+/).filter(Boolean);if(!w.length){limpia();return}marca();rs.className='rs';
var o=B.concat(ens||[]).filter(function(p){return w.every(function(x){return p.h.indexOf(x)>-1})}).map(function(p,i){return{p:p,i:i,k:w.every(function(x){return p.a.indexOf(x)>-1})?0:1}}).sort(function(a,b){return a.k-b.k||a.i-b.i});
res.hidden=false;tem.hidden=true;rs.innerHTML=o.slice(0,40).map(function(x){return fila1(x.p)}).join('');
bc.textContent=o.length?(o.length===1?'1 resultado':o.length+' resultados'+(o.length>40?', aquí van los primeros 40':'')):'No encontramos nada con esas palabras. Prueba con una sola, como oración o ayuno.'}
q.addEventListener('focus',traer,{once:true});
q.addEventListener('input',function(){traer();clearTimeout(t);t=setTimeout(ver,120)});
q.addEventListener('keydown',function(e){if(e.key==='Enter'&&q.value.trim()){ver();ir(res);q.blur()}if(e.key==='Escape'){q.value='';ver()}});
}());
