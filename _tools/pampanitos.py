"""Plantilla PAMPANITOS (clases para niños): una animación, no un artículo. Sin párrafos.
Estándar de la serie (ver doc VIDEOS, «ESTANDAR PAMPANITOS»): escena animada en caricatura simple desde el primer instante
(solo CSS). Todo el texto siempre visible (nada colapsado, sin juegos). Estilos e interacciones compartidos: blog/pampanitos/pk.css y pk.js.
La llama nueva-ensenanza.py: render(s, t, G) devuelve la página completa. `kids` (en el JSON de la clase) define el contenido."""
import re, json, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pk_escenas import ESCENAS

def esc(x): return html.escape(str(x), quote=False)
def qa(x): return html.escape(str(x), quote=True)

# ---------------- personaje: Pampanito, el guía del sitio (un pámpano, brote de vid). El HERO de cada clase es una animación propia del tema: ver pk_escenas.py ----------------
def _pamp_inner():
    return ('<g class="pkp-b" stroke="#3b2a1c" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M50 132v24M70 132v24" fill="none"/><ellipse cx="45" cy="158" rx="11" ry="5.5" fill="#5b1f2e"/><ellipse cx="75" cy="158" rx="11" ry="5.5" fill="#5b1f2e"/>'
            '<path d="M36 92Q60 82 84 92L80 134Q60 142 40 134Z" fill="#8a9a3f"/><path d="M38 112l8-7 8 7 8-7 8 7 8-7 8 7" fill="none" stroke="#5d6b24"/>'
            '<path d="M37 98Q22 110 24 126" fill="none"/><circle cx="24" cy="129" r="5" fill="#f9ecd0"/>'
            '<g stroke-width="1.6"><circle cx="13" cy="134" r="4.6" fill="#7a2f4a"/><circle cx="21" cy="140" r="4.6" fill="#7a2f4a"/><circle cx="12" cy="143" r="4.6" fill="#7a2f4a"/><circle cx="20" cy="148" r="4.6" fill="#7a2f4a"/></g>'
            '<g class="pkp-arm"><path d="M83 98Q100 92 104 74" fill="none"/><circle cx="105" cy="70" r="5" fill="#f9ecd0"/></g>'
            '<circle cx="60" cy="56" r="34" fill="#f9ecd0"/>'
            '<g class="pkp-curl"><path d="M60 22Q57 8 69 8Q80 10 77 19Q74 25 68 22" fill="none"/><path d="M72 9Q86 -2 97 8Q84 19 72 9Z" fill="#8a9a3f" stroke-width="2.5"/></g>'
            '<g class="pkp-eyes" stroke="none"><circle cx="49" cy="54" r="3.4" fill="#3b2a1c"/><circle cx="71" cy="54" r="3.4" fill="#3b2a1c"/></g>'
            '<ellipse cx="40" cy="66" rx="5" ry="3.2" fill="#f4b79b" opacity=".7" stroke="none"/><ellipse cx="80" cy="66" rx="5" ry="3.2" fill="#f4b79b" opacity=".7" stroke="none"/>'
            '<path d="M51 66Q60 76 69 66" fill="none"/></g>')
def pampanito(cls='pkp'):
    return f'<svg class="{cls}" viewBox="0 -6 120 176" role="img" aria-label="Pampanito, el pámpano amigo">{_pamp_inner()}</svg>'

