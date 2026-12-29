#!/usr/bin/env python3
"""Revisa la redacción propia de los specs contra el protocolo REDACCION (señales de texto de IA y de contenido en serie).
Uso:  python3 -I _tools/revisar.py _registro/datos/<slug>.json ...     (sin argumentos: resumen de todos)
Solo avisa: no cambia textos ni detiene nada. No mira momentos, citas, humor ni versículos, que son palabras literales.
El generador lo ejecuta solo con los specs que recibe."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = re.I
SENALES = [  # (nombre, patrón, cuántas se toleran por página)
    ('raya como conector', re.compile(r'[—–]'), 0),
    ('no solo X, sino Y', re.compile(r'\bno (?:solo|sólo|solamente|únicamente|simplemente|se trata (?:solo )?de)\b[^.;]{0,140}\bsino\b', I), 0),
    ('no es X, sino Y (vale si el predicador lo dijo así)', re.compile(r'\bno (?:es|son|era|fue)\b[^.;]{0,100}\bsino\b', I), 1),
    ('gerundio de relleno al final', re.compile(r', (?:destacando|subrayando|resaltando|reflejando|demostrando|mostrando|evidenciando|enfatizando|permitiendo|logrando|fomentando|fortaleciendo|recordándonos|invitándonos|señalando|dejando|haciendo|marcando)\b', I), 0),
    ('palabra inflada', re.compile(r'\b(?:crucial(?:es)?|fundamental(?:es)?|esencial(?:es)?|vital(?:es)?|invaluables?|transformador(?:a|es|as)?|enriquecedor(?:a|es|as)?|impactantes?|inspirador(?:a|es|as)?|vibrantes?|tapiz|sumérgete|adéntrate|adentrarse|un viaje|clave para)\b', I), 1),
    ('importancia anunciada', re.compile(r'\b(?:es importante (?:destacar|señalar|recordar|mencionar)|cabe (?:destacar|señalar|mencionar)|vale la pena (?:destacar|mencionar)|nos recuerda la importancia|(?:poderoso|claro|profundo) recordatorio|juega un papel|desempeña un papel|sirve como|se erige)\b', I), 0),
    ('cierre de resumen', re.compile(r'\b(?:en (?:conclusión|resumen|definitiva)|en última instancia|para concluir)\b', I), 0),
    ('autoridad sin nombre', re.compile(r'\b(?:muchos (?:expertos|estudiosos|teólogos|creyentes)|los expertos|algunos estudiosos|se considera que)\b', I), 0),
    ('frase de chat', re.compile(r'\b(?:espero que (?:esto|te)|aquí tienes|por supuesto|claro que sí|como (?:ia|modelo de lenguaje))\b', I), 0),
    ('emoji', re.compile('[\U0001F300-\U0001FAFF\u2728\u2705]'), 0),
]
VERBOS = re.compile(r'\b(?:dice|enseña|explica|recuerda|pide|llama|advierte|invita|muestra|exhorta|señala|afirma|aclara|anima)\b')
limpio = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', str(x))).strip()

def prosa(s):
    """Solo lo que redactamos nosotros."""
    out = [s.get('lead', '')] + list(s.get('items') or [])
    for sec in s.get('sections') or []:
        out += [sec[0]] + (list(sec[1]) if isinstance(sec[1], list) else [sec[1]])
    for x in (s.get('hilo') or {}).values(): out += [x] if isinstance(x, str) else list(x)
    return [t for t in map(limpio, out + list(s.get('closing') or []) + list(s.get('reflexion') or [])) if t]

def grupos(textos, n=9):
    g = set()
    for t in textos:
        w = re.findall(r'\w+', t.lower())
        g |= {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
    return g

def revisar(s, otros):
    av, ps = [], prosa(s); todo = ' '.join(ps); palabras = len(todo.split())
    for nombre, rx, tope in SENALES:
        h = [t[max(0, m.start() - 30):m.end() + 30] for t in ps for m in rx.finditer(t)]
        if len(h) > tope: av.append(f'{nombre} ({len(h)}): «…{h[0]}…»')
    v = VERBOS.findall(todo)
    for x in sorted(set(v)):
        if v.count(x) >= 6 and v.count(x) * 100 > palabras: av.append(f'«{x}» se repite {v.count(x)} veces')
    ini = ' '.join(limpio((s.get('closing') or [''])[0]).split()[:3])
    if ini and sum(ini == c for c in otros['cierres']) > 8: av.append(f'el cierre empieza «{ini}…» como muchas otras páginas')
    mios = grupos(ps); rep = [(len(mios & g), k) for k, g in otros['grupos'].items() if k != s['slug'] and mios & g]
    if rep and max(rep)[0] >= 12: av.append(f'comparte frases enteras con «{max(rep)[1]}»')
    return av

def main(argv):
    base = {}
    for f in sorted(glob.glob(os.path.join(R, '_registro/datos/*.json'))):
        s = json.load(open(f, encoding='utf-8')); base[s['slug']] = s
    otros = dict(cierres=[' '.join(limpio((s.get('closing') or [''])[0]).split()[:3]) for s in base.values()],
                 grupos={k: grupos(prosa(s)) for k, s in base.items()})
    sel = [json.load(open(f, encoding='utf-8')) for f in argv] if argv else list(base.values())
    con = 0
    for s in sel:
        if s.get('cat') == 'pampanitos': continue
        av = revisar(s, otros); con += bool(av)
        if av: print(f'REDACCION {s["slug"]}:'); [print('  -', a) for a in av]
    print(f'REDACCION: {len(sel)} revisadas, {con} con avisos')

if __name__ == '__main__': main(sys.argv[1:])
