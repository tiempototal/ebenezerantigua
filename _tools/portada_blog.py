#!/usr/bin/env python3
"""Portada del blog (blog/index.html).
Uso:  python3 _tools/portada_blog.py      (articulo.py y nueva-ensenanza.py la ejecutan solos)
Toma los artículos de _registro/libres/, las clases de _registro/paginas.json y las escenas de Pampanitos.
Un artículo nuevo entra solo en su tema, de primero. Aquí se decide lo demás:
  DESTACADOS  las tres fotos grandes de arriba (no se repiten abajo); la primera es la principal
  HASTA       último día en que un destacado va de principal; después pasa al final sin tocar nada
  TEMAS       en qué grupo cae cada SECCION de las fichas, y su orden
Diseño en blog/portada.css y blog/portada.js: si cambian, subir V."""
import re,json,html,glob,os,sys
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(AQUI)+'/';sys.path.insert(0,AQUI)
from pk_escenas import ESCENAS
U='https://ebenezerantigua.com/';V='1'
DESTACADOS=['proclama-profetica','que-es-el-discipulado','ano-del-deleite-deleitarse-en-dios']
HASTA={'proclama-profetica':'2026-12-31'}
TEMAS=[
('oracion','Oración','Si nunca has orado, empieza por la guía sencilla.',['Oración'],['como-orar','oracion-de-la-manana','tipos-de-oracion']),
('santa-cena','Santa Cena','En nuestra iglesia la tomamos el primer domingo de cada mes.',['Santa Cena'],['que-es-la-santa-cena','como-se-celebra-la-santa-cena','versiculos-de-la-santa-cena']),
('vida-cristiana','Vida cristiana','Para los primeros pasos y también para los días que pesan.',['Vida cristiana','Versículos','Discipulado','Tema del año','Eventos'],['versiculos-de-animo','que-es-el-arrepentimiento','que-es-el-bautismo','que-es-la-santidad','como-renovar-la-mente','maldiciones-generacionales']),
('estudio-biblico','Estudio bíblico','Pasajes y temas que los pastores han explicado en más de una prédica.',['Estudio bíblico'],['los-yo-soy-de-jesus','la-vid-verdadera-juan-15','los-desiertos-espirituales','la-venida-del-senor','los-cinco-ministerios','tiempos-dificiles-segun-la-biblia','el-engano-segun-la-biblia','estudio-biblico-como-hacerlo']),
]
IGLESIA=['iglesia-cristiana-antigua-guatemala','iglesia-en-jocotenango','horarios-de-culto-antigua-guatemala','iglesia-para-jovenes-antigua-guatemala','discipulado-en-casas-sacatepequez','cultos-en-vivo']
e=lambda x:html.escape(html.unescape(str(x)),quote=True)

def fichas():
    F={}
    for f in sorted(glob.glob(R+'_registro/libres/*.py')):
        c=open(f,encoding='utf-8').read(); sl=os.path.basename(f)[:-3]
        v=lambda k,d=None:(lambda m:eval(m[1]) if m else d)(re.search(rf'^{k}=(.*)$',c,re.M))
        d=dict(slug=sl,t=v('TITULO'),s=v('SECCION'),d=v('DESC'),foto=v('FOTO'),pos=v('POS','50% 50%'),alt=v('ALT'),pub=v('PUBLICADO'),raiz=v('RAIZ',False))
        d['u']=('' if d['raiz'] else 'blog/')+sl+'/'
        p=R+d['u']+'index.html'
        if not os.path.exists(p): continue            # ficha sin página todavía
        m=re.search(r'(\d+) min de lectura',open(p,encoding='utf-8').read()); d['min']=m[1] if m else ''
        F[sl]=d
    return F

