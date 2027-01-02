#!/usr/bin/env python3
"""Año y lema vigentes de la iglesia. Es el único lugar donde se escriben para los listados y el pie de página.
Cada enero: cambiar ANIO y LEMA y ejecutar, desde la raíz del repo:
    python3 _tools/anio.py              (año del pie en todas las páginas y plantillas)
    python3 _tools/nueva-ensenanza.py   (listados de enseñanzas con el lema nuevo)
A mano, porque llevan texto o imagen propia: en index.html la sección `#tema` (con su imagen y el versículo del año), las palabras de la franja (`words`) y las
fechas de `#eventos`; en _registro/libres, iglesia-cristiana-antigua-guatemala.py y proclama-profetica.py (luego articulo.py).
El lema anterior se queda en las prédicas y artículos de su año."""
import os,re
ANIO='2027'
LEMA='Año de la Fructificación'
def main():
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n=0
    for d,ds,fs in os.walk(R):
        ds[:]=[x for x in ds if x!='.git']
        for f in fs:
            if not f.endswith('.html'): continue
            p=os.path.join(d,f); t=open(p,encoding='utf-8',newline='').read()
            x=re.sub(r'© \d{4} Ebenezer Antigua',f'© {ANIO} Ebenezer Antigua',t)
            if x!=t: open(p,'w',encoding='utf-8',newline='').write(x); n+=1
    print('pie actualizado en',n,'páginas')
if __name__=='__main__': main()
