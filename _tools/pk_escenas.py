"""Escenas del HERO de Pampanitos: una animación PROPIA por episodio (no se repite). Solo SVG + CSS (estilos .pks-* en blog/pampanitos/pk.css).
Cada escena cuenta el tema de la clase. Para un episodio nuevo: añadir una función aquí, registrarla en ESCENAS y poner escena='clave' en kids().
Estilo: caricatura simple, trazo fino #3b2a1c, paleta del sitio. Jesús se dibuja sin rostro (luz y silueta)."""

INK = '#3b2a1c'
CLOUD = '<path d="M0 40q-6-28 24-28 6-20 32-12 22-8 30 14 24-2 22 26z" fill="#fff" stroke="#3b2a1c" stroke-width="2.2" stroke-linejoin="round"/>'

def _cloud(x, y, d, k=1):
    return f'<g transform="translate({x} {y}) scale({k})"><g class="pk-cl" style="--d:{d}s">{CLOUD}</g></g>'

def _sun(x, y, k=1):
    rays = ''.join(f'<path d="M0 -52v-14" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return (f'<g transform="translate({x} {y}) scale({k})"><g class="pk-sun"><g class="rays" stroke="#e2b659" stroke-width="5" stroke-linecap="round">{rays}</g>'
            '<g class="core"><circle r="40" fill="#f7d86e" stroke="#3b2a1c" stroke-width="2.6"/><circle cx="-13" cy="-5" r="3.2" fill="#3b2a1c"/><circle cx="13" cy="-5" r="3.2" fill="#3b2a1c"/><path d="M-14 8q14 13 28 0" stroke="#3b2a1c" stroke-width="2.8" fill="none" stroke-linecap="round"/></g></g></g>')

def _flower(x, y, d):
    return (f'<g transform="translate({x} {y})"><g class="pk-gr" style="--w:{d}s"><path d="M0 0v18" stroke="#5d6b24" stroke-width="2.4"/>'
            + ''.join(f'<circle cx="{a}" cy="{b}" r="4.4" fill="#fff" stroke="#3b2a1c" stroke-width="1.4"/>' for a, b in [(0, -8), (7, -2), (-7, -2), (4, 6), (-4, 6)])
            + '<circle r="3.6" fill="#e2b659" stroke="#3b2a1c" stroke-width="1.2"/></g></g>')

def _sheep(x, y):
    return (f'<g transform="translate({x} {y})"><g class="pk-gr" style="--w:.4s"><path d="M-10 26v14M10 26v14" stroke="#3b2a1c" stroke-width="3" stroke-linecap="round"/>'
            '<ellipse cy="14" rx="28" ry="20" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.4"/><circle cx="-22" cy="4" r="10" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="22" cy="2" r="11" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.2"/>'
            '<ellipse cx="-30" cy="16" rx="12" ry="11" fill="#f2dcc0" stroke="#3b2a1c" stroke-width="2.2"/><circle cx="-33" cy="14" r="2" fill="#3b2a1c"/><path d="M-36 21q4 3 8 0" stroke="#3b2a1c" stroke-width="1.8" fill="none"/></g></g>')

def _star(x, y, s, cls, d):
    return f'<path class="{cls}" style="--w:{d}s" transform="translate({x} {y}) scale({s})" d="M0 -10l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#f7d86e" stroke="#3b2a1c" stroke-width="1.6"/>'

def _svg(inner, alt, defs=''):
    return (f'<svg class="pk-scene" viewBox="0 0 800 600" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{alt}">'
            f'<defs>{defs}</defs>{inner}</svg>')

