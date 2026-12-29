#!/usr/bin/env python3
"""Ayudante para escribir specs de enseñanza sin repetir JSON a mano.
Uso desde Python:  import sys; sys.path.insert(0,'_tools'); from spec import mk
mk(slug,title,id,date,speaker,tag,dur,lead,items,sections,verses,closing,cat='ensenanza',card_tag=None)
- items: ["Título: texto", ...]  (lo anterior a los dos puntos se pone en negrita)
- sections: [[titulo,[parrafos]], ...]   - verses: [[ref,texto], ...] (las refs también son los chips)
- speaker: nombre completo con prefijo ("Profeta Hugo García"); para discipulados sin predicador usar "Ebenezer Antigua".
Escribe _registro/datos/<slug>.json (el generador nueva-ensenanza.py lo convierte en página)."""
import json, re, unicodedata
def _slug(t):
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')
def mk(slug, title, id, date, speaker, tag, dur, lead, items, sections, verses, closing, cat='ensenanza', card_tag=None, speaker_slug=None, serie=None, parte=0, serie_total=0, kind=None):
    kind = kind or {'ensenanza': 'la enseñanza', 'discipulado': 'el discipulado', 'otro': 'el mensaje', 'blog': 'el mensaje', 'pampanitos': 'la clase'}[cat]
    first = re.split(r'(?<=[.!?])\s', lead)[0]
    if first[-1:] not in '.!?': first += '.'   # frase completa (antes se cortaba a media palabra)
    refs = ', '.join(v[0] for v in verses[:3]); par = f' ({refs})' if refs else ''
    desc = f'{first} {"Discipulado" if cat == "discipulado" else "Prédica"} con video, resumen y versículos{par}. Iglesia Cristiana Ebenezer Antigua, Antigua Guatemala.'
    seo_title = f'{title} — resumen, versículos y video' if cat == 'discipulado' else f'{title}: prédica, resumen y versículos — {speaker}'
    h2_resumen = f'Resumen de «{title}»' if cat == 'discipulado' else f'Resumen de la prédica «{title}»'
    s = dict(slug=slug, title=title, id=id, date=date, speaker=speaker, tag=tag, card_tag=card_tag or tag, dur=dur, cat=cat, desc=desc, seo_title=seo_title, h2_resumen=h2_resumen,
             keywords=', '.join([title, tag, speaker] + [v[0] for v in verses[:3]]), lead=lead,
             items=[re.sub(r'^([^:]{2,90}):(?!\d)', r'<b>\1:</b>', x, count=1) for x in items], chips=[v[0] for v in verses], sections=sections, verses=verses, closing=closing)
    if speaker_slug: s['speaker_slug'] = speaker_slug
    if serie: s.update(serie=serie, parte=parte, serie_total=serie_total)  # solo cat 'blog': curso/serie con número de clase
    json.dump(s, open(f'_registro/datos/{slug}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def enrich(slug, patron, momentos, citas, reflexion, inicio=None, humor=None, hilo=None):
    """Añade a un spec existente: momentos [{t,e,titulo,txt}] (transcripción literal), citas [{t,txt}] (2-5), reflexion [preguntas], patron 'A'|'B'|'C'."""
    p = f'_registro/datos/{slug}.json'; s = json.load(open(p, encoding='utf-8'))
    s.update(patron=patron, momentos=momentos, citas=citas, reflexion=reflexion)
    if humor: s['humor'] = humor  # bloque aparte, opcional: [{t, txt}] (no cuenta como cita)
    if hilo: s['hilo'] = hilo  # textos cortos que unen los bloques: {resumen, momento1, momento2, momento3, cita2, cita3, versiculos, preguntas} (ENSENANZAS, «El hilo»)
    if inicio: s['inicio'] = int(inicio)  # segundo donde empieza la prédica (salta alabanza/oración); el embed usa &start=
    json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def kids(slug, desc=None, keywords=None, **data):
    """Pampanitos: añade el contenido animado `kids` (ver _tools/pampanitos.py) y, si se da, desc/keywords propios."""
    p = f'_registro/datos/{slug}.json'; s = json.load(open(p, encoding='utf-8')); s['kids'] = data
    if desc: s['desc'] = desc
    if keywords: s['keywords'] = keywords
    json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def seo(slug, h1, desc):
    """H1 buscable (ver SEO, «H1 buscable»): el título original queda intacto; H1 aparte, <title> = «H1 | Título» y desc propia. Va después de enrich."""
    p = f'_registro/datos/{slug}.json'; s = json.load(open(p, encoding='utf-8'))
    s.update(h1=h1, desc=desc, seo_title=f'{h1} | {s["title"]}', keywords=', '.join([h1, s['title'], s['tag'], s['speaker']] + [v[0] for v in s['verses'][:3]]))
    json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
