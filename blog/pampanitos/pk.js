/* Pampanitos: interacciones compartidas (la animación inicial es solo CSS). Todo el texto ya está en el HTML. */
(function(){
var d=document,$=function(s,r){return[].slice.call((r||d).querySelectorAll(s))};
// aparecer al hacer scroll
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});$('.pk-r').forEach(function(x){io.observe(x)})}else{$('.pk-r').forEach(function(x){x.classList.add('in')})}
// la plantita: tocar los pasos (avanza sola hasta que el niño toque)
$('.pk-steps').forEach(function(c){var n=1,touched=false,t;function go(k){n=k;c.setAttribute('data-step',k);$('.pk-pill',c).forEach(function(b,i){b.setAttribute('aria-pressed',i+1===k)})}
$('.pk-pill',c).forEach(function(b,i){b.addEventListener('click',function(){touched=true;clearInterval(t);go(i+1)})});
if('IntersectionObserver' in window){new IntersectionObserver(function(es,o){if(es[0].isIntersecting){o.disconnect();t=setInterval(function(){if(touched)return clearInterval(t);go(n%3+1)},4200)}},{threshold:.5}).observe(c)}go(1)});
})();
