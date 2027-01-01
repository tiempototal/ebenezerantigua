#!/usr/bin/env python3
"""Artículos libres del blog (los que no son la página de una prédica).
Uso:  python3 _tools/articulo.py <slug> [<slug>...]   |   python3 _tools/articulo.py todos
Cada artículo está en _registro/libres/<slug>.py y sale de prédicas ya publicadas (_registro/datos).
Escribe blog/<slug>/index.html, corrige las tarjetas que lo anuncian en otras páginas y muestra avisos:
  CITA    la frase no es literal en la prédica (no genera la página)
  FRASE   texto entre «» que no aparece en las prédicas usadas ni en sus versículos
  REDACCION  señal de texto en serie (revisar.py)
Con RAIZ=True en la ficha es una página de la iglesia (jóvenes, horarios…): se escribe en /<slug>/, sin fecha ni «Blog».
Al final rehace la portada del blog (portada_blog.py).
Volver a ejecutarlo da el mismo resultado."""
import sys,re,json,html,glob,os
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(AQUI)+'/';sys.path.insert(0,AQUI)
import articulo_dibujos as dib
from revisar import SENALES
U='https://ebenezerantigua.com/'
V='4'                       # subir cuando cambien blog/articulo.css o blog/articulo.js
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
NUM='cero una dos tres cuatro cinco seis siete ocho nueve'.split()
FOTOS={'Profeta Hugo García':('hugo-azul.jpg','50% 20%'),'Pastor Rodrigo Ordóñez':('rodrigo-hd.jpg','50% 20%'),'Pastora Débora de García':('debora-hd.jpg','50% 12%'),'Anciano José Carlos Méndez':('mendez-hd.jpg','50% 15%'),'Anciano Estuardo Soto':('cruz-hd.jpg','30% 12%')}
AVISOS={'cena':('1','dom','Santa Cena: primer domingo de cada mes','9:00 am en Jocotenango. Ver horarios','index.html#horarios'),
 'jueves':('7','pm','Discipulados en casas, todos los jueves','7:00 a 8:00 pm, en seis zonas de Sacatepéquez. Ver zonas','discipulado-en-casas-sacatepequez/'),
 'domingo':('9','am','Servicio de los domingos','Oración 8:30 am y servicio 9:00 am, en Jocotenango. Ver horarios','index.html#horarios'),
 'sabado':('5:30','pm','Reunión de jóvenes, todos los sábados','5:30 pm en Jocotenango. Cómo llegar','iglesia-en-jocotenango/#como-llegar'),
 '31dic':('31','dic','Proclama Profética: cada 31 de diciembre','El lugar y los detalles se publican en nuestras redes. Ver Telegram','https://t.me/EbenezerAntigua')}
E_=html.escape
plano=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<svg.*?</svg>|<[^>]+>',' ',x,flags=re.S))).strip()
def mmss(t): h,m,s=t//3600,t%3600//60,t%60; return f'{h}:{m:02}:{s:02}' if h else f'{m}:{s:02}'
def fecha(s): y,m,d=s.split('-'); return f'{int(d)} de {MES[int(m)-1]} de {y}'

