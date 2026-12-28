/* Artículos libres del blog: animaciones al entrar en pantalla, listas, pestañas, guías, avisos con fecha y videos */
(function(){var d=document;d.documentElement.classList.add('js');
function q(s,c){return [].slice.call((c||d).querySelectorAll(s))}
var rv=q('.rv');
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{threshold:.15});rv.forEach(function(x){io.observe(x)})}else rv.forEach(function(x){x.classList.add('on')});
/* listas para marcar */
q('.prep').forEach(function(p){var ch=q('input',p),n=ch.length;function c(){var k=ch.filter(function(x){return x.checked}).length;p.querySelector('.cnt i').style.width=k/n*100+'%';p.querySelector('.cnt em').textContent=k+' de '+n}ch.forEach(function(x){x.addEventListener('change',c)});c()});
/* pestañas (y la mano de los cinco ministerios, que usa las mismas) */
q('.tabs').forEach(function(t){var b=q('[role=tab]',t),p=q('[role=tabpanel]',t),g=t.parentNode.classList.contains('man')?q('g[data-i]',t.parentNode):[];
function ver(i,f){b.forEach(function(x,k){x.setAttribute('aria-selected',k===i);x.tabIndex=k===i?0:-1;p[k].hidden=k!==i});g.forEach(function(x){x.classList.toggle('on',+x.getAttribute('data-i')===i)});if(f)b[i].focus()}
b.forEach(function(x,i){x.addEventListener('click',function(){ver(i)});x.addEventListener('keydown',function(e){var s={ArrowRight:1,ArrowLeft:-1}[e.key];if(s){e.preventDefault();ver((i+s+b.length)%b.length,1)}})});
g.forEach(function(x){x.addEventListener('click',function(){ver(+x.getAttribute('data-i'))})});ver(0)});
/* guía de una tarjeta a la vez */
q('.guia').forEach(function(g){var l=q('li',g),i=0,a=g.querySelector('.an'),s=g.querySelector('.sg'),n=g.querySelector('.gb span');function v(){l.forEach(function(x,k){x.classList.toggle('on',k===i)});a.disabled=!i;s.textContent=i===l.length-1?'Empezar de nuevo':'Siguiente';n.textContent=i+1+' de '+l.length}a.addEventListener('click',function(){if(i){i--;v()}});s.addEventListener('click',function(){i=(i+1)%l.length;v()});v()});
q('.lam2').forEach(function(l){l.addEventListener('click',function(){l.setAttribute('aria-pressed',l.getAttribute('aria-pressed')!=='true')})});
/* copiar un versículo */
q('.cop').forEach(function(b){if(!navigator.clipboard){b.hidden=true;return}var t=b.textContent;b.addEventListener('click',function(){navigator.clipboard.writeText(b.getAttribute('data-c')).then(function(){b.textContent='Copiado';setTimeout(function(){b.textContent=t},1800)})})});
/* avisos con la próxima fecha, hora de Guatemala (UTC-6) */
var av=d.querySelector('.prox[data-prox]');if(av){var M='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' '),g=new Date(Date.now()-216e5),y=g.getUTCFullYear(),m=g.getUTCMonth(),h=g.getUTCDate(),k=av.getAttribute('data-prox'),f,t;
if(k==='cena'){var pd=function(y,m){var f=new Date(Date.UTC(y,m,1,11));f.setUTCDate(1+(7-f.getUTCDay())%7);return f};f=pd(y,m);if(f<g)f=pd(y,m+1);t='Próxima Santa Cena: domingo '+f.getUTCDate()+' de '+M[f.getUTCMonth()]}
if(k==='jueves'){f=new Date(Date.UTC(y,m,h,20));f.setUTCDate(h+(4-f.getUTCDay()+7)%7);if(f<g)f.setUTCDate(f.getUTCDate()+7);t=f.getUTCMonth()===11&&f.getUTCDate()===31?'':'Próximo discipulado: jueves '+f.getUTCDate()+' de '+M[f.getUTCMonth()]}
if(k==='domingo'){f=new Date(Date.UTC(y,m,h,11));f.setUTCDate(h+(7-f.getUTCDay())%7);if(f<g)f.setUTCDate(f.getUTCDate()+7);t='Próximo servicio: domingo '+f.getUTCDate()+' de '+M[f.getUTCMonth()]}
if(k==='31dic'){f=new Date(Date.UTC(y,11,31));var n=Math.round((f-Date.UTC(y,m,h))/864e5);t=n===0?'La Proclama Profética es hoy, 31 de diciembre':n===1?'La Proclama Profética es mañana, 31 de diciembre':n<61?'Faltan '+n+' días para la Proclama Profética':''}
if(f&&t){av.querySelector('.dia').innerHTML=f.getUTCDate()+'<small>'+M[f.getUTCMonth()].slice(0,3)+'</small>';av.querySelector('b').textContent=t}}
/* el video se abre dentro de la página solo cuando lo piden */
if(/(^|\.)ebenezerantigua\.com$/.test(location.hostname))q('.oir').forEach(function(a){a.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey)return;e.preventDefault();var o=d.querySelector('.yt');if(o)o.remove();var v=d.createElement('div');v.className='yt';v.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+a.dataset.v+'?autoplay=1&playsinline=1&start='+a.dataset.t+'" title="Video de la prédica" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe>';a.closest('.ct,.vr').appendChild(v)})});
})();
