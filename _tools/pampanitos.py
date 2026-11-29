"""Plantilla PAMPANITOS (clases para niños): una animación, no un artículo. Sin párrafos.
Estándar de la serie (ver doc VIDEOS, «ESTANDAR PAMPANITOS»): escena animada en caricatura simple desde el primer instante
(solo CSS), siempre positiva; los temas difíciles quedan solo en el texto. Estilos y juegos compartidos: blog/pampanitos/pk.css y pk.js.
La llama nueva-ensenanza.py: render(s, t, G) devuelve la página completa. `kids` (en el JSON de la clase) define el contenido."""
import re, json, html

def esc(x): return html.escape(str(x), quote=False)
def qa(x): return html.escape(str(x), quote=True)

# ---------------- personaje: Pampanito (un pámpano, brote de vid) ----------------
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

def _grapes(x, y, s=1, d=0):
    c = ''.join(f'<circle cx="{a}" cy="{b}" r="9" fill="#7a2f4a" stroke="#3b2a1c" stroke-width="1.8"/>' for a, b in [(-14, 6), (0, 6), (14, 6), (-7, 20), (7, 20), (0, 33)])
    return (f'<g transform="translate({x} {y}) scale({s})"><g class="pk-gr" style="--w:{d}s"><path d="M0 -26v26" stroke="#3b2a1c" stroke-width="2.4" fill="none"/>'
            f'<path d="M0 -20Q16 -34 30 -24Q16 -12 0 -20Z" fill="#8a9a3f" stroke="#3b2a1c" stroke-width="2"/>{c}</g></g>')
def _cloud(x, y, d):
    return (f'<g transform="translate({x} {y})"><g class="pk-cl" style="--d:{d}s"><path d="M0 40q-6-28 24-28 6-20 32-12 22-8 30 14 24-2 22 26z" fill="#fff" stroke="#3b2a1c" stroke-width="2.2" stroke-linejoin="round"/></g></g>')
def _bfly(x, y, d):
    return (f'<g transform="translate({x} {y})"><g class="pk-bf" style="--w:{d}s"><g class="wg"><ellipse cx="-8" cy="-3" rx="8" ry="6" fill="#e2b659" stroke="#3b2a1c" stroke-width="1.6"/><ellipse cx="8" cy="-3" rx="8" ry="6" fill="#e2b659" stroke="#3b2a1c" stroke-width="1.6"/></g><path d="M0-6v12" stroke="#3b2a1c" stroke-width="2"/></g></g>')
def _flower(x, y, d):
    return (f'<g transform="translate({x} {y})"><g class="pk-gr" style="--w:{d}s"><path d="M0 0v18" stroke="#5d6b24" stroke-width="2.4"/>'
            + ''.join(f'<circle cx="{a}" cy="{b}" r="4.4" fill="#fff" stroke="#3b2a1c" stroke-width="1.4"/>' for a, b in [(0, -8), (7, -2), (-7, -2), (4, 6), (-4, 6)])
            + '<circle r="3.6" fill="#e2b659" stroke="#3b2a1c" stroke-width="1.2"/></g></g>')

def scene():
    rays = ''.join(f'<path d="M0 -52v-14" transform="rotate({a})"/>' for a in range(0, 360, 30))
    sheep = ('<g transform="translate(262 352)"><g class="pk-gr" style="--w:.4s"><path d="M-10 26v14M10 26v14" stroke="#3b2a1c" stroke-width="3" stroke-linecap="round"/>'
             '<ellipse cy="14" rx="28" ry="20" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.4"/><circle cx="-22" cy="4" r="10" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="22" cy="2" r="11" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/>'
             '<ellipse cx="-30" cy="16" rx="12" ry="11" fill="#f2dcc0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="-33" cy="14" r="2" fill="#3b2a1c"/><path d="M-36 21q4 3 8 0" stroke="#3b2a1c" stroke-width="1.8" fill="none"/></g></g>')
    return ('<svg class="pk-scene pk-sc-m" viewBox="0 0 800 440" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            '<g class="pk-sun" transform="translate(690 182)"><g class="rays" stroke="#e2b659" stroke-width="5" stroke-linecap="round">' + rays + '</g>'
            '<g class="core"><circle r="40" fill="#f7d86e" stroke="#3b2a1c" stroke-width="2.6"/><circle cx="-13" cy="-5" r="3.2" fill="#3b2a1c"/><circle cx="13" cy="-5" r="3.2" fill="#3b2a1c"/><path d="M-14 8q14 13 28 0" stroke="#3b2a1c" stroke-width="2.8" fill="none" stroke-linecap="round"/></g></g>'
            + _cloud(70, 150, 52) + _cloud(360, 170, 64) + _cloud(520, 120, 44) + _cloud(230, 40, 58) + _cloud(600, 30, 48)
            + '<path d="M0 285Q130 225 270 268T540 255T800 245V440H0Z" fill="#d3dfa6" stroke="#3b2a1c" stroke-width="2"/>'
            '<path d="M0 330Q210 268 410 318T800 296V440H0Z" fill="#a9c063" stroke="#3b2a1c" stroke-width="2"/>'
            '<g stroke="#6b7a2f" stroke-width="3" fill="none" stroke-linecap="round"><path d="M60 345Q150 318 250 338"/><path d="M330 330Q430 308 540 326"/><path d="M600 320Q690 300 780 316"/></g>'
            + _grapes(120, 322, .8, 0) + _grapes(190, 332, .7, .6) + _grapes(380, 312, .8, 1.1) + _grapes(470, 322, .7, 1.7) + _grapes(650, 308, .8, 2.2)
            + '<path d="M0 392Q260 350 520 384T800 372V440H0Z" fill="#8aa545" stroke="#3b2a1c" stroke-width="2"/>'
            + _flower(60, 402, 0) + _flower(150, 410, .8) + _flower(330, 398, 1.4) + _flower(720, 396, .5) + _flower(770, 408, 1.1) + sheep
            + _bfly(330, 250, 0) + _bfly(500, 205, 2)
            + '<g class="pk-hp"><svg x="500" y="208" width="150" height="220" viewBox="0 -6 120 176" overflow="visible">' + _pamp_inner() + '</svg></g></svg>')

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