def mini(foto,ancho=640):
    """Copia ligera de la foto para las tarjetas; se rehace solo si cambió la original."""
    o=R+foto; n=os.path.dirname(foto)+'/m/'+os.path.basename(foto); marca=f'{os.path.getsize(o)}-{ancho}'.encode()
    if not(os.path.exists(R+n) and Image.open(R+n).info.get('comment')==marca):
        os.makedirs(os.path.dirname(R+n),exist_ok=True); im=Image.open(o).convert('RGB'); im.thumbnail((ancho,ancho*2),Image.LANCZOS)
        im.save(R+n,quality=80,optimize=True,progressive=True,comment=marca)
    w,h=Image.open(R+n).size
    return n,w,h

def img(d,grande=False,lazy=True,sizes='(max-width:900px) 46vw, 300px'):
    n,w,h=mini(d['foto']); W,H=Image.open(R+d['foto']).size
    if grande: ss=f' srcset="../{n} {w}w, ../{d["foto"]} {W}w" sizes="{sizes}"'
    else: ss=''
    return f'<img src="../{n}"{ss} alt="{e(d["alt"])}" width="{w}" height="{h}" style="object-position:{d["pos"]}"'+(' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"')+'>'

def partir(t):
    """«La vid verdadera (Juan 15): qué significa…» -> título y segunda línea."""
    a,_,b=t.partition(': ')
    return (a,b[:1].upper()+b[1:]) if b else (t,'')

def tarjeta(d,ancha):
    a,b=partir(d['t'])
    return (f'<a class="pt{" an" if ancha else ""}" href="../{d["u"]}"><span class="ph">{img(d)}</span><span class="tx"><h3>{e(a)}'
            +(f'<span class="vo">: </span><i>{e(b)}</i>' if b else '')+f'</h3><span class="de">{e(d["d"])}</span>'
            +(f'<small>{d["min"]} min de lectura</small>' if d['min'] else '')+'</span></a>')

def rejilla(L,vuelta=0):
    """Filas de 4 columnas siempre llenas: las tarjetas anchas ocupan dos y van alternando de lado."""
    faltan=-len(L)%4; n=len(L); anchas=set(); i=0; fila=vuelta
    while faltan and i<n:
        if n-i<=2 and faltan>=2: anchas|={i,i+1}; faltan-=2; i+=2; continue
        anchas.add(i if fila%2==0 else i+2); faltan-=1; i+=3; fila+=1
    return '<div class="rj">'+''.join(tarjeta(d,j in anchas) for j,d in enumerate(L))+'</div>'

def corta_clase(t):
    a=re.sub(r'^Clase \d+ de Doctrina Básica: ','',t).split(': ')[0]
    return re.sub(r'parte (\d)','parte\u00a0\\1',a[:1].upper()+a[1:])