# ============ Pampanitos 1: «Un corazón restaurado» ============
# David toca el arpa y esquiva la lanza de Saúl; un corazón lastimado se va restaurando (se cierra la grieta, sale la sonrisa).
def corazon():
    defs = ('<linearGradient id="pkc-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fde6c4"/><stop offset=".7" stop-color="#fbf1dc"/><stop offset="1" stop-color="#eef3e2"/></linearGradient>'
            '<radialGradient id="pkc-glow"><stop offset="0" stop-color="#fff3a8" stop-opacity=".95"/><stop offset="1" stop-color="#fff3a8" stop-opacity="0"/></radialGradient>')
    notes = ''.join(f'<text class="pks-note" style="--w:{d}s" x="{x}" y="{y}" font-size="36" font-family="Georgia,serif" fill="#7a2f4a">{c}</text>' for x, y, d, c in [(300, 360, 0, '♪'), (320, 380, 1.6, '♫'), (286, 372, 3.1, '♪')])
    strings = ''.join(f'<path class="pks-str" style="--w:{i*.07}s" d="M{12+i*8} {8+i*2}V{66-i*2}" stroke="#fffaf0" stroke-width="1.9" stroke-linecap="round"/>' for i in range(4))
    david = ('<g transform="translate(190 442)"><g class="pks-dodge">'
             f'<ellipse cx="6" cy="58" rx="60" ry="9" fill="#3b2a1c" opacity=".12"/>'
             '<path d="M-30 40Q-36 -14 -4 -22Q26 -14 30 40Z" fill="#b98a58" stroke="#3b2a1c" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M-28 12L28 12" stroke="#5b1f2e" stroke-width="6" stroke-linecap="round"/>'
             '<ellipse cx="12" cy="46" rx="46" ry="11" fill="#b98a58" stroke="#3b2a1c" stroke-width="3"/><circle cx="54" cy="48" r="7" fill="#f4dcc0" stroke="#3b2a1c" stroke-width="2.4"/>'
             '<circle cx="-4" cy="-50" r="25" fill="#f4dcc0" stroke="#3b2a1c" stroke-width="3"/>'
             '<path d="M-29 -52Q-30 -80 -4 -80Q22 -80 21 -56Q10 -68 -4 -66Q-18 -66 -29 -52Z" fill="#6b3f22" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/>'
             '<circle cx="-12" cy="-48" r="3" fill="#3b2a1c"/><circle cx="6" cy="-48" r="3" fill="#3b2a1c"/><ellipse cx="-17" cy="-38" rx="4.5" ry="3" fill="#f4b79b" opacity=".75"/><ellipse cx="11" cy="-38" rx="4.5" ry="3" fill="#f4b79b" opacity=".75"/><path d="M-11 -37Q-3 -29 5 -37" stroke="#3b2a1c" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
             '<g class="pks-arm"><path d="M12 -2Q42 -4 58 -26" stroke="#3b2a1c" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M12 -2Q42 -4 58 -26" stroke="#f4dcc0" stroke-width="10" fill="none" stroke-linecap="round"/></g>'
             f'<g transform="translate(56 -52)"><path d="M0 0Q38 -16 42 30L38 74L8 74Q-4 34 0 0Z" fill="#c08a2b" stroke="#3b2a1c" stroke-width="3" stroke-linejoin="round"/>{strings}</g>'
             '</g></g>')
    heart_d = 'M0 92C-116 22 -96 -84 -42 -84C-16 -84 0 -66 0 -50C0 -66 16 -84 42 -84C96 -84 116 22 0 92Z'
    band = ('<g class="pks-band" transform="translate(34 -34)"><g transform="rotate(-38)"><rect x="-40" y="-14" width="80" height="28" rx="9" fill="#f2dcc0" stroke="#3b2a1c" stroke-width="2.6"/><circle cx="-14" cy="0" r="2.4" fill="#c9a37a"/><circle cx="0" cy="0" r="2.4" fill="#c9a37a"/><circle cx="14" cy="0" r="2.4" fill="#c9a37a"/></g></g>'
            '<g class="pks-band b2" transform="translate(-30 20)"><g transform="rotate(48)"><rect x="-36" y="-13" width="72" height="26" rx="9" fill="#f2dcc0" stroke="#3b2a1c" stroke-width="2.6"/><circle cx="-12" cy="0" r="2.4" fill="#c9a37a"/><circle cx="2" cy="0" r="2.4" fill="#c9a37a"/><circle cx="16" cy="0" r="2.4" fill="#c9a37a"/></g></g>')
    heart = ('<g transform="translate(572 262) scale(1.35)"><circle class="pks-glow" r="150" fill="url(#pkc-glow)"/><g class="pks-beat">'
             f'<path class="pks-heart" fill="#d3a7b2" d="{heart_d}" stroke="#3b2a1c" stroke-width="3.4" stroke-linejoin="round"/>'
             '<path class="pks-crack" d="M0 -50L-15 -22L11 -2L-13 26L7 54" stroke="#3b2a1c" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             + band +
             '<circle cx="-30" cy="-10" r="5.5" fill="#3b2a1c"/><circle cx="30" cy="-10" r="5.5" fill="#3b2a1c"/><ellipse cx="-46" cy="8" rx="9" ry="5.5" fill="#f4b79b" opacity=".7"/><ellipse cx="46" cy="8" rx="9" ry="5.5" fill="#f4b79b" opacity=".7"/>'
             '<path class="pks-sad" d="M-16 40Q0 26 16 40" stroke="#3b2a1c" stroke-width="4" fill="none" stroke-linecap="round"/>'
             '<path class="pks-smile" d="M-18 28Q0 50 18 28" stroke="#3b2a1c" stroke-width="4" fill="none" stroke-linecap="round"/>'
             '<path class="pks-tear" d="M-34 4q-7 11 0 16 7-5 0-16z" fill="#9fd3e6" stroke="#3b2a1c" stroke-width="1.8"/><path class="pks-tear t2" d="M34 4q-7 11 0 16 7-5 0-16z" fill="#9fd3e6" stroke="#3b2a1c" stroke-width="1.8"/>'
             '</g></g>')
    sparks = _star(470, 150, 1.5, 'pks-spark', 0) + _star(690, 120, 1.2, 'pks-spark', .5) + _star(740, 290, 1.4, 'pks-spark', 1) + _star(430, 330, 1.1, 'pks-spark', 1.4) + _star(700, 420, 1.3, 'pks-spark', .8)
    spear = ('<g transform="translate(0 405)"><g class="pks-spear"><path d="M0 0H170" stroke="#3b2a1c" stroke-width="7" stroke-linecap="round"/><path d="M0 0H170" stroke="#c08a2b" stroke-width="3.6" stroke-linecap="round"/>'
             '<path d="M170 -13L212 0L170 13Z" fill="#cfd3d8" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/><path d="M-10 -4l-26 -10M-10 4l-26 10M-4 0H-44" stroke="#3b2a1c" stroke-width="2.2" stroke-linecap="round"/></g></g>')
    ground = ('<path d="M0 430Q200 380 420 420T800 396V600H0Z" fill="#d3dfa6" stroke="#3b2a1c" stroke-width="2.2"/>'
              '<path d="M0 500Q260 452 520 492T800 474V600H0Z" fill="#a9c063" stroke="#3b2a1c" stroke-width="2.2"/>'
              '<path d="M0 560Q300 524 620 552T800 540V600H0Z" fill="#8aa545" stroke="#3b2a1c" stroke-width="2.2"/>')
    inner = ('<rect width="800" height="600" fill="url(#pkc-sky)"/>' + _sun(700, 96, .8) + _cloud(40, 70, 54, 1.1) + _cloud(300, 36, 66) + _cloud(470, 130, 46, .8)
             + ground + _flower(60, 540, 0) + _flower(250, 556, .8) + _flower(740, 548, 1.3) + _flower(420, 548, .4) + _sheep(360, 506)
             + david + notes + spear + heart + sparks)
    return _svg(inner, 'Animación: David toca el arpa y esquiva una lanza, y un corazón lastimado se restaura hasta sonreír', defs)