# ---------------- escena de escritorio (integrada al hero: título y video encima, Pampanito abajo en el centro) ----------------
def _sun(x, y, k=1):
    rays = ''.join(f'<path d="M0 -52v-14" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return (f'<g class="pk-sun" transform="translate({x} {y}) scale({k})"><g class="rays" stroke="#e2b659" stroke-width="5" stroke-linecap="round">{rays}</g>'
            '<g class="core"><circle r="40" fill="#f7d86e" stroke="#3b2a1c" stroke-width="2.6"/><circle cx="-13" cy="-5" r="3.2" fill="#3b2a1c"/><circle cx="13" cy="-5" r="3.2" fill="#3b2a1c"/><path d="M-14 8q14 13 28 0" stroke="#3b2a1c" stroke-width="2.8" fill="none" stroke-linecap="round"/></g></g>')
def _sheep(x, y):
    return (f'<g transform="translate({x} {y})"><g class="pk-gr" style="--w:.4s"><path d="M-10 26v14M10 26v14" stroke="#3b2a1c" stroke-width="3" stroke-linecap="round"/>'
            '<ellipse cy="14" rx="28" ry="20" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.4"/><circle cx="-22" cy="4" r="10" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="22" cy="2" r="11" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/>'
            '<ellipse cx="-30" cy="16" rx="12" ry="11" fill="#f2dcc0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="-33" cy="14" r="2" fill="#3b2a1c"/><path d="M-36 21q4 3 8 0" stroke="#3b2a1c" stroke-width="1.8" fill="none"/></g></g>')
def scene_d():
    ink = 'stroke="#3b2a1c" stroke-width="2"'
    return ('<svg class="pk-scene pk-sc-d" viewBox="0 0 1280 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            + _sun(690, 118, .85) + _cloud(20, 40, 52) + _cloud(300, 14, 64) + _cloud(880, 6, 46) + _cloud(1090, 330, 56) + _cloud(520, 300, 60)
            + f'<path d="M0 430Q220 372 450 416T900 396T1280 378V600H0Z" fill="#d3dfa6" {ink}/>'
            f'<path d="M0 486Q300 430 640 472T1280 450V600H0Z" fill="#a9c063" {ink}/>'
            '<g stroke="#6b7a2f" stroke-width="3" fill="none" stroke-linecap="round"><path d="M40 500Q190 466 340 492"/><path d="M820 470Q960 440 1100 466"/><path d="M1120 462Q1200 444 1270 458"/></g>'
            + _grapes(90, 466, .9, 0) + _grapes(200, 480, .8, .6) + _grapes(430, 452, .9, 1.1) + _grapes(900, 438, .9, 1.7) + _grapes(1010, 452, .8, 2.2) + _grapes(1170, 436, .9, .9)
            + f'<path d="M0 548Q400 508 800 540T1280 524V600H0Z" fill="#8aa545" {ink}/>'
            + _flower(60, 556, 0) + _flower(170, 566, .8) + _flower(400, 552, 1.4) + _flower(880, 560, .5) + _flower(1230, 552, 1.1) + _flower(1140, 566, .3) + _sheep(1020, 530)
            + _bfly(330, 330, 0) + _bfly(1000, 300, 2) + _bfly(470, 250, 1)
            + '<g class="pk-hp"><svg x="600" y="368" width="160" height="235" viewBox="0 -6 120 176" overflow="visible">' + _pamp_inner() + '</svg></g></svg>')