def main():
    F=fichas(); reg=json.load(open(R+'_registro/paginas.json',encoding='utf-8'))
    cl=sorted([p for p in reg if p['cat']=='blog'],key=lambda p:(p.get('parte',0),p['date']))
    pk=sorted([p for p in reg if p['cat']=='pampanitos'],key=lambda p:p.get('parte',0),reverse=True)
    nens=sum(p['cat']=='ensenanza' for p in reg)
    libres=[d for d in F.values() if not d['raiz']]
    # --- portada ---
    des=[F[s] for s in DESTACADOS if s in F]
    dh=''
    for i,d in enumerate(des):
        a,b=partir(d['t'])
        dh+=(f'<a class="ds" href="../{d["u"]}"'+(f' data-hasta="{HASTA[d["slug"]]}"' if d['slug'] in HASTA else '')+f'>{img(d,True,False,"(max-width:900px) 92vw, 460px")}'
             f'<span class="tx"><h2>{e(a)}'+(f'<span class="vo">: </span><i>{e(b)}</i>' if b else '')+f'</h2><span class="de">{e(d["d"])}</span></span></a>')
    # --- temas ---
    secs={}; usados=set(DESTACADOS); nav=[]
    conocidas={s for T in TEMAS for s in T[3]}
    for d in libres:
        if d['s'] not in conocidas: print(f'PORTADA: la sección «{d["s"]}» de {d["slug"]} no está en TEMAS; va en Vida cristiana')
    for k,(i,n,x,ss,orden) in enumerate(TEMAS):
        L=[d for d in libres if d['slug'] not in usados and (d['s'] in ss or (i=='vida-cristiana' and d['s'] not in conocidas))]
        L.sort(key=lambda d:d['slug']); L.sort(key=lambda d:d['pub'],reverse=True)
        L.sort(key=lambda d:orden.index(d['slug']) if d['slug'] in orden else -1)
        if not L: continue
        secs[i]=f'<section class="tm" id="{i}"><div class="bw"><header class="th"><h2>{n}</h2><p>{x}</p></header>{rejilla(L,k)}</div></section>'
        nav.append((i,n,len(L)))
    lis=''.join(f'<li><a href="../blog/{p["slug"]}/"><b>{p.get("parte","")}</b><span>{e(corta_clase(p["title"]))}</span></a></li>' for p in cl)
    curso=(f'<section class="cu" id="mensajes"><div class="bw"><div class="cl"><h2>Doctrina Básica</h2><p>Son {len(cl)} clases en video y van en orden. Cada una trae su resumen, las palabras del maestro y los versículos que citó.</p>'
           f'<div class="bt"><a class="b1" href="../blog/{cl[0]["slug"]}/">Empezar por la clase 1</a><a class="ln" href="../blog/doctrina-basica/">Ver las {len(cl)} clases</a></div></div><ol>{lis}</ol></div></section>') if cl else ''
    kh=''
    for p in pk[:2]:
        K=json.load(open(R+f'_registro/datos/{p["slug"]}.json',encoding='utf-8')); fn=ESCENAS.get(K['kids'].get('escena'))
        esc=fn() if fn else f'<img src="{p["thumb"]}" alt="" loading="lazy" width="320" height="180">'
        # ids propios en cada escena para que dos dibujos en la misma página no se crucen
        for x in set(re.findall(r'\bid="([^"]+)"',esc)): esc=esc.replace(f'id="{x}"',f'id="p{p["parte"]}-{x}"').replace(f'url(#{x})',f'url(#p{p["parte"]}-{x})').replace(f'href="#{x}"',f'href="#p{p["parte"]}-{x}"')
        kh+=f'<a class="ki" href="../blog/{p["slug"]}/"><span class="es">{esc}</span><span class="tx"><h3>{e(re.sub(r"^Pampanitos \d+: ","",p["title"]))}</h3><small>Clase {p["parte"]}, con {e(p["speaker"])}</small></span></a>'
    ninos=(f'<section class="ni" id="ninos"><div class="bw"><div class="cl"><h2>Pampanitos, para los niños</h2><p>Clases bíblicas animadas que se ven en familia. Cada una cuenta una historia y deja un versículo para aprender.</p>'
           f'<a class="ln" href="../blog/pampanitos/">Ver todas las clases de niños</a></div>{kh}</div></section>') if pk else ''
    ig=(f'<a class="ig pr" href="../ensenanzas/"><img src="../fotos/gal-iglesia.jpg" alt="Un predicador enseña en el culto, con micrófono en mano" width="1100" height="734" loading="lazy" decoding="async"><span><h3>Enseñanzas y prédicas</h3><small>{nens} prédicas con video, resumen y versículos</small></span></a>'
        +''.join(f'<a class="ig" href="../{F[s]["u"]}">{img(F[s])}<span><h3>{e(F[s]["t"])}</h3></span></a>' for s in IGLESIA if s in F))
    igl=f'<section class="tm" id="paginas"><div class="bw"><header class="th"><h2>Conoce la iglesia</h2><p>Dónde estamos, a qué hora nos reunimos y qué hay para tu familia.</p></header><div class="igs">{ig}</div></div></section>'
    orden=[secs.get('oracion',''),secs.get('santa-cena',''),curso,secs.get('vida-cristiana',''),ninos,secs.get('estudio-biblico',''),igl]
    N={i:n for i,n,_ in nav}
    menu=[(i,N[i]) for i in('oracion','santa-cena') if i in N]+[('mensajes','Doctrina Básica')]*bool(curso)+[(i,N[i]) for i in('vida-cristiana',) if i in N]+[('ninos','Niños')]*bool(ninos)+[(i,N[i]) for i in('estudio-biblico',) if i in N]+[('paginas','La iglesia')]
    mh=''.join(f'<a href="#{i}">{n}</a>' for i,n in menu)
    # --- buscador ---
    B=[dict(t=d['t'],u='../'+d['u'],g=d['s'],e=d['d'],i='../'+mini(d['foto'])[0]) for d in des+[d for d in F.values() if d not in des]]
    B+=[dict(t=p['title'],u=f'../blog/{p["slug"]}/',g='Clase en video',e=p.get('ex',''),n=p.get('parte','')) for p in cl]
    B+=[dict(t=p['title'],u=f'../blog/{p["slug"]}/',g='Niños',e=p.get('ex',''),n=p.get('parte','')) for p in pk]
    js=json.dumps(B,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    cuerpo=f'''<main class="bl"><section class="bh"><div class="bw"><div class="bi"><nav class="bc" aria-label="Migas de pan"><a href="../">Inicio</a><span>Blog</span></nav><h1>Blog de Ebenezer Antigua</h1><p>¿Cómo se ora? ¿Qué es la Santa Cena? ¿Por qué hay tiempos difíciles? Respondemos con lo que han predicado nuestros pastores, y cada cita te lleva al minuto del video.</p>
<form class="bs" role="search" onsubmit="return false"><label for="bq">Busca un tema</label><div><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg><input id="bq" type="search" placeholder="Ayuno, bautismo, ánimo…" autocomplete="off" enterkeyhint="search"></div></form></div><div class="dg">{dh}</div></div></section>
<nav class="bm" aria-label="Temas del blog"><div class="bw">{mh}</div></nav>
<section class="br" id="resultados" hidden><div class="bw"><p id="bc" role="status"></p><div class="rs" id="rs"></div></div></section>
<div id="temas">{''.join(orden)}</div>
<script type="application/json" id="bd">{js}</script><div class="bw">'''
    p=R+'blog/index.html'; t=open(p,encoding='utf-8').read()
    a,z=t.index('<main'),t.index('<aside class="cta">'); cab,cola=t[:a],t[z:]
    cab=re.sub(r'<link rel="stylesheet" href="(?:pampanitos/pk|portada)\.css[^"]*">','',cab)
    cab=cab.replace('</head>',f'<link rel="stylesheet" href="pampanitos/pk.css?v={V}"><link rel="stylesheet" href="portada.css?v={V}"></head>',1)
    vis=des+[d for d in libres if d not in des]
    lista={'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':U+d['u'],'name':d['t']} for i,d in enumerate(vis,1)]}
    m=re.search(r'<script type="application/ld\+json">(.*?)</script>',cab,re.S); ld=json.loads(m[1])
    ld['@graph']=[x for x in ld['@graph'] if x['@type']!='ItemList']+[lista]
    cab=cab[:m.start(1)]+json.dumps(ld,ensure_ascii=False).replace('</','<\\/')+cab[m.end(1):]
    cola=re.sub(r'<script src="portada\.js[^"]*" defer></script>','',cola).replace('</body>',f'<script src="portada.js?v={V}" defer></script></body>',1)
    n=cab+cuerpo+cola
    if n!=t: open(p,'w',encoding='utf-8').write(n)
    print(f'portada del blog: {len(libres)} artículos, {len(cl)} clases, {len(pk)} de niños')
if __name__=='__main__': main()
