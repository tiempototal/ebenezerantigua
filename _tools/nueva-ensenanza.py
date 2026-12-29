#!/usr/bin/env python3
"""Genera páginas de enseñanza (plantilla v3 = ensenanzas/la-luz) a partir de specs JSON y
actualiza feed, sitemaps, /ensenanzas/, /predicadores/ y la página de cada predicador.
Uso (desde la raíz del repo):  python3 _tools/nueva-ensenanza.py _registro/datos/*.json
Al terminar ejecuta solo _tools/fechas.py (fechas visibles) y _tools/revisar.py (avisos de redacción).
Spec JSON: slug,title,id,date(AAAA-MM-DD),speaker("Profeta Hugo García"),speaker_slug,tag,card_tag,desc,lead,
 dur(segundos),keywords,items[html con <b>],sections[[titulo,[párrafos]]],verses[[ref,texto]],closing[párrafos],chips[refs]
Campos extra: cat ("ensenanza" por defecto | "discipulado" | "otro"). Registro en _registro/paginas.json.
Es idempotente (reconstruye listas desde el registro). El contenido de cada spec sale SOLO de Ask de YouTube (ver protocolo)."""
import json, re, sys, math, html, datetime, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pampanitos as PKM
R = '.'
def rd(p): return open(os.path.join(R, p), encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(R, p)), exist_ok=True)
    open(os.path.join(R, p), 'w', encoding='utf-8').write(s)
DIAS = ['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
MES3 = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
DIA3 = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']; MON3 = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def d_of(s): return datetime.date.fromisoformat(s)
def largo(s): d = d_of(s); return f'{DIAS[d.weekday()]} {d.day} de {MES[d.month-1]} de {d.year}'
def corto(s): d = d_of(s); return f'{d.day} {MES3[d.month-1]}'
def esc(t): return html.escape(t, quote=False)
def capital(ps):
    """Letra inicial de «Palabra por palabra»: grande y en la misma línea del texto (CSS `.mq … ::first-letter`).
    Si la cita empieza con «[…]», los corchetes quedan normales y se destaca la primera letra real."""
    return re.sub(r'^<p>(«?\[…\]\s*)([¿¡«"“(]*\w)', r'<p class="mq-elp">\1<span class="mq-ini">\2</span>', ps)
def slugify(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t)).strip('-')
def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h))
def cut(t, n=150):
    t = plain(t)
    if len(t) <= n: return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:. ') + '…'


import unicodedata
PAGE = 12                       # tarjetas por página en listados
PAGE_P = 18                     # tarjetas por página en la página de cada predicador
TODAY = os.environ.get('HOY') or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-6))).date().isoformat()  # hora de Guatemala
CATS = {'discipulado': dict(label='Discipulados', slug='discipulados', one='Discipulado', lead='Mensajes de los discipulados de Ebenezer Antigua: video, resumen y versículos citados.'),
        'otro': dict(label='Otros mensajes', slug='otros', one='Mensaje', lead='Otros mensajes compartidos en Ebenezer Antigua: video, resumen y versículos citados.'),
        'blog': dict(label='Doctrina Básica', slug='doctrina-basica', one='Blog', lead='Clases de Doctrina Básica de Ebenezer Antigua en video, en orden, con resumen, palabras textuales y versículos citados.'),
        'pampanitos': dict(label='Pampanitos', slug='pampanitos', one='Pampanitos', lead='Pampanitos Kids: clases bíblicas animadas para niños, con video, juegos, versículo para memorizar y manualidad.')}
BLOGS = ('blog', 'pampanitos')   # categorías que viven bajo /blog/
def art_dir(c): return 'blog' if c in BLOGS else 'ensenanzas'                    # carpeta donde vive cada artículo
def list_dir(c): return f'blog/{CATS[c]["slug"]}' if c in BLOGS else f'ensenanzas/{CATS[c]["slug"]}'  # carpeta de su listado
BLOG_URL = 'https://ebenezerantigua.com/blog/'
PHOTOS = {'hugo-garcia': ('hugo-azul.jpg', '50% 20%'), 'debora-de-garcia': ('debora-hd.jpg', '50% 12%'), 'rodrigo-ordonez': ('rodrigo-hd.jpg', '50% 20%'),
          'jose-carlos-mendez': ('mendez-hd.jpg', '50% 15%'), 'estuardo-soto': ('cruz-hd.jpg', '30% 12%'), 'gustavo-hernandez': ('gustavo-hd.jpg', '48% 22%')}
# Título que se MUESTRA en tarjetas y encabezados (el nombre guardado en cada enseñanza no cambia)
TITULOS = {'hugo-garcia': 'Profeta y Pastor', 'rodrigo-ordonez': 'Pastor y Maestro'}
specs = {}
for f in sys.argv[1:]:
    s = json.load(open(f, encoding='utf-8')); s.setdefault('cat', 'ensenanza'); specs[s['slug']] = s

feed = rd('ensenanzas/feed.xml')
idx = rd('ensenanzas/index.html')
IDX_PRE = re.sub(r'<style id="hs">.*?</style>', '', re.sub(r'<link rel="(?:prev|next)" href="[^"]*">', '', idx[:idx.index('<main>')]), flags=re.S); IDX_POST = idx[idx.index('<aside class="cta">'):].replace('<script src="/ensenanzas/buscar.js" defer></script>', '')

# ---------- registro de páginas (fuente de verdad) ----------
REG = os.path.join(R, '_registro/paginas.json')
if os.path.exists(REG):
    reg = {p['slug']: p for p in json.load(open(REG, encoding='utf-8'))}
else:  # migración única: feed + tarjetas existentes
    reg = {}
    cards0 = {m.group(1): m.group(0) for m in re.finditer(r'<a class="ec" href="\.\./ensenanzas/([^/]+)/">.*?</a>', idx, re.S)}
    for m in re.finditer(r'<item><title>(.*?) — (.*?)</title><link>https://ebenezerantigua\.com/ensenanzas/([^/]+)/</link>.*?<pubDate>\w+, (\d+) (\w+) (\d+)', feed, re.S):
        t, sp, sl, dd, mm, yy = m.groups(); c = cards0.get(sl, '')
        g = lambda rx: (re.search(rx, c, re.S).group(1) if re.search(rx, c, re.S) else '')
        small = html.unescape(g(r'<small>(.*?)</small>')); tag = small.split(' · ')[0]
        thumb = g(r'<img src="([^"]*)"').replace('../', '', 1) if g(r'<img src="([^"]*)"').startswith('../') else g(r'<img src="([^"]*)"')
        reg[sl] = dict(slug=sl, title=html.unescape(t), speaker=html.unescape(sp), date=f'{yy}-{MON3.index(mm)+1:02d}-{int(dd):02d}', cat='ensenanza',
                       card_tag=tag, thumb=thumb, ex=html.unescape(g(r'<span class="ex">(.*?)</span>')), id='')
for s in specs.values():
    reg[s['slug']] = dict(slug=s['slug'], title=s['title'], speaker=s['speaker'], date=s['date'], cat=s['cat'], card_tag=s['card_tag'],
                          thumb=f'https://i.ytimg.com/vi/{s["id"]}/mqdefault.jpg', ex=cut(s['lead']), id=s['id'], serie=s.get('serie', ''), parte=s.get('parte', 0), serie_total=s.get('serie_total', 0))
