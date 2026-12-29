/* Portada del blog: tema activo, destacado con fecha y buscador (blog + enseñanzas). */
(function(){
var d=document,$=function(i){return d.getElementById(i)},nav=d.querySelector('header.nav'),bm=d.querySelector('.bm');
function alto(){d.documentElement.style.setProperty('--navh',nav.offsetHeight+'px')}alto();addEventListener('resize',alto);
/* un destacado con fecha deja de ser el principal al pasar su día */
var dg=d.querySelector('.dg');dg.querySelectorAll('[data-hasta]').forEach(function(a){if(new Date()>new Date(a.dataset.hasta+'T23:59:59-06:00'))dg.appendChild(a)});
/* tema activo */
var ls=[].slice.call(bm.querySelectorAll('a')),fila=bm.firstElementChild;
if('IntersectionObserver'in window){var io=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting){ls.forEach(function(a){if(a.hash==='#'+x.target.id){a.classList.remove('on');a.removeAttribute('aria-current')}});return}ls.forEach(function(a){var on=a.hash==='#'+x.target.id;a.classList.toggle('on',on);if(on){a.setAttribute('aria-current','true');fila.scrollTo({left:a.offsetLeft-fila.clientWidth/2+a.offsetWidth/2,behavior:'smooth'})}else a.removeAttribute('aria-current')})})},{rootMargin:'-35% 0px -60% 0px'});
ls.forEach(function(a){var s=$(a.hash.slice(1));s&&io.observe(s);a.addEventListener('click',function(){if(q.value){q.value='';ver()}})})}
/* buscador */
var q=$('bq'),res=$('resultados'),tem=$('temas'),rs=$('rs'),bc=$('bc'),B=JSON.parse($('bd').textContent),ens=null,pide=false,t;
function norm(x){return(x||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
function esc(x){return String(x).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function prep(p){p.a=norm(p.t+' '+p.g);p.h=p.a+' '+norm(p.e);return p}B.forEach(prep);
function traer(){if(pide)return;pide=true;fetch('/ensenanzas/buscar.json').then(function(r){return r.json()}).then(function(D){ens=D.map(function(p){return prep({t:p.t,u:'/ensenanzas/'+p.s+'/',g:'Prédica, '+p.p,e:p.g+' '+p.e,v:1})});if(q.value)ver()}).catch(function(){pide=false})}
function fila1(p){var m=p.i?'<img src="'+esc(p.i)+'" alt="" loading="lazy">':p.v?'<svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg>':esc(p.n);return'<a href="'+esc(p.u)+'"><span class="mi" aria-hidden="true">'+m+'</span><span><b>'+esc(p.t)+'</b><small>'+esc(p.g)+'</small></span></a>'}
function ver(){var w=norm(q.value).split(/\s+/).filter(Boolean);if(!w.length){res.hidden=true;tem.hidden=false;return}
var o=B.concat(ens||[]).filter(function(p){return w.every(function(x){return p.h.indexOf(x)>-1})}).map(function(p,i){return{p:p,i:i,k:w.every(function(x){return p.a.indexOf(x)>-1})?0:1}}).sort(function(a,b){return a.k-b.k||a.i-b.i});
res.hidden=false;tem.hidden=true;rs.innerHTML=o.slice(0,40).map(function(x){return fila1(x.p)}).join('');
bc.textContent=o.length?(o.length===1?'1 resultado':o.length+' resultados'+(o.length>40?', aquí van los primeros 40':'')):'No encontramos nada con esas palabras. Prueba con una sola, como oración o ayuno.'}
q.addEventListener('focus',traer,{once:true});
q.addEventListener('input',function(){traer();clearTimeout(t);t=setTimeout(ver,120)});
q.addEventListener('keydown',function(e){if(e.key==='Enter'&&q.value.trim()){ver();var y=res.getBoundingClientRect().top+scrollY-nav.offsetHeight-bm.offsetHeight;scrollTo({top:y,behavior:'smooth'});q.blur()}if(e.key==='Escape'){q.value='';ver()}});
}());
