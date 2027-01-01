#!/usr/bin/env python3
"""Portada del blog (blog/index.html).
Uso:  python3 _tools/portada_blog.py      (articulo.py y nueva-ensenanza.py la ejecutan solos)
Toma los artículos de _registro/libres/, las clases de _registro/paginas.json y las escenas de Pampanitos.
Un artículo nuevo entra solo en su tema, de primero. Aquí se decide lo demás:
  DESTACADOS  las tres fotos de la entrada (no se repiten abajo); la primera es la principal
  HASTA       último día en que un destacado va de principal; después pasa solo al final
  CATEGORIAS  la fila pequeña debajo de la entrada (fotos/blog/categorias/<id>.jpg) y las SECCION que junta cada una.
              Son pocas a propósito: una sección nueva se suma a una de estas, no se abre otra
  BLOQUES     los dos grupos de artículos de la página y las categorías que lleva cada uno
  ORDEN       en qué orden salen los artículos; el que no esté aquí sale de primero
Todas las tarjetas son iguales: foto arriba y debajo la categoría y el título.
Diseño en blog/portada.css y blog/portada.js: si cambian, subir V."""
import re,json,html,glob,os,sys
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(AQUI)+'/';sys.path.insert(0,AQUI)
from pk_escenas import ESCENAS
U='https://ebenezerantigua.com/';V='3'
CATEGORIAS=[      # id, nombre, secciones (None: lleva a su propia parte de la página), alt de la imagen
('oracion','Oración',['Oración'],'Manos abiertas junto a una ventana al amanecer'),
('santa-cena','Santa Cena',['Santa Cena'],'Pan partido, dos copas de jugo de uva y un racimo sobre un mantel blanco'),
('vida-cristiana','Vida cristiana',['Vida cristiana','Versículos','Discipulado','Tema del año','Tema de 2026','Eventos'],'Tres amigos caminan entre viñedos hacia un volcán al amanecer'),
('estudio-biblico','Estudio bíblico',['Estudio bíblico'],'Una Biblia abierta sobre una mesa de piedra bajo una parra'),
('doctrina-basica','Doctrina Básica',None,'Una maestra explica una clase a cuatro adultos que toman notas'),
('ninos','Niños',None,'Un libro ilustrado del arca de Noé abierto, con juguetes de madera'),
]
DESTACADOS=['la-vid-verdadera-juan-15','que-es-el-discipulado','ano-del-deleite-deleitarse-en-dios']
BLOQUES=[('articulos','Para la vida diaria',['oracion','santa-cena','vida-cristiana']),('estudio-biblico','Estudio bíblico',['estudio-biblico'])]
ORDEN='como-orar que-es-la-santa-cena versiculos-de-animo que-es-el-arrepentimiento oracion-de-la-manana que-es-el-bautismo como-se-celebra-la-santa-cena que-es-la-santidad tipos-de-oracion como-renovar-la-mente versiculos-de-la-santa-cena maldiciones-generacionales los-yo-soy-de-jesus la-vid-verdadera-juan-15 los-desiertos-espirituales la-venida-del-senor los-cinco-ministerios tiempos-dificiles-segun-la-biblia el-engano-segun-la-biblia estudio-biblico-como-hacerlo proclama-profetica'.split()
HASTA={}      # {'slug':'AAAA-MM-DD'}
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

def img(d):
    n,w,h=mini(d['foto'])
    return f'<img src="../{n}" alt="{e(d["alt"])}" width="{w}" height="{h}" style="object-position:{d["pos"]}" loading="lazy" decoding="async">'

def tarjeta(u,foto,cat,t,extra=''):
    return f'<a class="pt" href="../{u}"{extra}><span class="ph">{foto}</span>'+(f'<small>{cat}</small>' if cat else '')+f'<h3>{e(t)}</h3></a>'

def corta_clase(t):
    a=re.sub(r'^Clase \d+ de Doctrina Básica: ','',t).split(': ')[0]
    return re.sub(r'parte (\d)','parte\u00a0\\1',a[:1].upper()+a[1:])