# ---------------- bloques ----------------
def lt(txt): return f'<p class="pk-lt">{esc(txt)}</p>' if txt else ''
def en(txt): return f'<p class="pk-lt pk-end">{esc(txt)}</p>' if txt else ''
def sec(id_, title, kicker, inner, intro='', end=''):
    return (f'<section id="{id_}" class="pk-s pk-r"><div class="pk-h">{pampanito()}<div><small>{esc(kicker)}</small><h2>{esc(title)}</h2></div></div>{lt(intro)}{inner}{en(end)}</section>')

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
    pre = pre.replace(m.group(1), json.dumps(j, ensure_ascii=False)).replace('</head>', '<link rel="stylesheet" href="../pampanitos/pk.css?v=6"></head>', 1)
    # ---- hero: escena + título + intro con botón + video (en escritorio: dos columnas sobre la escena) ----
    words = ''.join(f'<span style="--i:{i}">{esc(w)}</span> ' for i, w in enumerate(K['h1'].split()))
    first_game = next((b['id'] for b in K.get('bloques', []) if b['tipo'] == 'juego'), 'hoy-aprendemos')
    t0 = K['saltos'][0][1]
    jumps = ''.join(f'<li><a href="{yt(x[1])}" data-t="{int(x[1])}" target="_blank" rel="noopener"><b>{mmss(x[1])}</b> {esc(x[0])}</a></li>' for x in K['saltos'])
    ini = f'&start={int(s["inicio"])}' if s.get('inicio') else ''
    hero = (f'<main class="pk"><script>document.documentElement.className+=" pk-js"</script><section class="pk-hero"><div class="pk-bc"><div class="pk-w"><nav class="bc" aria-label="Migas de pan"><a href="../../">Inicio</a><a href="../../blog/">Blog</a><a href="../../blog/pampanitos/">Pampanitos</a><span>{esc(K["h1"])}</span></nav></div></div>'
            f'<div class="pk-sc">{scene()}{scene_d()}</div><div class="pk-hg pk-w"><div class="pk-ht"><span class="pk-eb">{esc(serie)} · Clase {parte} de {tot}</span><h1>{words}</h1><p class="pk-sub">{esc(K["sub"])}</p>'
            f'<ul class="pk-chips"><li>{esc(s["speaker"])}</li><li>{max(1, round(s["dur"]/60))} min</li><li class="pk-m">Iglesia Cristiana Ebenezer Antigua</li><li><a href="#{first_game}">🎮 A jugar</a></li></ul></div>'
            f'<div class="pk-intro pk-card"><p>{esc(K["intro"])}</p><a class="pk-play" href="{yt(t0)}" data-t="{int(t0)}" target="_blank" rel="noopener"><i aria-hidden="true">▶</i>Escucha a Pampanito</a></div>'
            f'<div class="pk-vslot"><div class="pk-video" id="video"><iframe src="https://www.youtube-nocookie.com/embed/{s["id"]}?enablejsapi=1&origin=https://ebenezerantigua.com{ini}" title="{qa(s["title"])}" allow="accelerometer; encrypted-media; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div></div></section><div class="pk-w">')
    SEEK = G['SEEK_JS']
    b_jump = f'<section class="pk-s pk-r"><ul class="pk-jump" aria-label="Saltar a una parte del video">{jumps}</ul></section>'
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
        elif b['tipo'] == 'juego':
            ws = ''.join(f'<li><button type="button" class="pk-wd" data-ok="{1 if w[1] else 0}">{esc(w[0])}' + (f'<small hidden>{esc(w[2])}</small>' if len(w) > 2 else '') + '</button></li>' for w in b['palabras'])
            nok = sum(1 for w in b['palabras'] if w[1])
            vine = '<div class="pk-vine" aria-live="polite">' + '<i>🍇</i>' * nok + '<em></em></div>'
            extra += sec(b['id'], b['titulo'], b['kicker'], f'<div class="pk-game pk-card"><p class="pk-gi">{esc(b["instruccion"])}</p><ul class="pk-words">{ws}</ul>{vine}</div>', b.get('intro'), b.get('cierre'))
    # ---- palabra por palabra ----
    emo = ['🎵', '🍇', '🌼', '🌟']
    mo = ''
    for i, m_ in enumerate(s.get('momentos') or []):
        mo += (f'<details class="pk-card"><summary><span class="em" aria-hidden="true">{emo[i % 4]}</span><span><b>{esc(m_["titulo"])}</b><small>Minuto {mmss(m_["t"])}</small></span><i aria-hidden="true">+</i></summary>'
               f'<blockquote>«{esc(m_["txt"])}»<br>{link(m_["t"], "▶ Escúchalo en el minuto " + mmss(m_["t"]))}</blockquote></details>')
    b_mom = sec('palabra-por-palabra', 'Palabra por palabra', 'Lo que se dijo en la clase', f'<div class="pk-mom">{mo}</div>', T.get('momentos_i'), T.get('momentos_c')) if mo else ''
    # ---- citas (globos de Pampanito) ----
    says = ''.join(f'<div class="pk-say pk-r" style="--i:{i}">{pampanito()}<p class="pk-bub">“{esc(c["txt"])}”<a href="{yt(c["t"])}" data-t="{int(c["t"])}" target="_blank" rel="noopener">▶ minuto {mmss(c["t"])}</a></p></div>' for i, c in enumerate(s.get('citas') or []))
    b_cit = sec('frases-para-recordar', 'Frases para recordar', 'Pampanito dice', f'<div class="pk-says">{says}</div>', T.get('citas_i'), T.get('citas_c')) if says else ''
    # ---- versículo ----
    V = K['versiculo']; vw = ''.join(f'<span>{esc(w)}</span>' for w in V['texto'].split())
    b_ver = (f'<section id="versiculo" class="pk-s pk-r">{lt(T.get("versiculo_i"))}<div class="pk-verse pk-card"><span class="big" aria-hidden="true">💛</span><small class="pk-vr">VERSÍCULO PARA MEMORIZAR</small><div class="pk-vw">{vw}</div><div class="pk-vr">{esc(V["ref"])}</div>'
             f'<button class="pk-btn" type="button">Escóndelas y repite</button></div>{en(T.get("versiculo_c"))}</section>')
    # ---- preguntas ----
    qs = ''.join(f'<li class="pk-card pk-r" style="--i:{i}">{esc(x)}</li>' for i, x in enumerate(s.get('reflexion') or []))
    b_q = sec('para-conversar', 'Para conversar en casa', 'Con mamá, papá o tu maestra', f'<ol class="pk-qs">{qs}</ol>', T.get('preguntas_i')) if qs else ''
    # ---- cierre de la clase ----
    C = K.get('cierre')
    b_cie = ''
    if C:
        li = ''.join(f'<li><span aria-hidden="true">{e}</span>{esc(x)}</li>' for e, x in C['lineas'])
        b_cie = sec('para-cerrar', C['titulo'], 'Pampanito se despide', f'<div class="pk-close pk-card"><ul>{li}</ul><p class="pk-bye">{esc(C["despedida"])}</p></div>')
    # ---- racimo de la serie + navegación ----
    pub = {q.get('parte', 0): q for q in mem}
    gr = ''.join((f'<li class="on{" now" if k == parte else ""}"><a href="../{pub[k]["slug"]}/" aria-label="Clase {k}: {qa(pub[k]["title"])}"></a></li>' if k in pub else '<li></li>') for k in range(1, tot + 1))
    others = ''.join(f'<li><a href="../{q["slug"]}/">Clase {q.get("parte", 0)}: {esc(q["title"].split(": ", 1)[-1])}</a></li>' for q in mem if q['slug'] != s['slug'])
    hubs = ('<li><a href="../pampanitos/">Todas las clases de Pampanitos</a></li><li><a href="../../horarios-de-culto-antigua-guatemala/">Horarios de culto</a></li>'
            '<li><a href="../../iglesia-cristiana-antigua-guatemala/">Visita la Iglesia Cristiana Ebenezer Antigua</a></li><li><a href="../../cultos-en-vivo/">Cultos en vivo</a></li>')
    b_ser = sec('el-racimo', 'Tu racimo de clases', f'Clase {parte} de {tot}', f'<div class="pk-ser pk-card"><ul class="pk-grapes" aria-label="Clases publicadas de Pampanitos">{gr}</ul><ul class="pk-links">{others}{hubs}</ul></div>')
    prv = max([q for q in mem if q.get('parte', 0) < parte], key=lambda q: q['parte'], default=None); nxt = min([q for q in mem if q.get('parte', 0) > parte], key=lambda q: q['parte'], default=None)
    pn = ''
    if prv or nxt:
        pn = '<nav class="pn" aria-label="Más clases de Pampanitos">'
        if prv: pn += f'<a href="../{prv["slug"]}/"><small>← Anterior</small><b>{esc(prv["title"])}</b></a>'
        if nxt: pn += f'<a class="r" href="../{nxt["slug"]}/"><small>Siguiente →</small><b>{esc(nxt["title"])}</b></a>'
        pn += '</nav>'
    body = hero + b_jump + b_learn + b_steps + extra + b_mom + b_cit + b_ver + b_q + b_cie + b_ser
    end = '</div><div class="w art">' + G['cta'] + pn + '</div></main>\n' + SEEK + '<script src="../pampanitos/pk.js?v=4" defer></script>\n'
    return pre + body + end + post