class Articulo:
    def __init__(s,slug):
        s.slug=slug; s.D={}; s.n=0
        marca=lambda f:lambda *a:'\x01'+f(*a)+'\x02'   # marca cada pieza para revisar el hilo; se quita al armar la página
        g={k:marca(getattr(s,k)) for k in 'cita dos compara pasos escalera versos pestanas mano guia linea libros lampara barras dibujo mapa'.split()}
        src=open(R+f'_registro/libres/{slug}.py',encoding='utf-8').read()
        m=re.search(r'^FUENTES=(\[.*?^\])',src,re.S|re.M); s.F=eval(m[1])
        for k,sl,_ in s.F: s.D[k]=json.load(open(R+f'_registro/datos/{sl}.json',encoding='utf-8'))
        exec(compile(src,slug+'.py','exec'),g); s.g=g
    # --- fuentes ---
    def ruta(s,k): d=s.D[k]; return {'blog':'blog/'}.get(d['cat'],'ensenanzas/')+d['slug']+'/'
    def tit(s,k):
        t=s.D[k]['title']; return ': '.join(t.split(': ')[:2]) if t.startswith('Clase ') else t
    def quien(s,k):
        d=s.D[k]; return d['speaker'] if d['speaker']!='Ebenezer Antigua' else ('Discipulado de Servidores' if d['cat']=='discipulado' else 'Clase de Doctrina Básica')
    def _oir(s,k,t): i=s.D[k]['id']; return f'<a class="oir" data-v="{i}" data-t="{t}" href="https://www.youtube.com/watch?v={i}&amp;t={t}s" target="_blank" rel="noopener"><i aria-hidden="true"></i>Oírlo en {mmss(t)}</a>'
    def _literal(s,k,t,txt):
        d=s.D[k]; src=[x['txt'] for x in d.get('momentos',[])+d.get('citas',[]) if x['t']==t]
        if not any(txt in x for x in src): sys.exit(f'CITA no literal en {s.slug}: {k} {t}: {txt[:70]}')
    def cita(s,k,t,txt):
        s._literal(k,t,txt); w=s.quien(k); ph=FOTOS.get(w)
        im=f'<img src="../../fotos/{ph[0]}" alt="{w}" width="52" height="52" loading="lazy" style="object-position:{ph[1]}">' if ph else ''
        return f'<figure class="ct rv"><blockquote>{E_(txt[0].upper()+txt[1:],False)}</blockquote><figcaption>{im}<span><b>{w}</b><a href="../../{s.ruta(k)}">{E_(s.tit(k))}</a></span>{s._oir(k,t)}</figcaption></figure>'
    # --- componentes ---
    def dos(s,*it): return '<div class="dos">'+''.join(f'<div class="el rv">{dib.D.get(d,"")}<h3>{h}</h3>'+(f'<p class="es">{e}</p>' if e else '')+f'<p>{t}</p>'+(f'<small>{r}</small>' if r else '')+'</div>' for d,h,e,t,r in it)+'</div>'
    def compara(s,a,b,*fs): return f'<table class="cmp rv"><thead><tr><td></td><th scope="col">{a}</th><th scope="col">{b}</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{q}</th><td data-l="{a}">{x}</td><td data-l="{b}">{y}</td></tr>' for q,x,y in fs)+'</tbody></table>'
    def pasos(s,*it): return '<ol class="pas">'+''.join(f'<li><b>{t}</b>{x}</li>' for t,x in it)+'</ol>'
    def escalera(s,*it): n=len(it); return '<ol class="esc rv">'+''.join(f'<li{" class=top" if i==1 else ""} style="--i:{n-i+1};--n:{n}"><b>{t}</b>{x}</li>' for i,(t,x) in enumerate(it,1))+'</ol>'
    def versos(s,*it):
        """(referencia, texto del versículo o '', explicación, clave de la prédica o None, segundo o None)"""
        o=''
        for ref,tx,ex,k,t in it:
            bt=(f'<button class="cop" type="button" data-c="{E_("«"+tx+"» "+ref)}">Copiar</button>' if tx else '')+(s._oir(k,t) if t else '')
            o+=f'<div class="vr rv"><h3>{ref}</h3>'+(f'<p class="tx">«{tx}»</p>' if tx else '')+f'<p>{ex}</p>'+(f'<div class="bt">{bt}</div>' if bt else '')+'</div>'
        return f'<div class="vrs">{o}</div>'
    def pestanas(s,*it):
        s.n+=1;n=s.n
        return '<div class="tabs"><div class="tl" role="tablist">'+''.join(f'<button type="button" role="tab" id="t{n}-{i}" aria-controls="p{n}-{i}">{b}</button>' for i,(b,_,_) in enumerate(it))+'</div>'+''.join(f'<div class="tp2" role="tabpanel" id="p{n}-{i}" aria-labelledby="t{n}-{i}"><h3>{h}</h3>{x}</div>' for i,(_,h,x) in enumerate(it))+'</div>'
    def mano(s,*it): return f'<div class="man">{dib.D["mano"]}{s.pestanas(*it)}</div>'
    def guia(s,*it): return '<div class="guia"><ol>'+''.join(f'<li><b>{t}</b>{x}</li>' for t,x in it)+'</ol><div class="gb"><button type="button" class="an">Atrás</button><button type="button" class="sg">Siguiente</button><span aria-live="polite"></span></div></div>'
    def linea(s,*it): return '<ol class="lin">'+''.join(f'<li><b>{t}</b>{x}'+(f'<br><small>{r}</small>' if r else '')+'</li>' for t,x,r in it)+'</ol>'
    def libros(s,*gr):
        o='';i=0
        for tit,partes in gr:
            o+=f'<div><h3>{tit}</h3><div class="es2" aria-hidden="true">'
            for c,_,n in partes:
                for _ in range(n): o+=f'<i style="--c:{c};--i:{i};height:{(72,88,64,96,80)[i%5]}%"></i>'; i+=1
            o+='</div><ul>'+''.join(f'<li style="--c:{c}">{n_}: {n}</li>' for c,n_,n in partes)+'</ul></div>'
        return f'<div class="l66 rv">{o}</div>'
    def lampara(s,a,b): return f'<button type="button" class="lam2" aria-pressed="false">{dib.D["lampara"]}<span class="a">{a}</span><span class="b">{b}</span></button>'
    def barras(s,*it): return '<ul class="bar3 rv">'+''.join(f'<li><b>{t}</b><span><i style="--w:{w}%"></i></span>{x}</li>' for w,t,x in it)+'</ul>'
    def dibujo(s,k,pie=''): return f'<figure class="dib rv">{dib.D[k]}'+(f'<figcaption>{pie}</figcaption>' if pie else '')+'</figure>'
    def mapa(s): return '<div class="mapa"><iframe title="Mapa de Ebenezer Antigua en Jocotenango, Sacatepéquez" src="https://www.google.com/maps?q=Ebenezer+Antigua+Jocotenango+Sacatepequez&amp;t=h&amp;z=17&amp;hl=es&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe><a class="cop" href="https://www.google.com/maps/search/?api=1&amp;query=Ebenezer+Antigua+Jocotenango" target="_blank" rel="noopener">Abrir en Google Maps</a></div>'
    # --- página ---
    def base(s):
        c=[sum(d['cat'] not in('blog','discipulado') for d in s.D.values()),sum(d['cat']=='blog' for d in s.D.values()),sum(d['cat']=='discipulado' for d in s.D.values())]
        p=[f'{n} {w}{"s" if n>1 else ""}' for n,w in zip(c,('prédica','clase','discipulado')) if n]
        return ' y '.join([', '.join(p[:-1]),p[-1]]) if len(p)>1 else p[0]
    def cuerpo(s):
        g=s.g; S=g['SECCIONES']; FAQ=g['PREGUNTAS']
        toc=''.join(f'<li><a href="#{i}">{c}</a></li>' for i,_,c,_ in S)+'<li><a href="#preguntas-frecuentes">Preguntas frecuentes</a></li><li><a href="#predicas">'+("Prédicas citadas" if g.get("RAIZ") else "Prédicas usadas")+'</a></li>'
        s.hilo=[]
        for i,_,_,b in S:
            if b.strip().startswith('\x01'): s.hilo.append(f'HILO {i}: la sección abre con una pieza, falta un párrafo antes')
            if re.search('\x02\\s*\x01',b): s.hilo.append(f'HILO {i}: dos piezas seguidas sin texto entre ellas')
            if b.strip().endswith('\x02'): s.hilo.append(f'HILO {i}: la sección termina en una pieza, falta el enlace con lo que sigue')
        secs=''.join(f'<section id="{i}"><h2>{h}</h2>{re.sub('[\x01\x02]','',b).strip()}</section>' for i,h,_,b in S)
        faq=''.join(f'<details{" open" if n==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for n,(q,a) in enumerate(FAQ))
        fu=''.join(f'<li><a href="../../{s.ruta(k)}"><b>{E_(s.tit(k))}</b><span>{s.quien(k)} · {fecha(s.D[k]["date"])}</span><em>{ap}</em></a></li>' for k,_,ap in s.F)
        av=''
        if g.get('AVISO'):
            n,m,b,x,u=AVISOS[g['AVISO']]; ex=u.startswith('http')
            av=f'<a class="prox" data-prox="{g["AVISO"]}" href="{u if ex else "../../"+u}"'+(' target="_blank" rel="noopener"' if ex else '')+f'><span class="dia" aria-hidden="true">{n}<small>{m}</small></span><span><b>{b}</b><span>{x}</span></span></a>'
        return f'''<aside class="tocs" aria-label="Índice del artículo"><nav class="toc" aria-label="Contenido"><b>En esta página</b><ol>{toc}</ol><div class="tp"><span><i></i></span><small><em>0%</em> leído</small></div></nav></aside>
<article><p class="lead">{g["LEAD"]}</p>{av}{secs}
<section id="preguntas-frecuentes"><h2>Preguntas frecuentes</h2>{faq}</section>
<section id="predicas"><h2>{"Las prédicas que citamos" if g.get("RAIZ") else "De dónde sale este artículo"}</h2><p>{g.get("ORIGEN") or "Son enseñanzas de nuestra iglesia, y cada una tiene su video."}</p><ol class="fu">{fu}</ol></section></article>
'''
    def generar(s):
        g=s.g; t=open(AQUI+'/plantilla-articulo.html',encoding='utf-8').read(); b=s.cuerpo(); txt=plano(b); W=len(txt.split())
        w,h=Image.open(R+g['FOTO']).size; raiz=g.get('RAIZ'); pg=U+('' if raiz else 'blog/')+s.slug+'/'; ig={'@id':U+'#church'}
        ld=json.load(open(AQUI+'/plantilla-articulo.json',encoding='utf-8'))+[
         {'@type':'Article','@id':pg+'#page','url':pg,'headline':g['TITULO'],'name':g['TITULO'],'description':g['DESC'],'inLanguage':'es-GT','datePublished':g['PUBLICADO'],'dateModified':g['MODIFICADO'],'image':U+g['FOTO'],'isPartOf':{'@id':U+'#website'},'author':ig,'publisher':ig,'mainEntityOfPage':pg,'about':g['CLAVE'],'keywords':g['CLAVE'],'wordCount':W,'isBasedOn':[U+s.ruta(k) for k in s.D]},
         {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(n,u) in enumerate([('Inicio',U),('Blog',U+'blog/'),(g['TITULO'],pg)],1)]},
         {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':plano(q),'acceptedAnswer':{'@type':'Answer','text':plano(a)}} for q,a in g['PREGUNTAS']]}]
        if raiz:   # página de la iglesia, no artículo
            a=ld[-3]; a['@type']='WebPage'; [a.pop(k) for k in ('wordCount','isBasedOn','keywords')]; a['about']=ig
            ld[-2]['itemListElement']=[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(n,u) in enumerate([('Inicio',U),(g['TITULO'],pg)],1)]
        r=dict(V=V,SLUG=s.slug,TITULO=E_(g['TITULO']),DESC=E_(g['DESC']),SECCION=g['SECCION'],PUBLICADO=g['PUBLICADO'],MODIFICADO=g['MODIFICADO'],FOTO=g['FOTO'],W=w,H=h,ALT=E_(g['ALT']),POS=g.get('POS','50% 50%'),MIN=max(2,round(W/200)),BASE=s.base(),CUERPO=b,SIGUE=''.join(tarjeta(u) for u in g['SIGUE']),
          LD=json.dumps({'@context':'https://schema.org','@graph':ld},ensure_ascii=False).replace('</','<\\/'))
        t=re.sub(r'@@(\w+)@@',lambda m:str(r[m[1]]),t)
        if raiz:
            t=t.replace(U+f'blog/{s.slug}/',pg).replace('../../','../').replace('content="article"','content="website"')
            t=re.sub(r'<meta property="article:[^>]*>','',t); t=t.replace('<a href="../blog/">Blog</a><span>','<span>',1)
            t=re.sub(r'<div class="meta">.*?</div>','<div class="meta"><span>Ebenezer Antigua, La Vid Verdadera</span><span>·</span><span>Jocotenango, Sacatepéquez</span></div>',t,count=1,flags=re.S)
            if g.get('PROP'): t=t.replace('style="--pos:','style="aspect-ratio:'+g['PROP']+';--pos:',1)
            t=t.replace('Índice del artículo','Índice de la página')
        d=R+('' if raiz else 'blog/')+s.slug; os.makedirs(d,exist_ok=True); open(d+'/index.html','w',encoding='utf-8').write(t)
        s.avisos(b,W)
    def avisos(s,b,W):
        g=s.g; av=list(s.hilo)
        propio=re.sub(r'<blockquote>.*?</blockquote>|<p class="tx">.*?</p>|<ol class="fu">.*?</ol>|<svg.*?</svg>','',b,flags=re.S)
        pp=[plano(x) for x in re.split(r'</?(?:p|li|td|th|h2|h3|summary|b|section|span)\b[^>]*>',propio)]; pp=[x for x in pp if x]+[g['DESC']]
        for x in pp:
            y=re.sub(r'«[^»]*»','',x)
            for n,rx,_ in SENALES:
                m=rx.search(y)
                if m: av.append(f'REDACCION {n}: {m[0]!r}')
            if len(x.split())>62: av.append(f'PARRAFO largo ({len(x.split())} palabras): {x[:60]}')
        nor=lambda x:re.sub(r'[^\wáéíóúñü ]','',x.lower())
        mar=nor(' '.join(plano(json.dumps(d,ensure_ascii=False)) for d in s.D.values()))
        for m in re.findall(r'«([^»]*)»',plano(b)):
            if nor(m).strip() not in mar: av.append(f'FRASE no hallada en las prédicas: «{m[:80]}»')
        if not 110<=len(g['DESC'])<=165: av.append(f'DESC de {len(g["DESC"])} caracteres')
        s.frases={' '.join(w[i:i+8]) for x in pp for w in [nor(x).split()] for i in range(len(w)-7)}
        print(f'{s.slug}: {W} palabras, {s.base()}'); [print('  ',x) for x in dict.fromkeys(av)]

def corta(x,n=105):
    if len(x)<=n: return x
    return x[:n].rsplit(' ',1)[0].rstrip(' ,;:')+'…'
def ficha(u):
    h=open(R+u+'index.html',encoding='utf-8').read(); g=lambda p:(re.search(p,h,re.S) or [0,''])[1]
    return g(r'<div class="eyebrow">(.*?)</div>'),re.sub('<[^>]+>','',g(r'<h1[^>]*>(.*?)</h1>')),g(r'name="description" content="([^"]*)"')
def tarjeta(u):
    if u=='ensenanzas/': e,t,x='Enseñanzas','Enseñanzas y prédicas','Video, resumen y versículos de cada enseñanza de Ebenezer Antigua.'
    else:
        p=R+'_registro/libres/'+u.strip('/').split('/')[-1]+'.py'
        if p and os.path.exists(p):
            c=open(p,encoding='utf-8').read(); v=lambda k:eval(re.search(rf'^{k}=(.*)$',c,re.M)[1]); e,t,x=v('SECCION'),v('TITULO'),v('DESC')
        else: e,t,x=ficha(u)
    return f'<a class="rc" href="../../{u}"><small>{e or "Iglesia"}</small><b>{t}</b><span>{corta(html.unescape(x))}</span></a>'
def tarjetas_ajenas(slugs):
    """Actualiza la descripción de estos artículos en las tarjetas de las demás páginas."""
    n=0
    for f in glob.glob(R+'**/index.html',recursive=True):
        t0=t=open(f,encoding='utf-8',newline='').read()
        for sl in slugs:
            if f'/{sl}/"' not in t and f'"{sl}/' not in t: continue
            x=corta(re.search(r'<span>(.*)</span>',tarjeta(f'blog/{sl}/'))[1])
            t=re.sub(rf'(<a class="rc" href="(?:[./]*blog/|[./]*|/blog/)?{sl}/"[^>]*><small>[^<]*</small><b>[^<]*</b><span>)[^<]*(</span>)',lambda m:m[1]+x+m[2],t)
        if t!=t0: open(f,'w',encoding='utf-8',newline='').write(t); n+=1
    print('tarjetas actualizadas en',n,'páginas')
if __name__=='__main__':
    a=sys.argv[1:] or sys.exit(__doc__)
    if a==['todos']: a=sorted(os.path.basename(x)[:-3] for x in glob.glob(R+'_registro/libres/*.py'))
    H=[Articulo(x) for x in a]
    for x in H: x.generar()
    comun={f for f in set().union(*[x.frases for x in H]) if sum(f in y.frases for y in H)>4} if len(H)>4 else set()   # el texto fijo del formato
    for i,x in enumerate(H):
        for y in H[i+1:]:
            c=x.frases&y.frases-comun
            if len(c)>2: print(f'REPETIDO entre {x.slug} y {y.slug}: {sorted(c)[0]!r}')
    tarjetas_ajenas(a)
    import portada_blog; portada_blog.main()   # el artículo entra solo en la portada del blog