# ---------------- etapas de la plantita (siempre buenas: semilla, crece, florece) ----------------
def stage_svgs():
    sun = '<circle cx="320" cy="62" r="30" fill="#f7d86e" stroke="#3b2a1c" stroke-width="2.4"/><circle cx="310" cy="58" r="2.8" fill="#3b2a1c"/><circle cx="330" cy="58" r="2.8" fill="#3b2a1c"/><path d="M309 70q11 10 22 0" stroke="#3b2a1c" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    soil = '<path d="M0 262Q110 236 200 258T400 248V320H0Z" fill="#b98a58" stroke="#3b2a1c" stroke-width="2.2"/>'
    leaf = lambda d, f='#8a9a3f': f'<path d="{d}" fill="{f}" stroke="#3b2a1c" stroke-width="2.4" stroke-linejoin="round"/>'
    sp = lambda x, y, w: f'<path class="sp" style="--w:{w}s" d="M{x} {y-10}l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#f7d86e" stroke="#3b2a1c" stroke-width="1.6"/>'
    dr = lambda x, w: f'<path class="dr" style="--w:{w}s" d="M{x} 130q-7 12 0 17 7-5 0-17z" fill="#9fd3e6" stroke="#3b2a1c" stroke-width="1.8"/>'
    s1 = ('<g class="st s1"><svg viewBox="0 0 400 320">' + sun + soil + '<g class="grow"><path d="M200 252v-34" stroke="#3b2a1c" stroke-width="4" stroke-linecap="round"/>' + leaf('M200 222Q176 196 150 206Q168 232 200 222Z') + leaf('M200 218Q226 188 252 198Q234 226 200 218Z') + '</g>' + dr(150, 0) + dr(250, 1.1) + '</svg></g>')
    s2 = ('<g class="st s2"><svg viewBox="0 0 400 320">' + sun + soil + '<g class="grow"><path d="M200 252Q196 200 204 150" fill="none" stroke="#3b2a1c" stroke-width="4.5" stroke-linecap="round"/>'
          + leaf('M200 226Q168 208 140 224Q166 248 200 226Z') + leaf('M202 204Q236 184 264 200Q238 226 202 204Z') + leaf('M203 172Q176 150 148 160Q172 186 203 172Z') + leaf('M205 156Q238 134 262 148Q240 176 205 156Z') + '</g>' + dr(120, 0) + dr(280, .7) + dr(200, 1.4) + sp(300, 150, 0) + '</svg></g>')
    heart = '<path class="glow" d="M200 220C120 170 128 98 176 98c18 0 24 10 24 20 0-10 6-20 24-20 48 0 56 72-24 122z" fill="#f08aa0" stroke="#3b2a1c" stroke-width="3" stroke-linejoin="round"/>'
    s3 = ('<g class="st s3"><svg viewBox="0 0 400 320">' + sun + soil + '<g class="grow"><path d="M200 252v-30" stroke="#3b2a1c" stroke-width="4.5" stroke-linecap="round"/>' + leaf('M200 240Q160 222 128 240Q160 262 200 240Z') + leaf('M200 236Q240 216 272 234Q240 258 200 236Z') + heart
          + '<g stroke="#3b2a1c" stroke-width="1.8"><circle cx="86" cy="200" r="9" fill="#7a2f4a"/><circle cx="102" cy="200" r="9" fill="#7a2f4a"/><circle cx="94" cy="214" r="9" fill="#7a2f4a"/><circle cx="314" cy="206" r="9" fill="#7a2f4a"/><circle cx="298" cy="206" r="9" fill="#7a2f4a"/><circle cx="306" cy="220" r="9" fill="#7a2f4a"/></g></g>'
          + sp(120, 90, 0) + sp(290, 120, .5) + sp(70, 150, 1) + sp(340, 170, 1.4) + sp(200, 60, .8) + '</svg></g>')
    return '<div class="pk-stage pk-card" role="img" aria-label="Una plantita que crece y florece">' + s1 + s2 + s3 + '</div>'

# ---------------- bloques ----------------
def lt(txt): return f'<p class="pk-lt">{esc(txt)}</p>' if txt else ''
def en(txt): return f'<p class="pk-lt pk-end">{esc(txt)}</p>' if txt else ''
def sec(id_, title, kicker, inner, intro='', end=''):
    return (f'<section id="{id_}" class="pk-s pk-r"><div class="pk-h">{pampanito()}<div><small>{esc(kicker)}</small><h2>{esc(title)}</h2></div></div>{lt(intro)}{inner}{en(end)}</section>')


