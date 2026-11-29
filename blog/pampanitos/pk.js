/* Pampanitos: interacciones compartidas (la animación inicial es solo CSS). Todo el texto ya está en el HTML. */
(function(){
var d=document,$=function(s,r){return[].slice.call((r||d).querySelectorAll(s))};
// aparecer al hacer scroll
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});$('.pk-r').forEach(function(x){io.observe(x)})}else{$('.pk-r').forEach(function(x){x.classList.add('in')})}
// la plantita: tocar los pasos (avanza sola hasta que el niño toque)
$('.pk-steps').forEach(function(c){var n=1,touched=false,t;function go(k){n=k;c.setAttribute('data-step',k);$('.pk-pill',c).forEach(function(b,i){b.setAttribute('aria-pressed',i+1===k)})}
$('.pk-pill',c).forEach(function(b,i){b.addEventListener('click',function(){touched=true;clearInterval(t);go(i+1)})});
if('IntersectionObserver' in window){new IntersectionObserver(function(es,o){if(es[0].isIntersecting){o.disconnect();t=setInterval(function(){if(touched)return clearInterval(t);go(n%3+1)},4200)}},{threshold:.5}).observe(c)}go(1)});
// voz de Pampanito: lee en voz alta (español latino) la introducción de la clase; no abre YouTube
(function(){var sy=window.speechSynthesis,box=$('.pk-intro')[0];if(!box||!sy||!window.SpeechSynthesisUtterance)return;
var b=$('.pk-play',box)[0],tx=$('.pk-itx',box)[0],lab=$('span',b)[0];if(!b||!tx)return;b.hidden=false;
var on=false,pref=['es-MX','es-419','es-US','es-CO','es-AR','es-CL','es-PE','es-VE','es-GT','es-HN','es-SV','es-NI','es-CR','es-PA','es-DO','es-EC','es-UY','es-PY','es-BO','es-CU'];
function pick(){var vs=sy.getVoices()||[],i,k,v;for(i=0;i<pref.length;i++){for(k=0;k<vs.length;k++){v=vs[k];if(v.lang&&v.lang.replace('_','-').toLowerCase()===pref[i].toLowerCase())return v}}
for(k=0;k<vs.length;k++){v=vs[k];if(v.lang&&/^es/i.test(v.lang)&&!/es-ES/i.test(v.lang.replace('_','-')))return v}
for(k=0;k<vs.length;k++){v=vs[k];if(v.lang&&/^es/i.test(v.lang))return v}return null}
function stop(){on=false;try{sy.cancel()}catch(e){}b.setAttribute('aria-pressed','false');lab.textContent='Escucha a Pampanito';box.classList.remove('talk')}
function say(){var parts=tx.textContent.match(/[^.!?¡¿]+[.!?]*|[¡¿][^.!?]*[.!?]*/g)||[tx.textContent],v=pick(),n=0;on=true;b.setAttribute('aria-pressed','true');lab.textContent='Pampanito habla… toca para parar';box.classList.add('talk');
parts=parts.map(function(x){return x.trim()}).filter(function(x){return x.length>1});
(function next(){if(!on)return;if(n>=parts.length){stop();return}var u=new SpeechSynthesisUtterance(parts[n++]);u.lang=v&&v.lang?v.lang:'es-MX';if(v)u.voice=v;u.rate=.92;u.pitch=1.12;u.onend=next;u.onerror=function(){if(on)stop()};sy.speak(u)})()}
b.addEventListener('click',function(){if(on){stop();return}try{sy.cancel()}catch(e){}if(!sy.getVoices().length&&sy.addEventListener){var go=function(){sy.removeEventListener('voiceschanged',go);if(!on)say()};sy.addEventListener('voiceschanged',go);setTimeout(function(){sy.removeEventListener('voiceschanged',go);if(!on)say()},400);return}say()});
window.addEventListener('pagehide',stop)})();
// versículo: esconder palabras
$('.pk-verse').forEach(function(v){var sp=$('.pk-vw span',v),b=$('.pk-btn',v)[0],h=false;if(!b)return;
b.addEventListener('click',function(){h=!h;sp.forEach(function(s,i){s.classList.toggle('hid',h&&i%2===1)});b.textContent=h?'Muéstralas otra vez':'Escóndelas y repite'})});
})();