def bycat(c): return sorted([p for p in reg.values() if p['cat'] == c], key=lambda p: (p['date'], p['slug']), reverse=True)
order = bycat('ensenanza')
def save_reg():
    os.makedirs(os.path.dirname(REG), exist_ok=True)
    json.dump(sorted(reg.values(), key=lambda p: (p['cat'], p['date'], p['slug']), reverse=True), open(REG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
save_reg()

# ---------- predicadores oficiales ----------
pidx = rd('predicadores/index.html')
speakers = {}
for m in re.finditer(r'<a class="ec pc(?: pw)?" href="([^/]+)/">(?:(?!</a>).)*?<small>(.*?)</small><b>(.*?)</b>', pidx, flags=re.S):
    sl, pre, nom = m.groups(); pre0 = pre.split(' y ')[0]; speakers[f'{pre0} {nom}'] = dict(slug=sl, pre=pre0, nom=nom, tit=TITULOS.get(sl, pre))
for s in specs.values():
    if s['cat'] == 'ensenanza' and s['speaker'] not in speakers:
        pre, nom = s['speaker'].split(' ', 1)
        speakers[s['speaker']] = dict(slug=s.get('speaker_slug') or slugify(nom), pre=pre, nom=nom, tit=TITULOS.get(s.get('speaker_slug') or slugify(nom), pre))
def spk_html(name, up=2):
    if name in speakers: return f'<a class="pl" href="{"../"*up}predicadores/{speakers[name]["slug"]}/">{name}</a>'
    return esc(name)

# ---------- tarjetas ----------
def card(p, root):  # root = prefijo hacia la raíz del sitio
    th = p['thumb'] if p['thumb'].startswith('http') else root + p['thumb']
    tag = esc(p['card_tag']) + (f' · {corto(p["date"])}' if p['cat'] == 'ensenanza' else '')
    return (f'<a class="ec" href="{root}{art_dir(p["cat"])}/{p["slug"]}/"><span class="ect"><img src="{th}" alt="{esc(p["title"])} — {esc(p["speaker"])}" loading="lazy" width="320" height="180"></span>'
            f'<small>{tag}</small><b>{esc(p["title"])}</b><span class="ew">{esc(p["speaker"])}</span><span class="ex">{esc(p["ex"])}</span></a>')

# ---------- contexto: series y predicador ----------
ROMAN = {'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10,'XI':11,'XII':12,'XIII':13,'XIV':14,'XV':15}
def split_title(t):
    m = re.search(r'\s+(XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)$', t.strip())
    return (t.strip()[:m.start()].strip(), ROMAN[m.group(1)]) if m else (t.strip(), 0)
def skey(t): return slugify(split_title(t)[0])
CSV_MAX = {}
if os.path.exists(os.path.join(R, '_registro/streams.csv')):
    import csv
    for r_ in csv.DictReader(open(os.path.join(R, '_registro/streams.csv'), encoding='utf-8')):
        b_, n_ = split_title(r_['titulo']); CSV_MAX[slugify(b_)] = max(CSV_MAX.get(slugify(b_), 0), n_)
HOME_QUOTES = {'hugo-garcia': '“Cada mañana son nuevas sus misericordias.”', 'debora-de-garcia': '“La palabra se expone, no se impone.”',
               'rodrigo-ordonez': '“Dios no quiere una religión aprendida de hombres, quiere una relación.”',
               'jose-carlos-mendez': '“Rindamos nuestra voluntad, para que el Señor haga su voluntad.”'}
BIOS = json.load(open(os.path.join(R, '_registro/predicadores.json'), encoding='utf-8')) if os.path.exists(os.path.join(R, '_registro/predicadores.json')) else {}
def series_of(p):
    """(miembros ordenados, parte de este, total conocido) o None si no es serie."""
    if p['cat'] != 'ensenanza': return None
    k = skey(p['title']); mem = [q for q in reg.values() if q['cat'] == 'ensenanza' and skey(q['title']) == k and q['speaker'] == p['speaker']]
    def num(q): return split_title(q['title'])[1] or 1
    tot = max([CSV_MAX.get(k, 0)] + [num(q) for q in mem])
    if len(mem) < 2 and tot < 2: return None
    mem.sort(key=lambda q: (num(q), q['date'])); return mem, num(p), tot, split_title(p['title'])[0]
SEEK_JS = ('<script>(function(){var f=document.querySelector("#video iframe");if(!f)return;var last=null;window.addEventListener("message",function(e){if(e.source!==f.contentWindow)return;try{var d=typeof e.data==="string"?JSON.parse(e.data):e.data;if(d&&d.info&&typeof d.info.currentTime==="number")last=d.info.currentTime}catch(x){}});function post(o){try{f.contentWindow.postMessage(JSON.stringify(o),"*")}catch(x){}}f.addEventListener("load",function(){post({event:"listening",id:1})});post({event:"listening",id:1});document.addEventListener("click",function(e){var a=e.target.closest("a[data-t]");if(!a)return;e.preventDefault();var t=+a.getAttribute("data-t");post({event:"listening",id:1});post({event:"command",func:"seekTo",args:[t,true]});post({event:"command",func:"playVideo",args:[]});document.getElementById("video").scrollIntoView({behavior:"smooth",block:"center"});setTimeout(function(){if(last===null||Math.abs(last-t)>12)window.open(a.href,"_blank","noopener")},1800)});})();</script>')
def mmss(t):
    t = int(t); h, m, s_ = t // 3600, t % 3600 // 60, t % 60
    return f'{h}:{m:02d}:{s_:02d}' if h else f'{m}:{s_:02d}'
def ctx_html(p):
    out = ''
    if p['cat'] == 'blog' and p.get('serie'):
        mem = sorted([q for q in reg.values() if q['cat'] == 'blog' and q.get('serie') == p['serie']], key=lambda q: (q.get('parte', 0), q['date']))
        tot = max([p.get('serie_total', 0)] + [q.get('parte', 0) for q in mem])
        i_ = next((i for i, q in enumerate(mem) if q['slug'] == p['slug']), 0); mem = mem[max(0, i_ - 1):i_ + 2]   # solo anterior, esta y siguiente: la lista completa repetía casi medio texto en todas las clases
        lis = ''.join((f'<li class="now"><b>Clase {q.get("parte", 0)}</b> · {esc(cut(q["ex"], 120))} <em>(estás aquí)</em></li>' if q['slug'] == p['slug'] else
                       f'<li><a href="../../blog/{q["slug"]}/"><b>Clase {q.get("parte", 0)}</b> · {esc(re.sub(r'^Clase \d+ de Doctrina Básica: ', '', q["title"]))}</a><span>{esc(cut(q["ex"], 120))}</span></li>') for q in mem)
        out += f'<div class="cx-s"><small>El curso</small><p>Esta clase es la <b>número {p.get("parte", 0)}{f" de {tot}" if tot else ""}</b> de «{esc(p["serie"])}».</p><ul>{lis}</ul><p class="cx-all"><a href="../../blog/{slugify(re.sub(r" [0-9]+$", "", p["serie"]))}/">Ver todas las clases →</a></p></div>'
    ser = series_of(p)
    if ser:
        mem, n, tot, nombre = ser
        head = f'Esta enseñanza es la <b>parte {n} de {tot}</b> de la serie «{esc(nombre)}».' if tot >= n else f'Esta enseñanza forma parte de la serie «{esc(nombre)}».'
        lis = ''.join((f'<li class="now"><b>Parte {split_title(q["title"])[1] or 1}</b> · {esc(cut(q["ex"], 120))} <em>(estás aquí)</em></li>' if q['slug'] == p['slug'] else
                       f'<li><a href="../../ensenanzas/{q["slug"]}/"><b>Parte {split_title(q["title"])[1] or 1}</b> · {esc(re.sub(r'^Clase \d+ de Doctrina Básica: ', '', q["title"]))}</a><span>{esc(cut(q["ex"], 120))}</span></li>') for q in mem)
        out += f'<div class="cx-s"><small>La serie</small><p>{head}</p><ul>{lis}</ul></div>'
    sp = speakers.get(p['speaker'])
    if sp:
        ph = PHOTOS.get(sp['slug']); mine_n = sum(1 for q in reg.values() if q['speaker'] == p['speaker'] and q['cat'] == 'ensenanza')
        av = (f'<span class="pav"><img src="../../fotos/{ph[0]}" alt="{esc(sp.get("tit", sp["pre"]) + " " + sp["nom"])}" width="84" height="84" loading="lazy" style="object-position:{ph[1]}"></span>' if ph else f'<span class="pav ini">{"".join(w[0] for w in sp["nom"].split()[:2]).upper()}</span>')
        sers = {}
        for q in reg.values():
            if q['speaker'] == p['speaker'] and q['cat'] == 'ensenanza' and skey(q['title']) != skey(p['title']): sers.setdefault(skey(q['title']), [split_title(q['title'])[0], 0]); sers[skey(q['title'])][1] += 1
        otras = [v[0] for v in sorted(sers.values(), key=lambda v: -v[1]) if v[1] >= 2][:3]
        bio = BIOS.get(sp['slug'], '')
        out += (f'<div class="cx-p">{av}<div><small>Quién enseña</small><b>{esc(sp.get("tit", sp["pre"]) + " " + sp["nom"])}</b><span>Ebenezer Antigua · Jocotenango, Antigua Guatemala</span>'
                + (f'<p>{esc(bio)}</p>' if bio else '') + (f'<q>{HOME_QUOTES[sp["slug"]][1:-1]}</q>' if sp['slug'] in HOME_QUOTES else '')
                + f'<p class="st">{mine_n} enseñanza{"s" if mine_n != 1 else ""} publicada{"s" if mine_n != 1 else ""} en este sitio' + (f' · También: {esc(", ".join(otras))}' if otras else '') + '.</p>'
                f'<a href="../../predicadores/{sp["slug"]}/">Ver todas sus enseñanzas →</a></div></div>')
    return out
V2_CSS = ('<style id="v2">.mom,.refl,.cx{margin:2.4rem 0}.mom-h{margin-bottom:1rem}.mom-h h2{margin:.1rem 0 .3rem}'
 '.mq{margin:2rem 0;padding:1.6rem 1.7rem 1.3rem 1.9rem;background:linear-gradient(160deg,#fffdf8,var(--paper));border:1px solid rgba(192,138,43,.35);border-left:6px solid var(--gold2);border-radius:20px;box-shadow:0 22px 44px -36px rgba(91,31,46,.55);position:relative}'
 '.mq::before{content:"“";position:absolute;right:1.1rem;top:-.35rem;font-family:var(--serif);font-size:5rem;line-height:1;color:rgba(192,138,43,.28)}'
 '.mq-n{position:absolute;left:1.6rem;top:-.75rem;background:var(--wine);color:#f6efe3;font-size:.68rem;letter-spacing:.14em;font-weight:700;padding:.22rem .7rem;border-radius:99px}'
 '.mq blockquote{margin:.4rem 0 0}.mq blockquote p{font-family:var(--serif);font-size:1.26rem;line-height:1.72;color:var(--ink);margin:0 0 1.15rem}'
 '.mq blockquote p:first-of-type:not(.mq-elp)::first-letter,.mq .mq-ini{font-size:2.3em;line-height:0;padding-right:.02em;color:var(--wine);font-weight:700}'
 '.mq blockquote p:first-of-type::first-line{font-weight:600}'
 '.mq figcaption{display:flex;flex-wrap:wrap;gap:.4rem .9rem;align-items:center;font-size:.8rem;color:var(--brown2);border-top:1px solid rgba(192,138,43,.3);padding-top:.8rem}.mq figcaption a{display:inline-flex;align-items:center;gap:.4rem;background:var(--wine);color:#fff!important;padding:.32rem .8rem;border-radius:99px;font-weight:600;text-decoration:none}'
 '.mq figcaption a:hover{background:var(--wine2)}.mq .mt{font-weight:700;color:var(--wine);letter-spacing:.04em}'
 '.mq.m2{margin-left:clamp(0px,4vw,2.5rem);border-left-width:1px;border-right:6px solid var(--wine);background:linear-gradient(200deg,#fffdf8,#f4e8cf)}.mq.m2 .mq-n{left:auto;right:1.6rem}'
 '.mq.m3{background:linear-gradient(160deg,#4a1827,#2e0f1a);border:0;border-left:6px solid var(--gold2);color:#f6efe3}.mq.m3 blockquote p{color:#f6efe3}.mq.m3 blockquote p:first-of-type:not(.mq-elp)::first-letter,.mq.m3 .mq-ini{color:#f0cf7a}.mq.m3 figcaption{color:#e9d6a8;border-top-color:rgba(240,207,122,.3)}.mq.m3 .mt{color:#f0cf7a}.mq.m3 figcaption a{background:var(--gold2);color:#3b1220!important}.mq.m3::before{color:rgba(240,207,122,.2)}.mq.m3 .mq-n{background:var(--gold2);color:#3b1220}'
 '.mom-n{margin:3rem 0}.sum-k,.mom-k{display:block;width:100%;padding:0;background:none;border-radius:0;font-size:.84rem;font-weight:500;letter-spacing:0;text-transform:none;color:var(--brown2)}.mom-k{margin-bottom:.5rem}.sum-h .sum-k{margin-bottom:-.35rem}.hl{margin:0 0 1.35rem;line-height:1.85}'
 '.pq{margin:3.2rem 0;padding:1.9rem 2rem;border-radius:24px;background:linear-gradient(135deg,var(--wine),#3b1220);color:#f6efe3;box-shadow:0 26px 50px -34px rgba(59,18,32,.8);position:relative;overflow:hidden}'
 '.pq p{font-family:var(--serif);font-style:italic;font-size:1.5rem;line-height:1.5;margin:0 0 .8rem;color:#f6efe3;position:relative}.pq footer{font-size:.82rem;color:#f0cf7a;position:relative}.pq footer a{color:#f0cf7a!important;font-weight:700;text-decoration:underline}'
 '.pq::before{content:"“";position:absolute;left:1rem;top:-1.4rem;font-family:var(--serif);font-size:8rem;line-height:1;color:rgba(240,207,122,.14)}'
 '.pq.b{background:none;box-shadow:none;border-radius:0;color:var(--wine);text-align:center;padding:2rem .5rem;border-top:2px solid var(--gold2);border-bottom:2px solid var(--gold2);margin:3.4rem 0}.pq.b::before{left:50%;transform:translateX(-50%);top:-2.2rem;color:rgba(192,138,43,.22)}'
 '.pq.b p{color:var(--wine);font-size:1.6rem}.pq.b footer{color:var(--brown2)}.pq.b footer a{color:var(--wine)!important}'
 '.pq.c{background:linear-gradient(135deg,#f3dfa6,#e6bd62);color:#3b1220;box-shadow:0 26px 50px -36px rgba(120,80,10,.7);margin-left:clamp(0px,4vw,3rem);border-left:8px solid var(--wine)}.pq.c::before{color:rgba(91,31,46,.12)}'
 '.pq.c p{color:#3b1220}.pq.c footer{color:#5b1f2e}.pq.c footer a{color:#5b1f2e!important}'
 '.pq.lead-q{margin-top:2rem}.pq.lead-q{background:linear-gradient(135deg,#f8ece4,#f1ded3);border:1px solid rgba(91,31,46,.14);box-shadow:none}.pq.lead-q p{color:var(--wine)}.pq.lead-q footer{color:var(--brown2)}.pq.lead-q footer a{color:var(--wine)!important}.pq.lead-q::before{color:rgba(91,31,46,.1)}'
 'article section>p{margin:0 0 1.35rem;line-height:1.85}article section>h2{margin-top:.2rem}article>section:not(.sum):not(.mom):not(.refl):not(.cx){margin:2.6rem 0}'
 '.refl{padding:1.4rem 1.5rem;background:var(--cream2);border-radius:22px;border:1px dashed rgba(74,47,29,.3)}.refl h2{margin-top:0}.refl ol{margin:.6rem 0 0;padding-left:1.3rem}.refl li{margin:.6rem 0;font-size:1.04rem;line-height:1.6}'
 '.refl .ri{color:var(--brown2);font-size:.95rem;margin:0}'
 '.cx{display:grid;gap:1.1rem;grid-template-columns:1fr}@media(min-width:900px){.cx.two{grid-template-columns:1.15fr 1fr}}'
 '.cx>div{background:#fff;border:1px solid rgba(74,47,29,.12);border-radius:20px;padding:1.2rem 1.3rem}.cx small{display:block;font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;font-weight:700;color:var(--wine);margin-bottom:.4rem}'
 '.cx-s ul{list-style:none;margin:.6rem 0 0;padding:0;display:grid;gap:.5rem}.cx-s li{display:block;padding:.55rem .75rem;border-radius:12px;background:var(--paper);font-size:.9rem;line-height:1.45}.cx-s li span{display:block;color:var(--brown2);font-size:.84rem;margin-top:.15rem}.cx .cx-s ul li::before{content:none}.cx-s .cx-all{margin:.8rem 0 0}.cx-s li.now{border:1px solid var(--gold2);background:#fff6e0}.cx-s li.now em{color:var(--wine);font-style:normal;font-weight:600}'
 '.cx-p{display:grid;grid-template-columns:auto 1fr;gap:1rem;align-items:start}.cx-p .pav{width:76px;height:76px;border-radius:50%;overflow:hidden;border:3px solid rgba(226,182,89,.75);background:#3b1220;display:grid;place-items:center;color:#f0cf7a;font-family:Georgia,serif;font-size:1.5rem}.cx-p .pav img{width:100%;height:100%;object-fit:cover}'
 '.cx-p b{display:block;font-size:1.15rem}.cx-p span{display:block;font-size:.84rem;color:var(--brown2)}.cx-p q{display:block;margin:.6rem 0;font-family:var(--serif);font-style:italic;font-size:1.15rem;color:var(--wine)}.cx-p .st{font-size:.85rem;margin:.4rem 0}.cx-p a{font-weight:700;font-size:.88rem}'
 '@media(max-width:700px){.mq{padding:1.2rem 1.1rem 1rem 1.2rem}.mq blockquote p{font-size:1.12rem}.pq p{font-size:1.22rem}}</style>')
H1_CSS = ('<style id="h1s">.hero .ot{font-family:var(--serif);font-weight:600;font-size:clamp(2.2rem,5.4vw,3.8rem);line-height:1.08;letter-spacing:-.01em;margin:0}'
          'article>.h1s{font-size:clamp(1.7rem,3.4vw,2.4rem);line-height:1.18;color:var(--wine);margin:0 0 1rem;text-wrap:balance}@media(max-width:900px){article>.h1s{margin-top:.9rem}}</style>')
PAT = {'A': dict(mh='Lo mejor de la prédica, palabra por palabra', rh='Para pensar esta semana'),
       'B': dict(mh='Momentos para escuchar con calma', rh='Para llevar a casa'),
       'C': dict(mh='Lo que se dijo desde el púlpito', rh='Para conversar en tu casa')}
def pat_of(s):
    if s.get('patron') in PAT: return s['patron']
    return 'ABC'[sum(map(ord, s['slug'])) % 3]

# ---------- página de enseñanza ----------
T = rd('_tools/plantilla-base.html')
def build_page(s):
    t = T; cat = s['cat']; ci = CATS.get(cat); pt = pat_of(s); PT = PAT[pt]
    if cat == 'blog': PT = {k: v.replace('de la prédica', 'de la clase').replace('del predicador', 'del maestro').replace('desde el púlpito', 'en la clase').replace('de lo que se dijo', 'de lo que se dijo en la clase') for k, v in PT.items()}
    old_t = 'La Luz — Pastor Rodrigo Ordóñez'
    old_d = 'Resumen y artículo de la enseñanza «La Luz» del Pastor Rodrigo Ordóñez: ser luz en medio de la oscuridad de los tiempos finales. Ebenezer Antigua.'
    full = s['title'] if (cat == 'blog' and s['speaker'] == 'Ebenezer Antigua') else f'{s["title"]} — {s["speaker"]}'
    if cat == 'pampanitos': full = s['title'] + ', clase bíblica para niños'
    if s.get('seo_title') and cat in ('ensenanza', 'discipulado', 'otro'): full = s['seo_title']   # título SEO (el H1 es s['h1'] si existe; si no, s['title'])
    h1 = s.get('h1')   # H1 buscable al abrir el artículo; el título original queda arriba, igual a la vista
    if h1: full = f'{h1} | {re.sub(r"^(Clase [0-9]+ de Doctrina Básica):.*", r"\1", s["title"])}'
    t = t.replace(old_t, full).replace(old_d, s['desc']).replace('9Gu2oq3Za-E', s['id']).replace('ensenanzas/la-luz/', f'{art_dir(cat)}/{s["slug"]}/')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    j = json.loads(m.group(1))
    pub = TODAY; fp = os.path.join(R, f'{art_dir(cat)}/{s["slug"]}/index.html')
    if os.path.exists(fp):
        mm_ = re.search(r'"datePublished": ?"(\d{4}-\d\d-\d\d)"', open(fp, encoding='utf-8').read())
        if mm_: pub = mm_.group(1)
    mom = s.get('momentos') or []; cit = s.get('citas') or []; refl = s.get('reflexion') or []
    for e in j['@graph']:
        ty = e.get('@type')
        if ty == 'Article':
            e.update(headline=h1 or full, name=s['title'], description=s['desc'], datePublished=pub, dateModified=TODAY, keywords=s['keywords'], about=s['title'])
            if h1: e['alternativeHeadline'] = s['title']
        elif ty == 'BreadcrumbList':
            it = e['itemListElement'][:2]
            if cat == 'blog': it[1] = {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': BLOG_URL}
            if ci: it.append({'@type': 'ListItem', 'position': 3, 'name': ci['label'], 'item': f'https://ebenezerantigua.com/{list_dir(cat)}/'})
            it.append({'@type': 'ListItem', 'position': len(it) + 1, 'name': s['title'], 'item': f'https://ebenezerantigua.com/{art_dir(cat)}/{s["slug"]}/'})
            e['itemListElement'] = it
        elif ty == 'VideoObject':
            h = s['dur']; e.update(uploadDate=s['date'], duration=f'PT{h//3600}H{h%3600//60}M{h%60}S', description=s['desc'])
            if mom: e['hasPart'] = [{'@type': 'Clip', 'name': m_.get('titulo') or f'Momento {i+1}', 'startOffset': int(m_['t']), 'endOffset': int(m_['e']), 'url': f'https://www.youtube.com/watch?v={s["id"]}&t={int(m_["t"])}s'} for i, m_ in enumerate(mom)]
    t = t.replace(m.group(1), json.dumps(j, ensure_ascii=False))
    if cat == 'pampanitos':
        k0 = T.index('<aside class="cta">'); k1 = T.index('<nav class="pn"')
        return PKM.render(s, t, dict(mmss=mmss, reg=reg, SEEK_JS=SEEK_JS, cta=T[k0:k1]))
    pre = t[:t.index('<main>')].replace('</head>', V2_CSS + (H1_CSS if h1 else '') + '</head>', 1); post = t[t.index('<footer'):]
    words = sum(len(plain(x).split()) for x in s['items'] + [p for _, ps in s['sections'] for p in ps] + s['closing'] + [v[1] for v in s['verses']] + [m_['txt'] for m_ in mom])
    mins = max(3, math.ceil(words / 200))
    sl = largo(s['date'])
    ctx = ctx_html(reg[s['slug']]) if s['slug'] in reg else ''
    # ----- bloques -----
    yt = lambda tt: f'https://www.youtube.com/watch?v={s["id"]}&t={int(tt)}s'
    def paras(txt):
        sents = [x for x in re.split(r'(?<=[.?!»])\s+(?=[«¿¡"A-ZÁÉÍÓÚÑ\[])', txt.strip()) if x]
        tot = sum(len(x.split()) for x in sents); n = 1 if tot < 55 else (2 if tot < 115 else 3)
        if n == 1 or len(sents) < 2: return [txt.strip()]
        out, cur, w = [], [], 0; goal = tot / n
        for x in sents:
            cur.append(x); w += len(x.split())
            if w >= goal and len(out) < n - 1: out.append(' '.join(cur)); cur = []; w = 0
        if cur: out.append(' '.join(cur))
        return out
    hilo = s.get('hilo') or {}   # textos cortos que unen los bloques (ver ENSENANZAS, «El hilo»)
    hl = lambda k: ''.join(f'<p class="hl">{esc(x)}</p>' for x in ([hilo[k]] if isinstance(hilo.get(k), str) else hilo.get(k) or []))
    def b_mom_i(i):
        if i >= len(mom): return ''
        m_ = mom[i]; v = ['m1', 'm2', 'm3'][i % 3]; secs_ = max(1, int(m_['e']) - int(m_['t']))
        fig = (f'<figure class="mq {v}"><blockquote>' + capital(''.join(f'<p>{esc(x)}</p>' for x in paras(m_['txt']))) + f'</blockquote><figcaption><a href="{yt(m_["t"])}" data-t="{int(m_["t"])}" target="_blank" rel="noopener">▶ Escúchalo desde el minuto {mmss(m_["t"])}</a>'
               + (f'<span class="mt">{esc(m_["titulo"])}</span>' if m_.get('titulo') else '') + f'<span>{esc(s["speaker"])} · ≈ {max(1, round(secs_/60))} min</span></figcaption></figure>')
        if i == 0:
            return f'<section id="momentos" class="mom"><div class="mom-h"><span class="sum-k">Palabra por palabra</span><h2>{PT["mh"]}</h2></div>{hl("momento1")}{fig}</section>'
        return f'<section id="momento-{i+1}" class="mom mom-n">{hl(f"momento{i+1}")}<span class="mom-k">Palabra por palabra</span>{fig}</section>'
    HM = '<span style="display:inline-block;margin:0 0 .5rem;font:600 .68rem/1 inherit;letter-spacing:.16em;text-transform:uppercase;color:#a07a2c">Con buen humor</span>'
    def pq(c, v=''):
        hm = (v == 'hm' or c.get('humor')); v = 'b' if v == 'hm' else v
        return f'<aside class="pq {v}">{HM if hm else ""}<p>“{esc(c["txt"])}”</p><footer>— {esc(s["speaker"])} · <a href="{yt(c["t"])}" data-t="{int(c["t"])}" target="_blank" rel="noopener">minuto {mmss(c["t"])}</a></footer></aside>'
    def b_sum():
        chips = s['chips']; shown = chips[:6]
        sumv = '<div class="sum-v"><small>Pasajes citados</small>' + ''.join(f'<a href="#versiculos">{esc(c)}</a>' for c in shown) + (f'<a class="mas" href="#versiculos">+{len(chips)-6} más</a>' if len(chips) > 6 else '') + '</div>'
        lis = ''.join(f'<li style="--i:{i}"><span class="n">{i+1:02d}</span><p>{x}</p></li>' for i, x in enumerate(s['items']))
        return hl('resumen') + f'<section id="en-resumen" class="sum"><div class="sum-h"><span class="sum-k">Lectura rápida</span><h2>{esc(s.get("h2_resumen") or "En resumen")}</h2><div class="sum-m"><span>{len(s["items"])} ideas clave</span><span>{mins} min de lectura</span><span>{len(chips)} pasajes citados</span></div></div><ol class="sum-l">{lis}</ol>{sumv}</section>'
    ns = len(s['sections']); place = {}; placeM = {}
    cit_top = cit_end = None; mids = []
    if cit:
        cit_top = cit[0]
        if len(cit) >= 2: cit_end = cit[-1]
        mids = cit[1:-1] if len(cit) >= 3 else []
    mi = {}
    if ns:
        if len(mom) > 1: mi[1] = max(0, round(ns * 0.5) - 1)
        if len(mom) > 2: mi[2] = min(ns - 1, max(mi.get(1, 0) + 1, round(ns * 0.85) - 1))
        for k_, i_ in mi.items(): placeM.setdefault(i_, []).append(b_mom_i(k_))
    fr = [0.3, 0.7, 0.15, 0.85]; used = set(mi.values())
    for k, c in enumerate(mids):
        i = max(0, round(ns * fr[k % 4]) - 1) if ns else 0
        if i in used and i > 0: i -= 1
        if pt == 'C' and i == 0 and ns > 1: i = 1
        while i in place and i < ns - 1: i += 1
        place.setdefault(i, []).append((c, 'b' if k % 2 == 0 else 'c'))
    for k, c in enumerate(s.get('humor') or []):  # bloque aparte, opcional (no cuenta como cita)
        i = min(max(ns - 1, 0), max(0, round(ns * (0.4 + 0.25 * k))))
        place.setdefault(i, []).append((c, 'hm'))
    secs = []
    for i, (n, ps) in enumerate(s['sections']):
        h_ = (f'<section id="{slugify(n)}"><h2>{esc(n)}</h2>' + ''.join((p if p.lstrip().startswith('<') else f'<p>{p}</p>') for p in ps) + '</section>'
              + ''.join((hl('cita2') if c is (mids or [None])[0] else '') + pq(c, v) for c, v in place.get(i, [])) + ''.join(placeM.get(i, [])))
        secs.append((slugify(n), n, h_))
    b_ver = '<section id="versiculos"><h2>Versículos citados</h2>' + hl('versiculos') + '<ul class="vs">' + ''.join(f'<li><b>{esc(r)}</b> {x}</li>' for r, x in s['verses']) + '</ul></section>'
    b_ref = (f'<section id="reflexion" class="refl"><h2>{PT["rh"]}</h2>' + (hl('preguntas') or '<p class="ri">Preguntas para pensar a solas o conversar en familia, a partir de lo que se enseñó.</p>') + '<ol>' + ''.join(f'<li>{esc(x)}</li>' for x in refl) + '</ol></section>') if refl else ''
    CIH = 'Para cerrar' if cat == 'blog' else 'Cierre de la reunión'
    b_cie = f'<section id="cierre"><h2>{CIH}</h2>' + ''.join(f'<p>{p}</p>' for p in s['closing']) + '</section>'
    b_ser = f'<section id="serie" class="cx{" two" if ctx.count("<div class=") >= 2 else ""}" aria-label="Contexto de la serie y del predicador">{ctx}</section>' if ctx else ''
    top_h = pq(cit_top, '') .replace('class="pq "','class="pq lead-q"') if cit_top else ''
    ENDQ = ('citafinal', None, hl('cita3') + pq(cit_end, 'c')) if cit_end else None
    # orden según patrón: (id, etiqueta del índice, html)
    sec_blocks = [(a, b, h_) for a, b, h_ in secs]
    M = ('momentos', 'Palabra por palabra', b_mom_i(0)); S = ('en-resumen', 'En resumen', b_sum())
    V = ('versiculos', 'Versículos citados', b_ver); RF = ('reflexion', PT['rh'], b_ref); CI = ('cierre', CIH, b_cie); SE = ('serie', 'La serie y quién enseña', b_ser)
    EQ = [ENDQ] if ENDQ else []
    if pt == 'A': seq = [M, S] + sec_blocks + [V, RF] + EQ + [CI, SE]
    elif pt == 'B': seq = [S, M] + sec_blocks + [RF, V] + EQ + [CI, SE]
    else: seq = [S] + sec_blocks[:1] + [M] + sec_blocks[1:] + [V] + EQ + [CI, RF, SE]
    seq = [x for x in seq if x[2]]
    falta = [k for k, si in [('resumen', True), ('momento1', len(mom) > 0), ('momento2', len(mom) > 1), ('momento3', len(mom) > 2), ('cita2', bool(mids)), ('cita3', bool(cit_end)), ('versiculos', True), ('preguntas', bool(refl))] if si and not hilo.get(k)]
    if falta and cat in ('ensenanza', 'discipulado', 'otro', 'blog'): print(f'HILO {s["slug"]}: falta texto de unión en {", ".join(falta)} (obligatorio en páginas nuevas; las publicadas antes del 29-dic-2026 no lo llevan)')
    toc = [(a, b) for a, b, _ in seq if b]
    bc = '<a href="../../">Inicio</a>' + ('<a href="../../blog/">Blog</a>' if cat == 'blog' else '<a href="../../ensenanzas/">Enseñanzas</a>') + (f'<a href="../../{list_dir(cat)}/">{ci["label"]}</a>' if ci else '') + f'<span>{esc(s["title"])}</span>'
    meta = f'<span>{spk_html(s["speaker"])}</span>' + (f'<span>·</span><span>{sl}</span>' if not ci else '') + f'<span>·</span><span>{mins} min de lectura</span>'
    cap = (f'Video de la enseñanza, {sl}. ' if not ci else 'Video del mensaje. ')
    T0 = f'<p class="ot">{esc(s["title"])}</p>' if h1 else f'<h1>{esc(s["title"])}</h1>'
    hero = (f'<main><section class="hero"><div class="w wide"><div class="hw yt"><div class="ht"><nav class="bc" aria-label="Migas de pan">{bc}</nav>'
            f'<div class="eyebrow">{esc(s["tag"])} · {ci["one"] if ci else "Enseñanza"}</div>{T0}<div class="meta">{meta}</div></div>'
            f'<figure class="hf yt vid" id="video"><iframe src="https://www.youtube-nocookie.com/embed/{s["id"]}?enablejsapi=1&origin=https://ebenezerantigua.com{("&start=%d" % int(s["inicio"])) if s.get("inicio") else ""}" title="{esc(full)}" allow="accelerometer; encrypted-media; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>'
            f'<figcaption>{cap}<a href="https://www.youtube.com/watch?v={s["id"]}" target="_blank" rel="noopener">Ver en YouTube</a></figcaption></figure></div></div></section>'+SEEK_JS+'\n')
    tocs = ('<div class="w art two"><aside class="tocs" aria-label="Índice de la enseñanza"><nav class="toc" aria-label="Contenido"><b>En esta página</b><ol>'
            + ''.join(f'<li><a href="#{a}">{esc(b)}</a></li>' for a, b in toc)
            + '</ol><div class="tp" aria-hidden="true"><span><i></i></span><small>Leído <em>0%</em></small></div></nav></aside>')
    art = '<article>' + (f'<h1 class="h1s">{esc(h1)}</h1>' if h1 else '') + f'<p class="lead">{esc(s["lead"])}</p>' + top_h + ''.join(h_ for _, _, h_ in seq)
    k = T.index('<p class="nota">'); k2 = T.index('<nav class="pn"')
    art += T[k:k2]
    lst = bycat(cat)
    if cat == 'blog' and s.get('serie'): lst = sorted([q for q in lst if q.get('serie') == s['serie']], key=lambda q: (q.get('parte', 0), q['date']), reverse=True)
    i = next(n for n, p in enumerate(lst) if p['slug'] == s['slug'])
    nxt = lst[i-1] if i > 0 else None; prv = lst[i+1] if i+1 < len(lst) else None
    pn = '<nav class="pn" aria-label="Más enseñanzas">'
    if prv: pn += f'<a href="../../{art_dir(prv["cat"])}/{prv["slug"]}/"><small>← Anterior</small><b>{esc(prv["title"])}</b></a>'
    if nxt: pn += f'<a class="r" href="../../{art_dir(nxt["cat"])}/{nxt["slug"]}/"><small>Siguiente →</small><b>{esc(nxt["title"])}</b></a>'
    pn += '</nav>'
    others = [p for p in lst if p['slug'] != s['slug']]
    near = others[max(0, min(i-1, len(others)-3)):][:3] if i > 0 else others[:3]
    back = f'../../{list_dir(cat)}/' if ci else '../../ensenanzas/'
    more = (f'<section class="more"><h2>{"Más enseñanzas" if not ci else "Más en " + ci["label"]}</h2><div class="eg">' + ''.join(card(p, '../../') for p in near)
            + f'</div><p class="all"><a class="b1" href="{back}">Ver {"todas las enseñanzas" if not ci else "todo en " + ci["label"]}</a></p></section></article></div></main>\n')
    j_ = art.rindex('<aside class="cta">'); art = art[:j_] + pn + art[j_:]
    return pre + hero + tocs + art + more + post

for s in specs.values():
    wr(f'{art_dir(s["cat"])}/{s["slug"]}/index.html', build_page(s))

# ---------- feed (solo enseñanzas) ----------
for s in specs.values():
    if s['cat'] != 'ensenanza' or f'/ensenanzas/{s["slug"]}/</link>' in feed: continue
    d = d_of(s['date'])
    item = (f'<item><title>{esc(s["title"])} — {s["speaker"]}</title><link>https://ebenezerantigua.com/ensenanzas/{s["slug"]}/</link><guid isPermaLink="true">https://ebenezerantigua.com/ensenanzas/{s["slug"]}/</guid>'
            f'<pubDate>{DIA3[d.weekday()]}, {d.day:02d} {MON3[d.month-1]} {d.year} 12:00:00 -0600</pubDate><description>{esc(s["desc"])}</description></item>\n')
    pos = None
    for m in re.finditer(r'<item>.*?<pubDate>\w+, (\d+) (\w+) (\d+)', feed, re.S):
        if f'{m.group(3)}-{MON3.index(m.group(2))+1:02d}-{int(m.group(1)):02d}' < s['date']: pos = m.start(); break
    feed = feed[:pos] + item + feed[pos:] if pos is not None else feed.replace('</channel>', item + '</channel>')
wr('ensenanzas/feed.xml', feed)

# ---------- listados con paginación ----------
def shift(h, e): return re.sub(r'(href|src)="\.\./', lambda m: f'{m.group(1)}="' + '../' * (e + 1), h) if e else h
def pager(base_rel, n, total):  # base_rel: ruta de la 1.ª página desde la actual; páginas numeradas bajo pagina/N/
    if total <= 1: return ''
    def href(k): return base_rel if k == 1 else (base_rel + f'pagina/{k}/')
    out = '<nav class="pager" aria-label="Páginas de enseñanzas">'
    if n > 1: out += f'<a rel="prev" href="{href(n-1)}">← Más recientes</a>'
    out += ''.join((f'<span class="cur" aria-current="page">{k}</span>' if k == n else f'<a href="{href(k)}">{k}</a>') for k in range(1, total + 1))
    if n < total: out += f'<a rel="next" href="{href(n+1)}">Siguiente página →</a>'
    return out + '</nav>'
HS_CSS = ('<style id="hs">.hero.hs{padding:1.5rem 0 1.3rem}.hero.hs .hg{display:grid;grid-template-columns:minmax(0,1fr) minmax(320px,540px);gap:2rem 3rem;align-items:center}'
          '.hero.hs .hgr .lead.sm{display:block;color:rgba(243,230,210,.72)!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0 0 .8rem!important;max-width:none!important;font-size:.78rem!important;line-height:1.45!important;font-family:inherit}'
          '.hero.hs .sbar{margin:0}.hero.hs .sbar label{color:#f0cf7a}.hero.hs .sbar input{flex:1 1 100%;max-width:none;height:2.7rem}.hero.hs .sbar .sc{color:#f3e6d2}.hero.hs .sbar .sc:empty{display:none}'
          '.hero.hs .meta{flex-wrap:nowrap;white-space:nowrap}.hero.hs+.art.idx{padding-top:0}.hero.hs+.art.idx #slist>.eg:first-child{margin-top:1.3rem}'
          '@media(max-width:900px){.hero.hs .hg{grid-template-columns:1fr;gap:1rem}.hero.hs .meta{flex-wrap:wrap;white-space:normal}.hero.hs .meta .mt{white-space:nowrap;font-size:clamp(.6rem,3.25vw,.85rem)}.hero.hs .meta .sp{display:none}}</style>')

PAV_CSS = ('.ec.pc.pw{display:flex;flex-direction:row;align-items:center;text-align:left;gap:1.1rem;padding:1.1rem 1.2rem}.pav{flex:none;width:84px;height:84px;border-radius:50%;overflow:hidden;border:3px solid rgba(226,182,89,.75);background:#3b1220;display:block}'
           '.pav img{width:100%;height:100%;object-fit:cover;display:block}.pav.ini{display:grid;place-items:center;font-family:Georgia,serif;font-size:1.7rem;color:#f0cf7a}.ptx{display:block;min-width:0}.ptx>*{display:block;margin-left:0;padding-left:0!important;padding-right:0!important}.ec.pc.pw .ptx b{display:block;font-size:1.35rem}'
           '.pnone{margin:1.4rem 0;color:#6b4a35}')
DB_CSS = ('<style id="dbgo">.hero .go{display:flex;flex-wrap:wrap;align-items:center;gap:.7rem 1.1rem;margin-top:1.1rem}.hero .go .g1{display:flex;flex-direction:column;gap:.1rem;max-width:34rem;padding:.7rem 1.2rem;border-radius:14px;background:linear-gradient(135deg,#e2b659,#c8963a);color:#2a1d14;text-decoration:none;box-shadow:0 10px 26px -14px rgba(0,0,0,.6);transition:transform .25s}'
          '.hero .go .g1:hover{transform:translateY(-2px)}.hero .go .g1 span{font-size:.68rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;opacity:.75}.hero .go .g1 b{font-size:.98rem;line-height:1.3}'
          '.hero .go .g2{color:#f0cf7a;font-weight:700;font-size:.92rem;text-decoration:none;border-bottom:1px solid rgba(240,207,122,.5);padding-bottom:1px}.hero .go .g2:hover{color:#fff}</style>')
def list_page(items, n, total, dirp, ext, h1, eyebrow, lead, crumbs, extra, title, desc):
    """dirp: carpeta de la 1.ª página (p.ej. 'ensenanzas'); ext: niveles extra de profundidad de ESTA página respecto de ensenanzas/ ."""
    url = f'https://ebenezerantigua.com/{dirp}/' + ('' if n == 1 else f'pagina/{n}/')
    e = ext + (0 if n == 1 else 2); root = '../' * (1 + e)
    base_rel = '../' * (0 if n == 1 else 2) + ('' if n == 1 else '')
    first = './' if n == 1 else '../../'
    chunk = items[(n-1)*PAGE:n*PAGE]
    pre = IDX_PRE.replace('Enseñanzas y prédicas: resúmenes y videos | Ebenezer Antigua', title + (f' · página {n}' if n > 1 else ''))
    old_d = 'Todas las enseñanzas de Ebenezer Antigua (Jocotenango, Antigua Guatemala): video de cada prédica, resumen, puntos principales y versículos citados.'
    pre = pre.replace(old_d, desc).replace('"https://ebenezerantigua.com/ensenanzas/"', f'"{url}"', 4)
    pre = pre.replace(f'content="https://ebenezerantigua.com/ensenanzas/"', f'content="{url}"')
    pre = pre.replace('<link rel="canonical" href="https://ebenezerantigua.com/ensenanzas/">', f'<link rel="canonical" href="{url}">')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', pre, re.S); j = json.loads(m.group(1))
    for g_ in j['@graph']:
        if g_.get('@type') == 'CollectionPage':
            g_.update(url=url, name=h1, description=desc); g_['@id'] = url + '#page'
            g_['mainEntity']['itemListElement'] = [dict(zip(['@type', 'position', 'url', 'name'], ['ListItem', (n-1)*PAGE+i+1, f'https://ebenezerantigua.com/{art_dir(p["cat"])}/{p["slug"]}/', p['title']])) for i, p in enumerate(chunk)]
        if g_.get('@type') == 'BreadcrumbList':
            g_['itemListElement'] = [{'@type': 'ListItem', 'position': i+1, 'name': nm, 'item': it} for i, (nm, it) in enumerate([('Inicio', 'https://ebenezerantigua.com/')] + [(c[0], c[1]) for c in crumbs])]
    pre = pre.replace(m.group(1), json.dumps(j, ensure_ascii=False))
    pre = re.sub(r'(<link rel="alternate" hreflang="es-GT" href=")[^"]*(">)', lambda mm: mm.group(1) + url + mm.group(2), pre)
    pre = re.sub(r'(hreflang="x-default" href=")[^"]*(">)', lambda mm: mm.group(1) + url + mm.group(2), pre)
    if total > 1:
        extra_links = ''
        if n > 1: extra_links += f'<link rel="prev" href="https://ebenezerantigua.com/{dirp}/' + ('' if n == 2 else f'pagina/{n-1}/') + '">'
        if n < total: extra_links += f'<link rel="next" href="https://ebenezerantigua.com/{dirp}/pagina/{n+1}/">'
        pre = pre.replace('</head>', extra_links + '</head>', 1)
    pre = shift(pre, e); post = shift(IDX_POST, e)
    bcs = f'<a href="{root}">Inicio</a>' + ''.join(f'<a href="{c[2](e)}">{c[0]}</a>' for c in crumbs[:-1]) + f'<span>{crumbs[-1][0]}</span>'
    hl = (f'<nav class="bc" aria-label="Migas de pan">{bcs}</nav><div class="eyebrow">{eyebrow}</div><h1>{h1}{f" — página {n}" if n > 1 else ""}</h1>'
          f'<div class="meta"><span class="mt">{len(items)} publicado{"s" if len(items)!=1 else ""} · video, resumen y versículos de cada uno</span>' + (f'<span class="sp">·</span><span><a class="pl" href="{root}predicadores/">Ver por predicador</a></span>' if dirp == 'ensenanzas' else '') + '</div>')
    busc = ('<form class="sbar" role="search" onsubmit="return false"><label for="q">Buscar en todas las enseñanzas</label><input id="q" type="search" placeholder="Busca por tema, predicador o serie…" autocomplete="off" enterkeyhint="search"><span class="sc" id="sc" aria-live="polite"></span></form>') if dirp == 'ensenanzas' else ''
    if dirp == 'ensenanzas':
        hero = (HS_CSS + '<main><section class="hero sm hs"><div class="w wide"><div class="hg"><div class="hgl">' + hl + '</div><div class="hgr">'
                + (f'<p class="lead sm">{lead}</p>' if n == 1 else '') + busc + '</div></div></div></section>\n')
        sres = '<div class="eg" id="sres" hidden></div>'
        lead_html = ''
    else:
        go = ''
        if dirp == 'blog/doctrina-basica':
            f1 = min(items, key=lambda q: q.get('parte', 0)); k1 = re.sub(r'^Clase \d+ de Doctrina Básica: ', '', f1['title'])
            last_n = math.ceil(len(items) / PAGE); last_href = (root + 'blog/doctrina-basica/') + (f'pagina/{last_n}/' if last_n > 1 else '')
            go = (DB_CSS + f'<div class="go"><a class="g1" href="{root}blog/{f1["slug"]}/"><span>Empieza aquí</span><b>Clase {f1.get("parte", 1)}: {esc(k1)}</b></a>'
                  + (f'<a class="g2" href="{last_href}">Ver las primeras clases →</a>' if n != last_n else '') + '</div>')
        hero = f'<main><section class="hero sm"><div class="w wide">{hl}{go}</div></section>\n'
        sres = ''
        lead_html = f'<p class="lead sm">{lead}</p>' if n == 1 else ''
    body = (f'<div class="w art idx"><section>' + lead_html + sres + '<div id="slist"><div class="eg">' + ''.join(card(p, root) for p in chunk) + '</div>'
            + pager(first, n, total) + '</div></section>' + (extra(e, root) if n == 1 else ''))
    if dirp == 'ensenanzas': post = post.replace('</body>', '<script src="/ensenanzas/buscar.js" defer></script></body>')
    return pre + hero + body + post

def write_list(items, dirp, ext, h1, eyebrow, lead, crumbs, extra, title, desc):
    total = max(1, math.ceil(len(items) / PAGE)); made = []
    for n in range(1, total + 1):
        path = f'{dirp}/' + ('' if n == 1 else f'pagina/{n}/') + 'index.html'
        wr(path, list_page(items, n, total, dirp, ext, h1, eyebrow, lead, crumbs, extra, title, desc)); made.append(path)
    # limpiar páginas sobrantes
    pdir = os.path.join(R, dirp, 'pagina')
    if os.path.isdir(pdir):
        import shutil
        for d in os.listdir(pdir):
            if d.isdigit() and int(d) > total: shutil.rmtree(os.path.join(pdir, d))
    return total

def main_extra(e, root):
    out = ''
    cats = [(c, bycat(c)) for c in CATS if bycat(c) and c not in ('discipulado',) + BLOGS]  # Discipulados tiene su enlace propio en el footer
    if cats:
        out += '<section class="cats"><h2>Más contenido</h2><div class="eg">' + ''.join(
            f'<a class="ec" href="{root}ensenanzas/{CATS[c]["slug"]}/"><small>Categoría</small><b>{CATS[c]["label"]}</b><span class="ew">{len(l)} publicado{"s" if len(l)!=1 else ""}</span><span class="ex">{CATS[c]["lead"]}</span></a>' for c, l in cats) + '</div></section>'
    out += '<section class="byp"><h2>Por predicador</h2><ul>'
    for name, sp in sorted(speakers.items(), key=lambda kv: -sum(1 for p in reg.values() if p['speaker'] == kv[0] and p['cat'] not in BLOGS)):
        k = sum(1 for p in reg.values() if p['speaker'] == name and p['cat'] not in BLOGS)
        if k: out += f'<li><a href="{root}predicadores/{sp["slug"]}/">{name}</a> <small>{k} publicada{"s" if k!=1 else ""}</small></li>'
    return out + '</ul></section>'

E_URL = 'https://ebenezerantigua.com/ensenanzas/'
tot_main = write_list(order, 'ensenanzas', 0, 'Enseñanzas', 'Año del Deleite 2026',
    'Aquí encuentras todas nuestras enseñanzas: mira el video, lee el resumen y repasa los versículos. Cada semana subimos nuevas.',
    [('Enseñanzas', E_URL, None)], main_extra, 'Enseñanzas y prédicas: resúmenes y videos | Ebenezer Antigua',
    'Todas las enseñanzas de Ebenezer Antigua (Jocotenango, Antigua Guatemala): video de cada prédica, resumen, puntos principales y versículos citados.')
# el listado principal enlaza a "Ver por predicador" en su hero original; se mantiene en la lead via predicadores/
tots = {'ensenanza': tot_main}
for c, ci in CATS.items():
    lst = bycat(c)
    if not lst: continue
    if c == 'blog':
        lst = sorted(lst, key=lambda p: (p.get('parte', 0), p['date'], p['slug']), reverse=True)
        tots[c] = write_list(lst, list_dir(c), 1, ci['label'], 'Blog', ci['lead'], [('Blog', BLOG_URL, lambda e: '../' * e), (ci['label'], BLOG_URL + 'doctrina-basica/', None)], lambda e, root: '',
            'Doctrina Básica: clases en video con resumen y versículos | Blog Ebenezer Antigua', f'{ci["lead"]} Ebenezer Antigua, Jocotenango, Antigua Guatemala.')
        continue
    if c == 'pampanitos':
        lst = sorted(lst, key=lambda p: (p.get('parte', 0), p['date'], p['slug']), reverse=True)
        tots[c] = write_list(lst, list_dir(c), 1, 'Pampanitos', 'Blog · Niños', ci['lead'], [('Blog', BLOG_URL, lambda e: '../' * e), (ci['label'], BLOG_URL + 'pampanitos/', None)], lambda e, root: '',
            'Pampanitos Kids: clases bíblicas animadas para niños | Blog Ebenezer Antigua', f'{ci["lead"]} Iglesia Cristiana Ebenezer Antigua, Jocotenango, Antigua Guatemala.')
        continue
    tots[c] = write_list(lst, f'ensenanzas/{ci["slug"]}', 1, ci['label'], (f'Enseñanzas · {ci["label"]}' if c != 'discipulado' else 'Discipulado'), ci['lead'],
        ([('Enseñanzas', E_URL, lambda e: '../' * (e) + ('' if e == 0 else '')), (ci['label'], E_URL + ci['slug'] + '/', None)] if c != 'discipulado' else [(ci['label'], E_URL + ci['slug'] + '/', None)]), lambda e, root: '',
        f'{ci["label"]}: resúmenes y videos | Ebenezer Antigua', f'{ci["lead"]} Ebenezer Antigua, Jocotenango, Antigua Guatemala.')

# ---------- /blog/: tarjeta de acceso a «Clases y mensajes» (se actualiza el conteo en cada corrida) ----------
if bycat('blog') or bycat('pampanitos'):
    bp = rd('blog/index.html'); nb = len(bycat('blog')); npk = len(bycat('pampanitos'))
    bcard = (f'<section id="mensajes"><h2>Doctrina Básica</h2><div class="rg"><a class="rc" href="../blog/doctrina-basica/"><small>Video</small><b>Clases de Doctrina Básica, en orden</b>'
             f'<span>{nb} publicado{"s" if nb != 1 else ""}: cada uno con su video, resumen, palabras textuales y los versículos citados.</span></a></div></section>') if nb else ''
    kcard = (f'<section id="ninos"><h2>Niños</h2><div class="rg"><a class="rc" href="../blog/pampanitos/"><small>Pampanitos</small><b>Pampanitos: clases bíblicas animadas para niños</b>'
             f'<span>{npk} publicada{"s" if npk != 1 else ""}: animación, historias, juegos y versículo para memorizar en cada clase.</span></a></div></section>') if npk else ''
    bp = re.sub(r'<section id="(?:mensajes|ninos)">.*?</section>', '', bp, flags=re.S)
    bp = bp.replace('<div class="w art idx"><section id="paginas">', '<div class="w art idx">' + bcard + kcard + '<section id="paginas">', 1)
    wr('blog/index.html', bp)

# ---------- índice de búsqueda (todas las categorías; sin fechas) ----------
def _abs(t): return t if t.startswith('http') else '/' + t
wr('ensenanzas/buscar.json', json.dumps([dict(s=p['slug'], t=p['title'], p=p['speaker'], g=p['card_tag'], e=p['ex'], i=_abs(p['thumb'])) for p in sorted(reg.values(), key=lambda p: (p['date'], p['slug']), reverse=True) if p['cat'] not in BLOGS], ensure_ascii=False, separators=(',', ':')))

# ---------- sitemaps ----------
sm = rd('sitemap.xml'); vs = rd('video-sitemap.xml')
def add_sm(u, pr):
    global sm
    if f'<loc>{u}</loc>' not in sm: sm = sm.replace('</urlset>', f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n</urlset>')
for s in specs.values():
    u = f'https://ebenezerantigua.com/{art_dir(s["cat"])}/{s["slug"]}/'
    add_sm(u, '0.8')
    if f'<loc>{u}</loc>' not in vs:
        vs = vs.replace('</urlset>', f'<url><loc>{u}</loc><video:video><video:thumbnail_loc>https://i.ytimg.com/vi/{s["id"]}/hqdefault.jpg</video:thumbnail_loc><video:title>{esc(s["title"])} — {esc(s["speaker"])}</video:title><video:description>{esc(s["desc"])}</video:description><video:player_loc>https://www.youtube.com/embed/{s["id"]}</video:player_loc><video:duration>{s["dur"]}</video:duration><video:publication_date>{s["date"]}T12:00:00-06:00</video:publication_date><video:family_friendly>yes</video:family_friendly><video:requires_subscription>no</video:requires_subscription><video:uploader info="https://www.youtube.com/@ebenezerantigua">Ebenezer Antigua</video:uploader></video:video></url>\n</urlset>')
for c, tcount in tots.items():
    base = E_URL if c == 'ensenanza' else ('https://ebenezerantigua.com/' + list_dir(c) + '/' if c in BLOGS else E_URL + CATS[c]['slug'] + '/')
    if c != 'ensenanza': add_sm(base, '0.6')
    for n in range(2, tcount + 1): add_sm(base + f'pagina/{n}/', '0.5')
for sp in speakers.values(): add_sm(f'https://ebenezerantigua.com/predicadores/{sp["slug"]}/', '0.7')
if os.environ.get('SITEMAP') == '1': wr('sitemap.xml', sm); wr('video-sitemap.xml', vs)  # normalmente se actualiza a mano con _tools/sitemap.py

# ---------- /predicadores/ y cada predicador ----------
def sub_eg(h, cards_html): return re.sub(r'(<div class="eg">).*?(</div>)', lambda m: m.group(1) + cards_html + m.group(2), h, count=1, flags=re.S)
def mine(n): return sorted([p for p in reg.values() if p['speaker'] == n and p['cat'] not in BLOGS], key=lambda p: (p['date'], p['slug']), reverse=True)
orden_sp = sorted([n for n in speakers if mine(n)], key=lambda n: mine(n)[0]['date'], reverse=True)
pc = ''
def _ini(nom): 
    w = [x for x in nom.split() if x.lower() not in ('de', 'del', 'la')]
    return (w[0][0] + w[-1][0]).upper() if len(w) > 1 else nom[:2].upper()
for n in orden_sp:
    sp = speakers[n]; ps = mine(n); ph = PHOTOS.get(sp['slug'])
    av = (f'<span class="pav"><img src="../fotos/{ph[0]}" alt="{esc(sp.get("tit", sp["pre"]) + " " + sp["nom"])}" width="84" height="84" loading="lazy" style="object-position:{ph[1]}"></span>' if ph else f'<span class="pav ini">{_ini(sp["nom"])}</span>')
    pc += (f'<a class="ec pc pw" href="{sp["slug"]}/">{av}<span class="ptx"><small>{sp.get("tit", sp["pre"])}</small><b>{sp["nom"]}</b><span class="ew">{len(ps)} publicada{"s" if len(ps)!=1 else ""}</span><span class="ex">Última: {esc(ps[0]["title"])}'
           + (f' · {corto(ps[0]["date"])}' if ps[0]['cat'] == 'ensenanza' else '') + '</span></span></a>')
PHERO = ('<main><section class="hero sm hs"><div class="w wide"><div class="hg"><div class="hgl"><nav class="bc" aria-label="Migas de pan"><a href="../">Inicio</a><span>Predicadores</span></nav>'
         '<div class="eyebrow">Ebenezer Antigua</div><h1>Predicadores</h1><div class="meta"><span>Las enseñanzas de cada predicador</span><span>·</span><span><a class="pl" href="../ensenanzas/">Ver todas</a></span></div></div>'
         '<div class="hgr"><p class="lead sm">Elige un predicador para leer sus enseñanzas: cada una tiene su video, un resumen y los versículos que se citaron.</p>'
         '</div></div></div></section>\n'
         '<div class="w art idx"><section><div class="eg">')
PJS = ('<script>(function(){var q=document.getElementById("pq"),c=document.getElementById("psc"),n=document.getElementById("pnone"),L=[].slice.call(document.querySelectorAll(".ec.pc"));'
       'function f(x){return(x||"").toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"")}'
       'q.addEventListener("input",function(){var t=f(q.value.trim()),k=0;L.forEach(function(a){var m=!t||f(a.textContent).indexOf(t)>-1;a.style.display=m?"":"none";if(m)k++});'
       'c.textContent=t?k+(k===1?" resultado":" resultados"):"";n.hidden=k>0})})()</script>')
def _pidx_page(h):
    h = re.sub(r'<style id="hs">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<script>\(function\(\)\{var q=document\.getElementById\("pq"\).*?</script>', '', h, flags=re.S)
    h = re.sub(r'<main>.*?<div class="eg">', lambda m: HS_CSS.replace('</style>', PAV_CSS + '</style>') + PHERO, h, count=1, flags=re.S)
    return h
wr('predicadores/index.html', sub_eg(_pidx_page(pidx), pc))
TPL = rd('predicadores/rodrigo-ordonez/index.html')
def dname(n, sp): return f'{sp.get("tit", sp["pre"])} {sp["nom"]}'
def hero_pf(n, sp, ps):
    ph = PHOTOS.get(sp['slug']); last = ps[0]
    pic = (f'<figure class="pfp"><img src="../../fotos/{ph[0]}" alt="{esc(n)}" width="120" height="120" style="object-position:{ph[1]}"></figure>' if ph else
           f'<figure class="pfp ini" aria-hidden="true"><span>{"".join(w[0] for w in sp["nom"].split()[:2]).upper()}</span></figure>')
    th = last['thumb'] if last['thumb'].startswith('http') else '../../' + last['thumb']
    return (f'<section class="hero sm pf"><div class="w wide"><nav class="bc" aria-label="Migas de pan"><a href="../../">Inicio</a><a href="../">Predicadores</a><span>{esc(n)}</span></nav>'
            f'<div class="pfg"><div class="pfl">{pic}<div><div class="eyebrow">{sp.get("tit", sp["pre"])} · Enseñanzas</div><h1>{esc(dname(n, sp))}</h1><div class="meta"><span>{len(ps)} publicada{"s" if len(ps)!=1 else ""} · Ebenezer Antigua, Jocotenango</span></div></div></div>'
            f'<a class="lastv" href="../../ensenanzas/{last["slug"]}/"><span class="lvt"><img src="{th}" alt="{esc(last["title"])}" width="320" height="180" loading="eager"></span><small>Última enseñanza</small><b>{esc(last["title"])}</b></a></div></div></section>')
def set_url(h, old, new): return h.replace(old, new)
for n in orden_sp:
    sp = speakers[n]; ps = mine(n)
    path = f'predicadores/{sp["slug"]}/index.html'
    h = rd(path) if os.path.exists(os.path.join(R, path)) else None
    if h is None:
        h = TPL.replace('rodrigo-ordonez', sp['slug']).replace('Pastor Rodrigo Ordóñez', n).replace('Rodrigo Ordóñez', sp['nom']).replace('el pastor ' + sp['nom'], 'el ' + sp['pre'].lower() + ' ' + sp['nom']).replace('del pastor ' + sp['nom'], 'del ' + sp['pre'].lower() + ' ' + sp['nom'])
        h = h.replace('"honorificPrefix": "Pastor"', f'"honorificPrefix": "{sp["pre"]}"')
    h = re.sub(r'\bdel (pastora|hna\.|maestra)', r'de la \1', re.sub(r'\bel (pastora|hna\.|maestra)', r'la \1', h)).replace('del hno. ', 'del hermano ').replace('el hno. ', 'el hermano ').replace('de la hna. ', 'de la hermana ')   # género del título
    h = re.sub(r'<section class="hero sm[^"]*">.*?</section>', lambda m: hero_pf(n, sp, ps), h, count=1, flags=re.S)
    others = ''.join(f'<li><a href="../{speakers[o]["slug"]}/">{o}</a></li>' for o in orden_sp if o != n)
    h = re.sub(r'(<h2>Otros predicadores</h2><ul>).*?(</ul>)', lambda m: m.group(1) + others + m.group(2), h, count=1, flags=re.S)
    h = re.sub(r'<nav class="pager"[^>]*>.*?</nav>', '', h, flags=re.S); h = re.sub(r'<link rel="(?:prev|next)" href="[^"]*">', '', h)
    total_p = max(1, math.ceil(len(ps) / PAGE_P)); base_url = f'https://ebenezerantigua.com/predicadores/{sp["slug"]}/'
    for k in range(1, total_p + 1):
        chunk = ps[(k-1)*PAGE_P:k*PAGE_P]
        hk = re.sub(r'(<div class="eg">).*?(</div>)', lambda m: m.group(1) + ''.join(card(p, '../../') for p in chunk) + m.group(2) + '<!--PG-->', h, count=1, flags=re.S)
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', hk, re.S); j = json.loads(m.group(1))
        url = base_url + ('' if k == 1 else f'pagina/{k}/')
        for e in j['@graph']:
            if e.get('@type') == 'CollectionPage':
                e['mainEntity']['itemListElement'] = [dict(zip(['@type', 'position', 'url', 'name'], ['ListItem', (k-1)*PAGE_P+i+1, f'https://ebenezerantigua.com/ensenanzas/{p["slug"]}/', p['title']])) for i, p in enumerate(chunk)]
                if k > 1: e['url'] = url; e['@id'] = url + '#page'
        hk = hk.replace(m.group(1), json.dumps(j, ensure_ascii=False))
        hk = hk.replace('</head>', (f'<link rel="prev" href="{base_url}' + ('' if k == 2 else f'pagina/{k-1}/') + '">' if k > 1 else '') + (f'<link rel="next" href="{base_url}pagina/{k+1}/">' if k < total_p else '') + '</head>', 1) if total_p > 1 else hk
        if k == 1: wr(path, hk.replace('<!--PG-->', pager('./', 1, total_p))); continue
        hk = hk.replace(f'<link rel="canonical" href="{base_url}">', f'<link rel="canonical" href="{url}">').replace(f'hreflang="es-GT" href="{base_url}"', f'hreflang="es-GT" href="{url}"').replace(f'hreflang="x-default" href="{base_url}"', f'hreflang="x-default" href="{url}"').replace(f'<meta property="og:url" content="{base_url}">', f'<meta property="og:url" content="{url}">')
        hk = re.sub(r'(<title>)(.*?)( \| Ebenezer Antigua</title>)', lambda m: f'{m.group(1)}{m.group(2)} · página {k}{m.group(3)}', hk, count=1)
        hk = hk.replace(f'<h1>{esc(dname(n, sp))}</h1>', f'<h1>{esc(dname(n, sp))} — página {k}</h1>', 1)
        hk = re.sub(r'<p class="lead sm">.*?</p>', '', hk, count=1, flags=re.S)
        hk = shift(hk, 2).replace('<!--PG-->', pager('../../', k, total_p))
        hk = hk.replace(f'<span>{esc(dname(n, sp))}</span></nav>', f'<a href="../../">{esc(dname(n, sp))}</a><span>Página {k}</span></nav>', 1)
        wr(f'predicadores/{sp["slug"]}/pagina/{k}/index.html', hk)
    pdir = os.path.join(R, 'predicadores', sp['slug'], 'pagina')
    if os.path.isdir(pdir):
        import shutil
        for d in os.listdir(pdir):
            if d.isdigit() and int(d) > total_p: shutil.rmtree(os.path.join(pdir, d))
    for k in range(2, total_p + 1): add_sm(base_url + f'pagina/{k}/', '0.5')
if os.environ.get('SITEMAP') == '1': wr('sitemap.xml', sm)

# ---------- páginas sin video (p. ej. La Oración): solo se añade el bloque de contexto ----------
SIN_VIDEO = ['la-oracion']
for slug in SIN_VIDEO:
    path = f'ensenanzas/{slug}/index.html'
    if not os.path.exists(os.path.join(R, path)) or slug not in reg: continue
    h = rd(path)
    h = re.sub(r'<style id="v2">.*?</style>', '', h, flags=re.S); h = re.sub(r'<section id="serie"[^>]*>.*?</section>(?=<p class="nota">)', '', h, flags=re.S)
    h = h.replace('<li><a href="#serie">La serie y quién enseña</a></li>', '')
    c = ctx_html(reg[slug])
    if c:
        two = ' two' if c.count('<div class=') >= 2 else ''
        h = h.replace('</head>', V2_CSS + '</head>', 1)
        h = h.replace('<p class="nota">', f'<section id="serie" class="cx{two}" aria-label="Contexto de la serie y del predicador">{c}</section><p class="nota">', 1)
        h = h.replace('<li><a href="#cierre">Cierre de la reunión</a></li>', '<li><a href="#cierre">Cierre de la reunión</a></li><li><a href="#serie">La serie y quién enseña</a></li>', 1)
    wr(path, h)
print('páginas nuevas:', len(specs), '· predicadores:', len(orden_sp), '· enseñanzas:', len(order), '· discipulados:', len(bycat('discipulado')), '· otros:', len(bycat('otro')), '· páginas de listado:', tots)
import subprocess
subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fechas.py')], check=True)
if sys.argv[1:]: subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'revisar.py'), *sys.argv[1:]])   # avisos de redacción; nunca detiene
