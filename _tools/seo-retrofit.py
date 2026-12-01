#!/usr/bin/env python3
"""Retrofit SEO (1-dic-2026) de las páginas de enseñanza y discipulado YA publicadas.
Cambia SOLO: <title>, og:title, twitter:title, meta description (+og/twitter), JSON-LD (Article.headline,
Article/VideoObject.description), el <h2> de "En resumen" y los campos desc/seo_title/h2_resumen del JSON.
NO toca el H1 visible, el contenido, las fechas ni el resto de la página. Todo sale del propio contenido (lead, versículos).
Uso: python3 -I _tools/seo-retrofit.py [--dry]      (desde la raíz del repo)"""
import os, re, sys, json, glob, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
DRY = '--dry' in sys.argv
BRAND = ' | Ebenezer Antigua'
def esc(x): return html.escape(x, quote=True)
def xesc(x): return html.escape(x, quote=False)

def novo(s):
    cat = s.get('cat', 'ensenanza'); title = s['title']; sp = s['speaker']
    first = re.split(r'(?<=[.!?])\s', s['lead'].strip())[0].strip()
    if first[-1] not in '.!?': first += '.'
    refs = ', '.join(s.get('chips') or [v[0] for v in s.get('verses', [])][:3][:3])
    refs = ', '.join((s.get('chips') or [v[0] for v in s.get('verses', [])])[:3])
    par = f' ({refs})' if refs else ''
    if cat == 'discipulado':
        desc = f'{first} Discipulado con video, resumen y versículos{par}. Iglesia Cristiana Ebenezer Antigua, Antigua Guatemala.'
        seo = f'{title} — resumen, versículos y video'
        h2 = f'Resumen de «{title}»'
    else:
        desc = f'{first} Prédica con video, resumen y versículos{par}. Iglesia Cristiana Ebenezer Antigua, Antigua Guatemala.'
        seo = f'{title}: prédica, resumen y versículos — {sp}'
        h2 = f'Resumen de la prédica «{title}»'
    return desc, seo, h2

def patch(path, s, desc, seo, h2):
    h = open(path, encoding='utf-8', newline='').read(); o = h
    t_new = esc(seo + BRAND)
    h, n1 = re.subn(r'<title>.*?</title>', lambda m: f'<title>{xesc(seo + BRAND)}</title>', h, count=1, flags=re.S)
    h, n2 = re.subn(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + t_new + m.group(2), h, count=1)
    h, n3 = re.subn(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + t_new + m.group(2), h, count=1)
    d_new = esc(desc)
    h, n4 = re.subn(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + d_new + m.group(2), h, count=1)
    h, n5 = re.subn(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + d_new + m.group(2), h, count=1)
    h, n6 = re.subn(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + d_new + m.group(2), h, count=1)
    h, n7 = re.subn(r'<h2>En resumen</h2>', lambda m: f'<h2>{xesc(h2)}</h2>', h, count=1)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S); n8 = 0
    j = json.loads(m.group(1))
    for e in j['@graph']:
        if e.get('@type') == 'Article': e['headline'] = seo; e['description'] = desc; n8 += 1
        elif e.get('@type') == 'VideoObject': e['description'] = desc; n8 += 1
    h = h.replace(m.group(1), json.dumps(j, ensure_ascii=False), 1)
    ok = (n1, n2, n3, n4, n5, n6, n7, n8) == (1, 1, 1, 1, 1, 1, 1, 2)
    return h, o, ok, (n1, n2, n3, n4, n5, n6, n7, n8)

def main():
    feed = open('ensenanzas/feed.xml', encoding='utf-8', newline='').read()
    vsm = open('video-sitemap.xml', encoding='utf-8', newline='').read()
    done = skip = 0; samples = []
    for f in sorted(glob.glob('_registro/datos/*.json')):
        s = json.load(open(f, encoding='utf-8')); s.setdefault('cat', 'ensenanza')
        if s['cat'] not in ('ensenanza', 'discipulado', 'otro') or not s.get('id'): continue
        path = f'ensenanzas/{s["slug"]}/index.html'
        if not os.path.exists(path): print('SIN PÁGINA', s['slug']); skip += 1; continue
        desc, seo, h2 = novo(s)
        h, o, ok, ns = patch(path, s, desc, seo, h2)
        if not ok: print('NO COINCIDE', s['slug'], ns); skip += 1; continue
        old_desc = s.get('desc', '')
        if not DRY:
            open(path, 'w', encoding='utf-8', newline='').write(h)
            s.update(desc=desc, seo_title=seo, h2_resumen=h2)
            json.dump(s, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            if old_desc and xesc(old_desc) in feed: feed = feed.replace(xesc(old_desc), xesc(desc))
            if old_desc and xesc(old_desc) in vsm: vsm = vsm.replace(xesc(old_desc), xesc(desc))
        done += 1
        if len(samples) < 6 or s['slug'] in ('la-cruz', 'discipulado-de-servidores-adorar-y-servir'): samples.append((s['slug'], seo + BRAND, desc, h2, len(desc)))
    if not DRY:
        open('ensenanzas/feed.xml', 'w', encoding='utf-8', newline='').write(feed)
        open('video-sitemap.xml', 'w', encoding='utf-8', newline='').write(vsm)
    print('páginas:', done, 'omitidas:', skip, '(dry)' if DRY else '')
    for x in samples: print(x)
main()
