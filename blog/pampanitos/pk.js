/* Pampanitos: interacciones compartidas (la animación inicial es solo CSS). Todo el texto ya está en el HTML. */
(function(){
var d=document,$=function(s,r){return[].slice.call((r||d).querySelectorAll(s))};
// aparecer al hacer scroll
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});$('.pk-r').forEach(function(x){io.observe(x)})}else{$('.pk-r').forEach(function(x){x.classList.add('in')})}
// la plantita: tocar los pasos (avanza sola hasta que el niño toque)
$('.pk-steps').forEach(function(c){var n=1,touched=false,t;function go(k){n=k;c.setAttribute('data-step',k);$('.pk-pill',c).forEach(function(b,i){b.setAttribute('aria-pressed',i+1===k)})}
$('.pk-pill',c).forEach(function(b,i){b.addEventListener('click',function(){touched=true;clearInterval(t);go(i+1)})});
if('IntersectionObserver' in window){new IntersectionObserver(function(es,o){if(es[0].isIntersecting){o.disconnect();t=setInterval(function(){if(touched)return clearInterval(t);go(n%3+1)},4200)}},{threshold:.5}).observe(c)}go(1)});
// juego de palabras
$('.pk-game').forEach(function(g){var ws=$('.pk-wd',g),need=ws.filter(function(w){return w.dataset.ok==='1'}).length,got=0,grapes=$('.pk-vine i',g),msg=$('.pk-vine em',g)[0];
ws.forEach(function(w){w.addEventListener('click',function(){if(w.classList.contains('ok'))return;
if(w.dataset.ok==='1'){w.classList.add('ok');if(grapes[got])grapes[got].classList.add('on');got++;if(got>=need&&msg)msg.textContent='¡Hablas con gracia!'}
else{w.classList.remove('tr');void w.offsetWidth;w.classList.add('tr');var s=w.querySelector('small');if(s)s.hidden=false}})})});
// versículo: esconder palabras
$('.pk-verse').forEach(function(v){var sp=$('.pk-vw span',v),b=$('.pk-btn',v)[0],h=false;if(!b)return;
b.addEventListener('click',function(){h=!h;sp.forEach(function(s,i){s.classList.toggle('hid',h&&i%2===1)});b.textContent=h?'Muéstralas otra vez':'Escóndelas y repite'})});
// vasito: girar la carita
$('.pk-cupb').forEach(function(b){var f=['😊','😄','🥰','😁'],k=0,e=$('text',b)[0];b.addEventListener('click',function(){b.classList.remove('spin');void b.offsetWidth;b.classList.add('spin');k=(k+1)%f.length;setTimeout(function(){if(e)e.textContent=f[k]},280)})});
})();