# ============ Pampanitos 2: «La mejor parte» ============
# Jesús (sin rostro, con luz) visita la casa; María se sienta a sus pies a escuchar; Marta sigue barriendo de mala gana.
def casa():
    defs = ('<clipPath id="pkh-win"><rect x="86" y="60" width="150" height="120" rx="6"/></clipPath>'
            '<radialGradient id="pkh-aura"><stop offset="0" stop-color="#fff3a8" stop-opacity=".95"/><stop offset=".55" stop-color="#f7d86e" stop-opacity=".35"/><stop offset="1" stop-color="#f7d86e" stop-opacity="0"/></radialGradient>')
    wall = ('<rect width="800" height="600" fill="#f6e7c8"/><g stroke="#e3cfa2" stroke-width="2">' + ''.join(f'<path d="M{x} 0V440"/>' for x in range(50, 800, 100)) + '</g>'
            '<rect y="440" width="800" height="160" fill="#c99b66" stroke="#3b2a1c" stroke-width="2.2"/><g stroke="#a97d4c" stroke-width="2">' + ''.join(f'<path d="M0 {y}H800"/>' for y in (480, 520, 560)) + '</g>'
            '<path d="M0 440H800" stroke="#3b2a1c" stroke-width="3"/>')
    window = ('<g><rect x="80" y="54" width="162" height="132" rx="8" fill="#9fd3e6" stroke="#3b2a1c" stroke-width="3.4"/><g clip-path="url(#pkh-win)"><rect x="86" y="60" width="150" height="120" fill="#cfeaf4"/>'
              '<g class="pk-cl" style="--d:30s"><g transform="translate(96 82) scale(.7)">' + CLOUD + '</g></g>' + '<circle cx="214" cy="84" r="16" fill="#f7d86e" stroke="#3b2a1c" stroke-width="2"/></g>'
              '<path d="M161 60V180M86 120H236" stroke="#3b2a1c" stroke-width="3.4"/><rect x="74" y="184" width="174" height="12" rx="4" fill="#d8b17c" stroke="#3b2a1c" stroke-width="2.6"/></g>')
    shelf = ('<g><rect x="520" y="130" width="230" height="12" rx="4" fill="#b98a58" stroke="#3b2a1c" stroke-width="2.6"/>'
             '<path d="M556 130v-38q-18-4-18-22h50q0 18-18 22v38z" fill="#c9825b" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/><path d="M572 66q-12-24 6-34M572 66q12-22 -2-36" stroke="#6b7a2f" stroke-width="3" fill="none" stroke-linecap="round"/>'
             '<circle cx="660" cy="116" r="9" fill="#7a2f4a" stroke="#3b2a1c" stroke-width="1.8"/><circle cx="678" cy="116" r="9" fill="#7a2f4a" stroke="#3b2a1c" stroke-width="1.8"/><circle cx="669" cy="102" r="9" fill="#7a2f4a" stroke="#3b2a1c" stroke-width="1.8"/><path d="M669 93v-14q10-2 16 4" stroke="#3b2a1c" stroke-width="2.4" fill="none"/></g>')
    rug = '<ellipse cx="410" cy="520" rx="250" ry="42" fill="#e9b9bb" stroke="#3b2a1c" stroke-width="2.6"/><ellipse cx="410" cy="520" rx="200" ry="30" fill="none" stroke="#fffaf0" stroke-width="3" stroke-dasharray="10 9"/>'
    skin, hair = '#f4dcc0', '#4a2c18'
    jesus = ('<g transform="translate(430 330)"><circle class="pks-aura" r="190" fill="url(#pkh-aura)"/>'
             '<g stroke="#e2b659" stroke-width="5" stroke-linecap="round" class="pks-rays">' + ''.join(f'<path d="M0 -118v-22" transform="rotate({a})"/>' for a in range(-70, 71, 35)) + '</g>'
             '<ellipse cx="0" cy="152" rx="82" ry="11" fill="#3b2a1c" opacity=".14"/>'
             '<path d="M-36 96V148M36 96V148M-40 100H40" stroke="#3b2a1c" stroke-width="5" stroke-linecap="round"/>'
             '<path d="M-50 140Q-64 20 -24 -22Q0 -32 24 -22Q64 20 50 140Q0 154 -50 140Z" fill="#fffaf0" stroke="#3b2a1c" stroke-width="3.2" stroke-linejoin="round"/>'
             '<path d="M-42 24Q0 40 44 22" stroke="#c08a2b" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M-8 -26L0 40" stroke="#e8dcc3" stroke-width="2.2" fill="none"/>'
             '<ellipse cx="-24" cy="150" rx="14" ry="7" fill="#c99b66" stroke="#3b2a1c" stroke-width="2.4"/><ellipse cx="24" cy="150" rx="14" ry="7" fill="#c99b66" stroke="#3b2a1c" stroke-width="2.4"/>'
             f'<circle cx="0" cy="-54" r="26" fill="{skin}" stroke="#3b2a1c" stroke-width="3"/>'
             f'<path d="M-30 -50Q-34 -88 0 -88Q34 -88 30 -50Q24 -70 0 -70Q-24 -70 -30 -50Z" fill="{hair}" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/>'
             f'<path d="M-30 -52Q-38 -20 -26 -2M30 -52Q38 -20 26 -2" stroke="#3b2a1c" stroke-width="2.6" fill="{hair}" stroke-linecap="round"/>'
             '<g class="pks-teach"><path d="M26 -2Q58 6 70 -28" stroke="#3b2a1c" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M26 -2Q58 6 70 -28" stroke="#fffaf0" stroke-width="11" fill="none" stroke-linecap="round"/>'
             f'<circle cx="72" cy="-33" r="8" fill="{skin}" stroke="#3b2a1c" stroke-width="2.4"/></g></g>')
    hearts = ''.join(f'<path class="pks-fh" style="--w:{d}s" transform="translate(330 380) scale({s})" d="M0 8C-14 -2 -12 -14 -5 -14C-1 -14 0 -10 0 -8C0 -10 1 -14 5 -14C12 -14 14 -2 0 8Z" fill="#f08aa0" stroke="#3b2a1c" stroke-width="1.6" stroke-linejoin="round"/>' for d, s in [(0, 1.4), (1.5, 1.1), (3, 1.6)])
    maria = ('<g transform="translate(300 482)"><ellipse cx="10" cy="40" rx="64" ry="9" fill="#3b2a1c" opacity=".14"/>'
             '<g class="pks-nod"><path d="M-36 32Q-42 -22 -8 -34Q22 -38 36 -4L44 32Q4 48 -36 32Z" fill="#7a2f4a" stroke="#3b2a1c" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M-6 -20Q14 -6 30 -6" stroke="#f9ecd0" stroke-width="5" fill="none" stroke-linecap="round"/>'
             f'<circle cx="46" cy="-4" r="7" fill="{skin}" stroke="#3b2a1c" stroke-width="2.4"/>'
             f'<circle cx="14" cy="-62" r="25" fill="{skin}" stroke="#3b2a1c" stroke-width="3"/>'
             f'<path d="M-12 -60Q-14 -92 14 -92Q42 -92 40 -64Q28 -78 14 -76Q0 -76 -12 -60Z" fill="{hair}" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/><path d="M-10 -62Q-20 -40 -8 -22" stroke="#3b2a1c" stroke-width="2.6" fill="{hair}" stroke-linecap="round"/>'
             '<circle cx="26" cy="-66" r="3" fill="#3b2a1c"/><circle cx="26.9" cy="-67" r="1" fill="#fff"/><ellipse cx="34" cy="-54" rx="4.5" ry="3" fill="#f4b79b" opacity=".75"/><path d="M22 -52Q30 -44 38 -53" stroke="#3b2a1c" stroke-width="2.6" fill="none" stroke-linecap="round"/></g></g>')
    marta = ('<g transform="translate(662 346)"><ellipse cx="0" cy="206" rx="62" ry="9" fill="#3b2a1c" opacity=".14"/>'
             '<path d="M-14 160V204M14 160V204" stroke="#3b2a1c" stroke-width="6" stroke-linecap="round"/><ellipse cx="-18" cy="206" rx="13" ry="6" fill="#5b1f2e" stroke="#3b2a1c" stroke-width="2.4"/><ellipse cx="18" cy="206" rx="13" ry="6" fill="#5b1f2e" stroke="#3b2a1c" stroke-width="2.4"/>'
             '<path d="M-32 166Q-38 70 -4 46Q4 44 12 46Q40 70 32 166Q0 174 -32 166Z" fill="#8a9a3f" stroke="#3b2a1c" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M-20 90h40v70q-20 8 -40 0z" fill="#fffaf0" stroke="#3b2a1c" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<circle cx="0" cy="12" r="27" fill="{skin}" stroke="#3b2a1c" stroke-width="3"/>'
             f'<path d="M-28 10Q-30 -22 0 -22Q30 -22 28 10Q18 -6 0 -6Q-18 -6 -28 10Z" fill="{hair}" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/><circle cx="0" cy="-28" r="11" fill="{hair}" stroke="#3b2a1c" stroke-width="2.6"/>'
             '<circle cx="-11" cy="14" r="3" fill="#3b2a1c"/><circle cx="9" cy="14" r="3" fill="#3b2a1c"/><path d="M-18 4L-6 8M16 4L4 8" stroke="#3b2a1c" stroke-width="2.6" stroke-linecap="round"/><path d="M-9 30Q0 22 9 30" stroke="#3b2a1c" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
             '<g class="pks-sweep"><path d="M-30 90L-52 130" stroke="#3b2a1c" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M-30 90L-52 130" stroke="#8a9a3f" stroke-width="10" fill="none" stroke-linecap="round"/>'
             '<path d="M-44 118L-96 204" stroke="#3b2a1c" stroke-width="6" stroke-linecap="round"/><path d="M-88 190L-122 214L-80 220Z" fill="#e2b659" stroke="#3b2a1c" stroke-width="2.6" stroke-linejoin="round"/>'
             f'<circle cx="-50" cy="128" r="8" fill="{skin}" stroke="#3b2a1c" stroke-width="2.4"/></g>'
             '<g class="pks-gloom"><path d="M-62 -54q-6-24 20-24 6-16 28-8 18-6 24 12 20 0 16 20z" fill="#cfcfd6" stroke="#3b2a1c" stroke-width="2.2" stroke-linejoin="round"/><path d="M-30 -48q10 -8 20 0" stroke="#3b2a1c" stroke-width="2.2" fill="none" stroke-linecap="round"/></g></g>')
    dust = ''.join(f'<circle class="pks-dust" style="--w:{d}s" cx="{x}" cy="{y}" r="{r}" fill="#e9d6b0" stroke="#3b2a1c" stroke-width="1.4"/>' for x, y, r, d in [(548, 548, 7, 0), (560, 540, 5, .5), (536, 540, 4, 1)])
    sparks = _star(300, 330, 1.3, 'pks-spark', 0) + _star(520, 250, 1.5, 'pks-spark', .6) + _star(370, 210, 1.1, 'pks-spark', 1.1) + _star(560, 360, 1.2, 'pks-spark', 1.7)
    inner = wall + window + shelf + rug + jesus + maria + hearts + marta + dust + sparks
    return _svg(inner, 'Animación: Jesús visita la casa, María se sienta a sus pies a escucharlo y Marta sigue barriendo', defs)

ESCENAS = {'corazon': corazon, 'casa': casa}
