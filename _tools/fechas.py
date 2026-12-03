#!/usr/bin/env python3
"""Regla del sitio: muestran fecha visible solo las 48 enseñanzas y los 20 discipulados más
recientes (hero, bajo el video, tarjetas y tarjetas de pastor de la home). Al salir del ranking
pierden la fecha; al entrar la recuperan. JSON-LD, sitemap y feed conservan la fecha (SEO).
El generador (nueva-ensenanza.py) lo ejecuta solo al terminar: no hay que correrlo a mano.
Uso manual: python3 _tools/fechas.py [N_ENSENANZAS N_DISCIPULADOS CARPETA]
Orden de enseñanzas: ensenanzas/feed.xml; discipulados: _registro/paginas.json."""
import re, sys, glob, os, json, datetime
N_E = int(sys.argv[1]) if len(sys.argv) > 1 else 48
N_D = int(sys.argv[2]) if len(sys.argv) > 2 else 20
root = sys.argv[3] if len(sys.argv) > 3 else '.'
def rd(p): return open(os.path.join(root, p), encoding='utf-8', newline='').read()
reg = {p['slug']: p for p in json.loads(rd('_registro/paginas.json'))}
ens = re.findall(r'<link>https://ebenezerantigua\.com/ensenanzas/([^/]+)/</link>', rd('ensenanzas/feed.xml'))
dis = [p['slug'] for p in sorted((p for p in reg.values() if p['cat'] == 'discipulado'), key=lambda p: (p['date'], p['slug']), reverse=True)]
show = {s: i < N_E for i, s in enumerate(ens)}
show.update({s: i < N_D for i, s in enumerate(dis)})
DIAS = ['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
def d(s): return datetime.date.fromisoformat(reg[s]['date'])
def largo(s): x = d(s); return f'{DIAS[x.weekday()]} {x.day} de {MES[x.month-1]} de {x.year}'
def corto(s): x = d(s); return f'{x.day} {MES[x.month-1][:3]}'
LONG = r'(?:lunes|martes|miércoles|jueves|viernes|sábado|domingo) \d{1,2} de [a-záéíóú]+ de \d{4}'
SHORT = r'(?: · \d{1,2} [a-záéíóú]{3,4}\.?)?'

def article(t, s):
    t = re.sub(r'<span>·</span><span>' + LONG + r'</span>', '', t, count=1)
    t = re.sub(r'(<figcaption>Video (?:de la enseñanza|del mensaje)), ' + LONG + r'\.', r'\1.', t, count=1)
    if show[s]:
        t = re.sub(r'(<div class="meta">(?:(?!</div>).)*?)(<span>·</span><span>\d+ min de lectura</span>)',
                   lambda m: m[1] + f'<span>·</span><span>{largo(s)}</span>' + m[2], t, count=1, flags=re.S)
        t = re.sub(r'(<figcaption>Video (?:de la enseñanza|del mensaje))\.', lambda m: f'{m[1]}, {largo(s)}.', t, count=1)
    return t

EC = re.compile(r'(<a class="ec" href="[^"]*/([^/"]+)/">(?:(?!</a>).)*?<small>[^<]*?)' + SHORT + r'(</small>)', re.S)
MSG = re.compile(r'(<a class="thumb" href="ensenanzas/([^/"]+)/"(?:(?!</div>\s*<div class="msg).)*?<div class="by">[^<]*?)' + SHORT + r'(</div>)', re.S)
def cards(m):
    s = m[2]
    if s not in show: return m[0]
    return m[1] + (f' · {corto(s)}' if show[s] else '') + m[3]

PASTOR = re.compile(r'(<br><small style="color:var\(--gold\)[^"]*">)([^<·]+?)(?: · \d{1,2} [a-z]{3} \d{4})?(</small>)')
BY_TITLE = {reg[s]['title'].lower(): s for s in ens}
def pastor(m):
    s = BY_TITLE.get(m[2].strip().lower())
    if not s: return m[0]
    return m[1] + m[2].strip() + (f' · {corto(s)} {d(s).year}' if show[s] else '') + m[3]

changed = []
for f in glob.glob(os.path.join(root, '**/*.html'), recursive=True):
    rel = os.path.relpath(f, root)
    if rel.startswith('_'): continue
    t = open(f, encoding='utf-8', newline='').read()
    n = MSG.sub(cards, EC.sub(cards, t))
    m = re.fullmatch(r'ensenanzas/([^/]+)/index\.html', rel.replace(os.sep, '/'))
    if m and m[1] in show: n = article(n, m[1])
    if rel == 'index.html': n = PASTOR.sub(pastor, n)
    if n != t:
        open(f, 'w', encoding='utf-8', newline='').write(n); changed.append(rel)
print(f'enseñanzas: {len(ens)} ({min(N_E, len(ens))} con fecha) · discipulados: {len(dis)} ({min(N_D, len(dis))} con fecha) · archivos cambiados: {len(changed)}')
