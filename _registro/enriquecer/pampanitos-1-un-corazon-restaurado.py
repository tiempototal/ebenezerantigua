# Pampanitos, clase 1: «Un corazón restaurado» (Hna. Ángeles Luis, 21-jun-2020). Spec completo: base + v4 + contenido animado (kids).
import sys; sys.path.insert(0, '_tools'); from spec import mk, enrich, kids
SLUG = 'pampanitos-1-un-corazon-restaurado'
mk(SLUG, 'Pampanitos 1: Un corazón restaurado', 'Rw82V8QIjNM', '2020-06-21', 'Hna. Ángeles Luis', 'Pampanitos', 1897,
   'Clase bíblica animada para niños: Dios cuida y restaura nuestro corazón, la historia de David, palabras que dan vida y una manualidad.',
   [], [], [['1 Samuel 18', 'David, el arpa y la lanza'], ['Job 5:18', 'Una herida que alarga la vida'], ['Juan 6:68', 'Palabras de vida'], ['Jeremías 23:29', 'Su palabra es como fuego y como martillo'], ['Oseas 2:14', 'Hablaré a su corazón']],
   [], cat='pampanitos', serie='Pampanitos Kids', parte=1, serie_total=43, kind='la clase')
enrich(SLUG, 'A',
 [dict(t=272, e=322, titulo='David y los procesos', txt='Hoy vamos a hablar sobre David […] tuvo que pasar procesos de heridas y dolores para llegar a donde el Señor […]. Cristo dijo que viviríamos una leve tribulación, pero Él nos dará un galardón. ¿Qué es un galardón? Es un premio que nos tiene preparado; si Él lo dice, lo va a cumplir.'),
  dict(t=554, e=600, titulo='Palabras que restauran', txt='¿Qué puedes hacer tú para restaurar el corazón de alguien querido? […] palabra de restauración […]. Debemos decirle al Señor que nos ayude a tener una boca apacible, una lengua agradable, para poder hablar con gracia a los que están a nuestro alrededor.'),
  dict(t=1350, e=1382, titulo='Perdonar con su Palabra', txt='Muchas veces tenemos guardado por meses, por años, frustración, enojo, rechazo, hasta alguna mala cara que nos hayan hecho; pero el Señor viene con su Palabra a redargüirnos y con su gran amor nos ayuda a perdonar a las personas que nos han lastimado.')],
 [dict(t=198, txt='Tengamos en cuenta que el Señor es el que está perfeccionando en nuestra vida.'),
  dict(t=530, txt='El momento que ustedes están pasando ahora, el Señor lo tiene todo bajo control.'),
  dict(t=702, txt='Él nunca nos va a dejar avergonzados.')],
 ['¿Hay alguien a quien te cueste perdonar? ¿Qué le pedirías hoy al Señor?',
  '¿Qué palabra amable puedes decirle hoy a alguien de tu familia?',
  'David pasó procesos y Dios tenía un propósito para él. ¿Qué te enseña eso cuando algo te duele?'],
 inicio=179)
kids(SLUG,
 desc='Clase bíblica para niños «Un corazón restaurado» con Pampanito: animación, la historia de David, juego de palabras que ayudan, versículo para memorizar (Oseas 2:14) y manualidad. Pampanitos Kids, Iglesia Cristiana Ebenezer Antigua.',
 keywords='Pampanitos Kids, clase bíblica para niños, un corazón restaurado, escuela dominical, David y Saúl, perdonar, Oseas 2:14, manualidad cristiana para niños, Ebenezer Antigua, Antigua Guatemala',
 h1='Un corazón restaurado', sub='Una clase bíblica para niños, con Pampanito',
 saltos=[['La clase', 184], ['¿Qué animalito será?', 492], ['La historia de Carlitos', 765], ['Manualidad', 1382]],
 aprender=[['🌱', 'Dios trabaja en nuestro corazón'], ['🎵', 'David y su propósito'], ['🍇', 'Palabras que dan vida'], ['🤝', 'El Señor nos ayuda a perdonar']],
 pasos_titulo='Un corazón que Dios restaura',
 pasos=[['Una semillita', 'A veces pasamos por heridas y tristezas.'], ['Dios cuida y hace crecer', 'El Señor es el que nos está perfeccionando.'], ['¡Restaurado!', 'Él habla a nuestro corazón.']],
 bloques=[
  dict(tipo='tira', id='david', titulo='David, el pastor de ovejas', ref='1 Samuel 18', kicker='La historia', t=321, t_txt='Escucha esta parte',
       paneles=[['🎵', 'David tocaba el arpa.'], ['✨', 'Saúl tiró una lanza, pero David la esquivó dos veces.'], ['🐑', 'David era un pastor de ovejas ungido por el Señor.'], ['🌟', 'Dios tenía un propósito para su vida.']]),
  dict(tipo='tira', id='herida-que-ayuda', titulo='Una herida que ayuda a vivir', ref='Job 5:18', kicker='¿Sabías que…?', t=451, t_txt='Escucha el ejemplo',
       paneles=[['🏥', 'A veces una operación duele, pero nos ayuda a seguir viviendo.'], ['🐾', 'Hay un animalito que se hiere a sí mismo para vivir más años.'], ['❓', '¿Cuál será? Escúchalo en el video.'], ['🌈', 'El Señor nos da alivio.']]),
  dict(tipo='juego', id='juega', titulo='Palabras que ayudan', kicker='A jugar', intro='Toca las palabras que ayudan a restaurar un corazón.',
       palabras=[['Gracias', 1], ['Perdóname', 1], ['Te quiero mucho', 1], ['¿Jugamos juntos?', 1], ['No me importas', 0, 'Mejor di: «me importas»'], ['Vete de aquí', 0, 'Mejor di: «quédate conmigo»']]),
  dict(tipo='tira', id='carlitos', titulo='La historia de Carlitos', ref='', kicker='El video cuenta', t=765, t_txt='Mira la historia',
       paneles=[['🌤️', 'Carlitos se sintió solo y dejado afuera.'], ['🌱', 'Guardó tristeza y enojo por muchos meses.'], ['🌼', 'El Señor le habló al corazón: «Sí te aprecia».'], ['🤗', 'La familia habló, pidió disculpas y Carlitos se sintió amado.']]),
  dict(tipo='manualidad', id='manualidad', titulo='Haz tu manualidad', kicker='Vasitos de caritas', t=1382, t2=1795,
       materiales=[['🥤', '2 vasos desechables'], ['✏️', 'lápiz'], ['✂️', 'tijera'], ['🧴', 'goma'], ['🟦', 'papel china azul'], ['🟪', 'papel china morado'], ['📄', 'hoja blanca']],
       pasos=['Marca y recorta círculos para las caritas.', 'Dibuja una carita triste y otra contenta.', 'Haz el peinado de niña o de niño.', 'Arma la ropita con papel china.', 'Escribe el título «Un corazón restaurado» y el versículo.', 'Pega todo en el vaso y gira la carita.'])],
 versiculo=dict(ref='Oseas 2:14', texto='Y hablaré a su corazón.'))