def main():
    F=fichas(); reg=json.load(open(R+'_registro/paginas.json',encoding='utf-8'))
    cl=sorted([p for p in reg if p['cat']=='blog'],key=lambda p:(p.get('parte',0),p['date']))
    pk=sorted([p for p in reg if p['cat']=='pampanitos'],key=lambda p:p.get('parte',0),reverse=True)
    nens=sum(p['cat']=='ensenanza' for p in reg)
    libres=[d for d in F.values() if not d['raiz']]
    libres.sort(key=lambda d:d['slug']); libres.sort(key=lambda d:d['pub'],reverse=True)
    libres.sort(key=lambda d:ORDEN.index(d['slug']) if d['slug'] in ORDEN else -1)
    # --- categorías ---
    de={s:(i,n) for i,n,ss,_ in CATEGORIAS for s in ss or []}; cuenta={}
    for d in libres:
        if d['s'] not in de: print(f'PORTADA: la sección «{d["s"]}» de {d["slug"]} no está en CATEGORIAS; va en Vida cristiana')
        d['c']=de.get(d['s'],('vida-cristiana','Vida cristiana')); cuenta[d['c'][0]]=cuenta.get(d['c'][0],0)+1
    ch=''
    for i,n,ss,alt in CATEGORIAS:
        q=f'{cuenta.get(i,0)} artículos' if ss else f'{len(cl) if i=="doctrina-basica" else len(pk)} clases'
        m,w,h=mini(f'fotos/blog/categorias/{i}.jpg',200)
        ch+=f'<a class="ca" href="#{i if not ss else "articulos"}"'+(f' data-c="{i}"' if ss else '')+f'><img src="../{m}" alt="" width="{w}" height="{h}" decoding="async"><span><b>{n}</b><small>{q}</small></span></a>'
    des=[F[s] for s in DESTACADOS if s in F]; dh=''
    for d in des:
        w,h=Image.open(R+d['foto']).size; n,mw,_=mini(d['foto'])
        dh+=f'<a class="ds" href="../{d["u"]}"'+(f' data-hasta="{HASTA[d["slug"]]}"' if d['slug'] in HASTA else '')+f'><img src="../{n}" srcset="../{n} {mw}w, ../{d["foto"]} {w}w" sizes="(max-width:900px) 92vw, 420px" alt="{e(d["alt"])}" width="{w}" height="{h}" style="object-position:{d["pos"]}" fetchpriority="high"><h2>{e(d["t"])}</h2></a>'
    bloque={}
    for i,n,cs in BLOQUES:
        L=[d for d in libres if d not in des and d['c'][0] in cs]
        bloque[i]=f'<section class="tm" id="{i}"><div class="bw"><h2>{n}</h2><div class="rj" data-max="12">'+''.join(tarjeta(d['u'],img(d),d['c'][1],d['t']) for d in L)+'</div></div></section>'
    # --- clases, niños e iglesia ---
    lis=''.join(f'<li><a href="../blog/{p["slug"]}/"><b>{p.get("parte","")}</b><span>{e(corta_clase(p["title"]))}</span></a></li>' for p in cl)
    curso=(f'<section class="cu li" id="doctrina-basica"><span id="mensajes"></span><div class="bw"><div class="cl"><h2>Doctrina Básica</h2><p>Son {len(cl)} clases en video y van en orden. Cada una trae su resumen, las palabras del maestro y los versículos que citó.</p><div class="bt"><a class="b1" href="../blog/{cl[0]["slug"]}/">Empezar por la clase 1</a><a class="ln" href="../blog/doctrina-basica/">Ver las {len(cl)} clases</a></div></div><ol>{lis}</ol></div></section>') if cl else ''
    curso2=(f'<section class="cu fo" id="clases"><div class="bw"><img src="../fotos/blog/categorias/doctrina-basica.jpg" alt="Una maestra explica una clase a cuatro adultos que toman notas" width="549" height="681" loading="lazy" decoding="async"><div class="cl"><h2>Doctrina Básica</h2><p>Son {len(cl)} clases en video y van en orden. Cada una trae su resumen, las palabras del maestro y los versículos que citó.</p><div class="bt"><a class="b1" href="../blog/{cl[0]["slug"]}/">Empezar por la clase 1</a><a class="ln" href="../blog/doctrina-basica/">Ver las {len(cl)} clases</a></div><details><summary>Buscar una clase por su tema</summary><ol>{lis}</ol></details></div></div></section>') if cl else ''
    kh=''
    for p in pk[:2]:
        K=json.load(open(R+f'_registro/datos/{p["slug"]}.json',encoding='utf-8')); fn=ESCENAS.get(K['kids'].get('escena'))
        esc=fn() if fn else f'<img src="{p["thumb"]}" alt="" loading="lazy" width="320" height="180">'
        # ids propios en cada escena para que dos dibujos en la misma página no se crucen
        for x in set(re.findall(r'\bid="([^"]+)"',esc)): esc=esc.replace(f'id="{x}"',f'id="p{p["parte"]}-{x}"').replace(f'url(#{x})',f'url(#p{p["parte"]}-{x})').replace(f'href="#{x}"',f'href="#p{p["parte"]}-{x}"')
        kh+=f'<a class="ki" href="../blog/{p["slug"]}/"><span class="es">{esc}</span><span class="tx"><h3>{e(re.sub(r"^Pampanitos \d+: ","",p["title"]))}</h3><small>Clase {p["parte"]}, con {e(p["speaker"])}</small></span></a>'
    ninos=(f'<section class="ni" id="ninos"><div class="bw"><div class="cl"><h2>Pampanitos</h2><p>Clases bíblicas animadas para los niños, que se ven en familia. Cada una cuenta una historia y deja un versículo para aprender.</p>'
           f'<a class="ln" href="../blog/pampanitos/">Ver todas las clases de niños</a></div>{kh}</div></section>') if pk else ''
    foto=lambda f,a,p='50% 50%':f'<img src="../fotos/{f}" alt="{a}" loading="lazy" decoding="async" style="object-position:{p}">'
    ig=''.join(tarjeta(F[s]['u'],img(F[s]),'',F[s]['t']) for s in IGLESIA if s in F)
    ig+=tarjeta('ensenanzas/',foto('gal-iglesia.jpg','Un predicador enseña en el culto, con micrófono en mano','36% 50%'),'',f'Enseñanzas: {nens} prédicas en video')
    ig+=tarjeta('predicadores/',foto('hugo-azul.jpg','Profeta Hugo García','50% 20%'),'','Quiénes predican en nuestra iglesia')
    igl=f'<section class="tm" id="paginas"><div class="bw"><h2>Conoce la iglesia</h2><div class="rj">{ig}</div></div></section>'
    orden=[bloque['articulos'],curso,bloque['estudio-biblico'],igl,curso2,ninos]
    # --- buscador ---
    B=[dict(t=d['t'],u='../'+d['u'],g=d['c'][1] if 'c' in d else d['s'],c=d['c'][0] if 'c' in d else '',e=d['d'],i='../'+mini(d['foto'])[0]) for d in libres+[d for d in F.values() if d['raiz']]]
    B+=[dict(t=p['title'],u=f'../blog/{p["slug"]}/',g='Clase en video',e=p.get('ex',''),n=p.get('parte','')) for p in cl]
    B+=[dict(t=p['title'],u=f'../blog/{p["slug"]}/',g='Niños',e=p.get('ex',''),n=p.get('parte','')) for p in pk]
    js=json.dumps(B,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    cuerpo=f'''<main class="bl"><section class="bh"><div class="bw"><div class="bi"><nav class="bc" aria-label="Migas de pan"><a href="../">Inicio</a><span>Blog</span></nav><h1>Blog de Ebenezer Antigua</h1><p>¿Cómo se ora? ¿Qué es la Santa Cena? ¿Por qué hay tiempos difíciles? Respondemos con lo que han predicado nuestros pastores, y cada cita te lleva al minuto del video.</p>
<form class="bs" role="search" onsubmit="return false"><label for="bq">Busca un tema</label><div><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg><input id="bq" type="search" placeholder="Ayuno, bautismo, ánimo…" autocomplete="off" enterkeyhint="search"></div></form></div><div class="dg">{dh}</div></div></section>
<nav class="cs" aria-label="Categorías del blog"><div class="bw">{ch}</div></nav>
<section class="br" id="resultados" hidden><div class="bw"><div class="rh"><p id="bc" role="status"></p><button type="button" id="todo">Ver todo el blog</button></div><div id="rs"></div></div></section>
<div id="temas">{''.join(orden)}</div>
<script type="application/json" id="bd">{js}</script><div class="bw">'''
    p=R+'blog/index.html'; t=open(p,encoding='utf-8').read()
    a,z=t.index('<main'),t.index('<aside class="cta">'); cab,cola=t[:a],t[z:]
    cab=re.sub(r'<link rel="stylesheet" href="(?:pampanitos/pk|portada)\.css[^"]*">','',cab)
    cab=cab.replace('</head>',f'<link rel="stylesheet" href="pampanitos/pk.css?v={V}"><link rel="stylesheet" href="portada.css?v={V}"></head>',1)
    lista={'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':U+d['u'],'name':d['t']} for i,d in enumerate(libres,1)]}
    m=re.search(r'<script type="application/ld\+json">(.*?)</script>',cab,re.S); ld=json.loads(m[1])
    ld['@graph']=[x for x in ld['@graph'] if x['@type']!='ItemList']+[lista]
    cab=cab[:m.start(1)]+json.dumps(ld,ensure_ascii=False).replace('</','<\\/')+cab[m.end(1):]
    cola=re.sub(r'<script src="portada\.js[^"]*" defer></script>','',cola).replace('</body>',f'<script src="portada.js?v={V}" defer></script></body>',1)
    n=cab+cuerpo+cola
    if n!=t: open(p,'w',encoding='utf-8').write(n)
    print(f'portada del blog: {len(libres)} artículos, {len(cl)} clases, {len(pk)} de niños')
if __name__=='__main__': main()