def pnav(prv, nxt, cls, label=''):
    def one(q, lab, arrow, right):
        if not q: return f'<span class="pk-na off{" r" if right else ""}" aria-disabled="true"><i aria-hidden="true">{arrow}</i><span><small>{lab}</small></span></span>'
        return f'<a class="pk-na{" r" if right else ""}" href="../{q["slug"]}/" rel="{"next" if right else "prev"}" title="{qa(q["title"])}"><i aria-hidden="true">{arrow}</i><span><small>{lab}</small><b>{esc(q["title"].split(": ", 1)[-1])}</b></span></a>'
    return f'<nav class="pk-pn {cls}" aria-label="Clases de Pampanitos">{one(prv, "Anterior", "‹", False)}{f'<span class="pk-nl">{esc(label)}</span>' if label else ''}{one(nxt, "Siguiente", "›", True)}</nav>'

def render(s, t, G):
    K = s['kids']; mmss = G['mmss']; reg = G['reg']; T = K.get('textos', {})
    yt = lambda tt: f'https://www.youtube.com/watch?v={s["id"]}&t={int(tt)}s'
    link = lambda tt, txt: f'<a href="{yt(tt)}" data-t="{int(tt)}" target="_blank" rel="noopener">{txt}</a>'
    serie, parte, tot = s.get('serie', ''), s.get('parte', 0), s.get('serie_total', 0)
    mem = sorted([q for q in reg.values() if q['cat'] == 'pampanitos' and q.get('serie') == serie], key=lambda q: (q.get('parte', 0), q['date']))
    tot = max([tot] + [q.get('parte', 0) for q in mem])
    pre = t[:t.index('<main>')]; post = t[t.index('<footer'):].replace('<script src="../../ensenanza.js" defer></script>', '')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', pre, re.S); j = json.loads(m.group(1))
    for e in j['@graph']:
        if e.get('@type') == 'Article':
            e.update(audience={'@type': 'Audience', 'audienceType': 'Niños'}, isFamilyFriendly=True, educationalUse='Clase bíblica para niños', learningResourceType='Clase en video con actividades', articleSection='Pampanitos')
        if e.get('@type') == 'VideoObject': e['isFamilyFriendly'] = True
    pre = pre.replace(m.group(1), json.dumps(j, ensure_ascii=False)).replace('</head>', '<link rel="stylesheet" href="../pampanitos/pk.css?v=8"></head>', 1)
    prv = max([q for q in mem if q.get('parte', 0) < parte], key=lambda q: q['parte'], default=None); nxt = min([q for q in mem if q.get('parte', 0) > parte], key=lambda q: q['parte'], default=None)
    # ---- hero: escena + título + intro con botón + video (en escritorio: dos columnas sobre la escena) ----
    words = ''.join(f'<span style="--i:{i}">{esc(w)}</span> ' for i, w in enumerate(K['h1'].split()))
    jumps = ''.join(f'<li><a href="{yt(x[1])}" data-t="{int(x[1])}" target="_blank" rel="noopener"><b>{mmss(x[1])}</b> {esc(x[0])}</a></li>' for x in K['saltos'])
    ini = f'&start={int(s["inicio"])}' if s.get('inicio') else ''
    esc_fn = ESCENAS.get(K.get('escena'))
    art = esc_fn() if esc_fn else ''
    hero = (f'<main class="pk"><script>document.documentElement.className+=" pk-js"</script><section class="pk-hero"><div class="pk-bc"><div class="pk-w"><nav class="bc" aria-label="Migas de pan"><a href="../../">Inicio</a><a href="../../blog/">Blog</a><a href="../../blog/pampanitos/">Pampanitos</a><span>{esc(K["h1"])}</span></nav>{pnav(prv, nxt, "pk-pt")}</div></div>'
            f'<div class="pk-hg pk-w"><div class="pk-ht"><span class="pk-eb">{esc(serie)} · Clase {parte} de {tot}</span><h1>{words}</h1><p class="pk-sub">{esc(K["sub"])}</p>'
            f'<p class="pk-meta">{esc(s["speaker"])} · {max(1, round(s["dur"]/60))} min · Iglesia Cristiana Ebenezer Antigua</p>'
            f'<div class="pk-intro pk-card"><div class="pk-say-row">{pampanito()}<b>Pampanito te cuenta</b></div><p class="pk-itx">{esc(K["intro"])}</p></div></div>'
            f'<div class="pk-art pk-card">{art}</div></div></section><div class="pk-w">'
            f'<section class="pk-s pk-vsec"><div class="pk-vslot"><div class="pk-video" id="video"><iframe src="https://www.youtube-nocookie.com/embed/{s["id"]}?enablejsapi=1&origin=https://ebenezerantigua.com{ini}" title="{qa(s["title"])}" allow="accelerometer; encrypted-media; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div>')
    SEEK = G['SEEK_JS']
    b_jump = f'<ul class="pk-jump" aria-label="Saltar a una parte del video">{jumps}</ul></section>'
    # ---- qué aprenderemos ----
    learn = '<ul class="pk-learn">' + ''.join(f'<li class="pk-card pk-r" style="--i:{i}"><span class="em" style="--i:{i}" aria-hidden="true">{e}</span>{esc(x)}</li>' for i, (e, x) in enumerate(K['aprender'])) + '</ul>'
    b_learn = sec('hoy-aprendemos', 'Hoy aprendemos', 'Pampanito te cuenta', learn, T.get('aprender_i'), T.get('aprender_c'))
    # ---- plantita ----
    pills = ''.join(f'<button class="pk-pill p{i+1}" type="button"><span class="n">{i+1}</span><b>{esc(p[0])}</b><span class="t">{esc(p[1])}</span></button>' for i, p in enumerate(K['pasos']))
    b_steps = sec('la-plantita', K['pasos_titulo'], 'Toca y mira crecer', f'<div class="pk-steps" data-step="1">{stage_svgs()}<div class="pk-pills">{pills}</div></div>', T.get('pasos_i'), T.get('pasos_c'))
    # ---- bloques propios de la clase ----
    extra = ''
    for b in K.get('bloques', []):
        if b['tipo'] == 'tira':
            li = ''.join(f'<li class="pk-card pk-r" style="--i:{i}"><span class="em" style="--i:{i}" aria-hidden="true">{e}</span>{esc(x)}</li>' for i, (e, x) in enumerate(b['paneles']))
            more = f'<p class="pk-more">{link(b["t"], "▶ " + esc(b["t_txt"]) + " (minuto " + mmss(b["t"]) + ")")}</p>' if b.get('t') else ''
            ttl = esc(b['titulo']) + (f' <span class="pk-ref">{esc(b["ref"])}</span>' if b.get('ref') else '')
            extra += (f'<section id="{b["id"]}" class="pk-s pk-r"><div class="pk-h">{pampanito()}<div><small>{esc(b["kicker"])}</small><h2>{ttl}</h2></div></div>{lt(b.get("intro"))}<ul class="pk-strip">{li}</ul>{more}{en(b.get("cierre"))}</section>')
    # ---- palabra por palabra ----
    emo = ['🎵', '🍇', '🌼', '🌟']
    mo = ''
    for i, m_ in enumerate(s.get('momentos') or []):
        mo += (f'<div class="pk-card pk-mo"><div class="pk-mh"><span class="em" aria-hidden="true">{emo[i % 4]}</span><span><b>{esc(m_["titulo"])}</b><small>Minuto {mmss(m_["t"])}</small></span></div>'
               f'<blockquote>«{esc(m_["txt"])}»<br>{link(m_["t"], "▶ Escúchalo en el minuto " + mmss(m_["t"]))}</blockquote></div>')
    b_mom = sec('palabra-por-palabra', 'Palabra por palabra', 'Lo que se dijo en la clase', f'<div class="pk-mom">{mo}</div>', T.get('momentos_i'), T.get('momentos_c')) if mo else ''
    # ---- citas (globos de Pampanito) ----
    says = ''.join(f'<div class="pk-say pk-r" style="--i:{i}">{pampanito()}<p class="pk-bub">“{esc(c["txt"])}”<a href="{yt(c["t"])}" data-t="{int(c["t"])}" target="_blank" rel="noopener">▶ minuto {mmss(c["t"])}</a></p></div>' for i, c in enumerate(s.get('citas') or []))
    b_cit = sec('frases-para-recordar', 'Frases para recordar', 'Pampanito dice', f'<div class="pk-says">{says}</div>', T.get('citas_i'), T.get('citas_c')) if says else ''
    # ---- versículo ----
    V = K['versiculo']; vw = ''.join(f'<span>{esc(w)}</span>' for w in V['texto'].split())
    b_ver = (f'<section id="versiculo" class="pk-s pk-r">{lt(T.get("versiculo_i"))}<div class="pk-verse pk-card"><span class="big" aria-hidden="true">💛</span><small class="pk-vr">VERSÍCULO PARA ANALIZAR</small><div class="pk-vw">{vw}</div><div class="pk-vr">{esc(V["ref"])}</div></div>{en(T.get("versiculo_c"))}</section>')
    # ---- preguntas ----
    qs = ''.join(f'<li class="pk-card pk-r" style="--i:{i}">{esc(x)}</li>' for i, x in enumerate(s.get('reflexion') or []))
    b_q = sec('para-conversar', 'Para conversar en casa', 'Con mamá, papá o tu maestra', f'<ol class="pk-qs">{qs}</ol>', T.get('preguntas_i')) if qs else ''
    # ---- cierre de la clase ----
    C = K.get('cierre')
    b_cie = ''
    if C:
        li = ''.join(f'<li><span aria-hidden="true">{e}</span>{esc(x)}</li>' for e, x in C['lineas'])
        b_cie = sec('para-cerrar', C['titulo'], 'Para llevar a casa', f'<div class="pk-close pk-card"><ul>{li}</ul>' + (f'<p class="pk-bye">{esc(C["despedida"])}</p>' if C.get('despedida') else '') + '</div>')
    # ---- racimo de la serie + navegación ----
    pub = {q.get('parte', 0): q for q in mem}
    others = ''.join(f'<li><a href="../{q["slug"]}/">Clase {q.get("parte", 0)}: {esc(q["title"].split(": ", 1)[-1])}</a></li>' for q in mem if q['slug'] != s['slug'])
    hubs = ('<li><a href="../pampanitos/">Todas las clases de Pampanitos</a></li><li><a href="../../horarios-de-culto-antigua-guatemala/">Horarios de culto</a></li>'
            '<li><a href="../../iglesia-cristiana-antigua-guatemala/">Visita la Iglesia Cristiana Ebenezer Antigua</a></li><li><a href="../../cultos-en-vivo/">Cultos en vivo</a></li>')
    b_ser = f'<ul class="pk-links pk-r">{others}{hubs}</ul>'
    prv = max([q for q in mem if q.get('parte', 0) < parte], key=lambda q: q['parte'], default=None); nxt = min([q for q in mem if q.get('parte', 0) > parte], key=lambda q: q['parte'], default=None)
    pn = pnav(prv, nxt, 'pk-pb', f'Clase {parte} de {tot}')
    body = hero + b_jump + b_learn + b_steps + extra + b_mom + b_cit + b_ver + b_q + b_cie + pn + b_ser
    end = '</div><div class="w art">' + G['cta'] + '</div></main>\n' + SEEK + '<script src="../pampanitos/pk.js?v=6" defer></script>\n'
    return pre + body + end + post
