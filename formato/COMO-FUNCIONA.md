# La biblia del formato «Cómo funciona»

El segundo formato de la fábrica (desde el 07-12-2026). Donde `formato/BIBLIA.md` cuenta **una historia con un mecanismo
escondido**, este explica **cómo funciona una máquina o una pieza concreta**, con una rareza que engancha y un «clac» al
final. El primer nicho que lo usa es el **militar** (tanques de la Segunda Guerra Mundial, armas, aviones, barcos,
fortificaciones), en **inglés**, pero vale para cualquier máquina.

De dónde sale: un short de referencia (el mecanismo de una oruga de tanque, 28 s, casi 5 millones de visualizaciones en
cinco días), estudiado en privado. Se aprende de él la estructura y el ritmo; **nada se copia**: ni frases, ni la máquina,
ni planos, y su canal no se nombra en ningún vídeo ni en ninguna descripción. Lo que este documento no dice (la voz, el
motor, los subtítulos, las herramientas) sigue como en `formato/BIBLIA.md`.

## 1. El formato en cuatro líneas

- Un short vertical de **28 a 42 s** (tope 45, nunca 60) que explica **una sola cosa** de **una sola máquina**: por qué un
  tanque se golpea a sí mismo, cómo un avión dispara a través de su hélice sin romperla, por qué una ametralladora lleva
  agua alrededor del cañón.
- Una voz de narrador seria y clara, sin prisa pero sin pausas, desde el primer fotograma. Sin intro, sin logo, sin «sígueme».
- **La máquina es la protagonista**: un modelo 3D de dibujos, reconocible, que se abre, se corta, se despiece y se mueve a
  cámara lenta para enseñar el mecanismo. Rótulos cortos con el nombre de cada pieza y flechas de movimiento.
- Subtítulos de una palabra, como en el otro formato.

## 2. Lo medido en la referencia

| | La referencia | Para la fábrica |
|---|---|---|
| Duración | 28 s | **30 a 40 s** (tope 45) |
| Palabras | unas 75 | **80 a 120** (contadas con `wc -w`) |
| Palabras por segundo | unas 2,7 | **2,8 a 3,2**: más despacio que el otro formato; la imagen tiene que dar tiempo a entender |
| Frases | 10-12, de 3 a 12 palabras | frases **cortas**; ninguna de más de 15 palabras |
| La voz empieza en | 0,0 s | 0,0 s |
| Personajes | ninguno | ninguno o uno de apoyo (un tanquista, un mecánico) que reacciona; nunca roba el plano a la máquina |

- Acaba en la última palabra, y esa palabra (o la anterior) es el **«clac»**: el momento en que el mecanismo se cierra.
- La descripción del vídeo hace la mitad del trabajo de confianza: explica, matiza y cita fuentes (§ 8).

## 3. El guion

### 3.1 El tema que vale

Las cuatro cosas, o se busca otro:

1. **Una máquina concreta y real**, con nombre y versión: «un T-34-85 de los últimos», «un Sopwith Camel», «un MG 42».
   Nada de «los tanques» en general.
2. **Una rareza que se puede enseñar en un plano**: algo que, dicho solo, parece un error, un disparate o imposible (se
   golpea a sí mismo, dispara a través de su propia hélice, va cubierto de cemento, tiene el motor dentro de la cabina).
3. **Un mecanismo real que se explica en tres a cinco pasos que se ven**: piezas que se mueven, en orden. Si para entenderlo
   hacen falta fórmulas o más de cinco pasos, no vale para 35 s.
4. **Un giro o un «clac»**: el momento en que la rareza deja de ser un error y resulta ser la solución («Parece un fallo…
   hasta que llegan aquí»). Si no hay giro, es una ficha técnica, no un short.

Lo que no funciona: las listas de datos (calibre, peso, velocidad), las comparaciones «cuál es mejor», los temas que solo se
entienden con mapas de batalla, y todo lo que no se puede dibujar.

### 3.2 El gancho

Una frase de **4 a 10 palabras**, en presente, que afirma la rareza sin preparación y se ve en el primer fotograma. Moldes
(ejemplos propios, no de la referencia):

| Molde | Ejemplo |
|---|---|
| **Esta máquina hace X** (la rareza) | «This plane shoots through its own propeller.» |
| **Esta pieza parece un error** | «This machine gun is wearing a water jacket.» |
| **Si no hiciera X, pasaría Y** (lo que está en juego, como segunda frase o dentro de la primera) | «And if it stops, the gun melts.» |
| **Lo llevaban a propósito** | «They covered this tank in cement. On purpose.» |

Justo después del gancho, **lo que está en juego** en una frase («Y si deja de hacerlo, pierde la oruga»). Nada de
preguntas de entrada («Did you know…?»), nada de fechas ni de «In World War Two…» delante: el contexto va después.

### 3.3 La estructura (para unos 35 s y 100 palabras)

| Tramo | Segundos | Qué pasa |
|---|---|---|
| Gancho | 0 a 3 | La rareza, en una frase, y ya se ve |
| Lo que está en juego | 3 a 5 | Qué pasaría si no lo hiciera |
| Qué es | 5 a 8 | La máquina y su versión, en una frase («It's a late T-34-85.») |
| El mecanismo | 8 a 28 | De tres a cinco pasos, uno por frase, cada uno con su imagen: la pieza, cómo se mueve, por qué se sale, se rompe o se calienta |
| El giro | 28 a 32 | «Parece un error… hasta que llega aquí.» El hueco que se cierra |
| El clac | 32 a 36 | La pieza que lo resuelve, en acción. Una palabra de sonido («Clack.») si cabe. Fin |

Variante: **«dos maneras»** (cómo lo hacía uno y cómo lo hacía otro), solo si la diferencia se ve de un vistazo.

### 3.4 Cómo se escribe

- **Inglés americano, hablado**: frases cortas, sujeto y verbo, contracciones («it's», «doesn't»). Una idea por frase.
- **Presente**: «The pins slide out», no «would slide out».
- **Concreto y verificable**: piezas con su nombre corriente («the track pins», «the propeller», «the barrel»), una o dos
  cifras como mucho. Nada de jerga sin explicar.
- **Honesto con las versiones**: si no todas las versiones lo hacían, el guion dice cuál («a late T-34-85») y la
  descripción matiza (§ 8). Nada de «all tanks» si no es verdad.
- **Sin adjetivos de relleno** («incredible», «insane», «genius»): la rareza ya es el gancho.
- **Nunca se describe lo que ya se ve** y nunca se explica el clac después de que suene.
- **Verdad**: el mecanismo y cada cifra, comprobados en dos fuentes (§ 4). Si las fuentes no coinciden, se dice lo seguro.

### 3.5 El ritmo de la voz

**2,8 a 3,2 palabras por segundo**: la voz de la casa al natural, sin apretarla. Se locuta con
`python herramientas/voz.py V --idioma en --pps 3.0 --pausa-max 0.3` (una pausa corta tras el gancho y antes del clac
ayuda). **De 80 a 120 palabras** para 30-40 s. Con más de 125 se pasa de 45 s; con menos de 75 se queda en un vídeo de 25 s.

### 3.6 El idioma

- **Inglés** (`en`) es el idioma de este formato y del nicho militar: un público amplio y anglófono.
- Si un encargo pide otro idioma, se escribe de primeras en ese idioma, con las mismas reglas.
- Las unidades, como las diría el narrador de ese idioma (en inglés: inches, tons, mph; el calibre, como se conoce: «85 mm gun»).

## 4. De la idea al guion

1. **Investigar** la máquina y la rareza: qué hace, en qué versiones y por qué. Fuentes buenas: manuales de la época, museos
   (The Tank Museum de Bovington, el Smithsonian, el Imperial War Museum, el National WWII Museum, museos de aviación),
   libros y artículos de historiadores, y Wikipedia solo como punto de partida. **Dos fuentes independientes** para el
   mecanismo; se apunta en `investigacion.md`, separando lo comprobado de lo que es leyenda de foro.
2. **Encontrar la rareza**: si la idea viene sin ella («un vídeo del Tiger»), se busca en esa máquina algo que parezca un
   error y no lo sea.
3. **Partir el mecanismo en pasos que se ven**: de tres a cinco, cada uno con una pieza que se mueve.
4. **Escribir tres ganchos** de moldes distintos y quedarse con el más corto que se entiende solo.
5. **Escribir el guion** con la tabla del 3.3 y contar las palabras con `wc -w`.
6. **Apuntar los matices** para la descripción: qué versiones sí y cuáles no, qué está simplificado en la animación.

## 5. La imagen

### 5.1 La máquina

- **Se construye como pieza** (`motor/API.md` § 12) en `V/escena/piezas/`, con cajas, cilindros, tornos y extrusiones, y
  con **partes sueltas** (`p.parte`) para todo lo que el guion mueve: la oruga, los pasadores, la hélice, el cerrojo, la
  torreta. Proporciones reconocibles a primera vista (la silueta es lo que la identifica): mira fotos de la máquina antes.
- **Colores de su época**, saturados a lo dibujo: verde oliva, gris panzer, arena, caqui, con tinta negra. Las piezas del
  mecanismo, de un **color de acento** (amarillo o naranja) cuando se explican, para que el ojo vaya a ellas.
- **Insignias**: genéricas y discretas (una estrella, un número de torreta). **Nunca esvásticas ni símbolos de odio**,
  aunque la máquina los llevara: una cruz de balance o nada.

### 5.2 Cómo se enseña el mecanismo

- **Cortes y rayos X**: la carcasa se aparta, se vuelve transparente (`cristal`) o se corta por la mitad para ver dentro.
- **Despiece**: las piezas se separan en el aire, se ve cada una y vuelven a su sitio.
- **Cámara lenta y repetición**: el movimiento clave se ve dos veces, la segunda más cerca y más despacio.
- **Rótulos**: aquí **sí hay texto en pantalla además de los subtítulos**: el nombre de la pieza en una o dos palabras
  (`cartel`, en inglés y en mayúsculas: «TRACK PIN», «RETURN PLATE»), cerca de la pieza y fuera de la franja de los
  subtítulos (del 62 al 78 % de la altura). Como mucho dos rótulos a la vez.
- **Flechas** de movimiento (una pieza propia: flecha plana de color de acento) que dicen hacia dónde se mueve algo.
- **Cada frase, su imagen**, literal, como en el otro formato. El primer fotograma ya enseña la rareza (la máquina haciendo
  lo raro), no un plano general vacío.

### 5.3 El mundo y la luz

- Uno o dos platós como mucho: la máquina **en su sitio** (un camino de barro, un aeródromo, la cubierta de un barco) y un
  **fondo neutro de taller o de plano técnico** (suelo de cuadrícula, luz de estudio) para los cortes y los despieces.
- La luz cambia una o dos veces con sentido: exterior para la máquina en acción, estudio para la explicación, y vuelta al
  exterior para el clac.
- Sin sangre, sin heridos, sin muertos, sin escenas de combate contra personas. La máquina funciona; no mata a nadie en
  pantalla.

### 5.4 La cámara

- Más pausada que en el otro formato: **de 10 a 18 planos** en 35 s, de 1,5 a 4 s cada uno. Dentro de cada plano algo se
  mueve siempre (la pieza, la cámara que rodea la máquina).
- Órbitas lentas alrededor de la máquina, empujes hacia la pieza que se explica y cortes a primer plano para el clac.

### 5.5 Los subtítulos

Como en `formato/BIBLIA.md` § 5.4.

## 6. El sonido

- **Voz**: firme, seria, de documental. Lo que más alto suena.
- **Música**: un fondo tenso o de documental, ligero, unos 12 dB por debajo de la voz. Nada épico de tráiler.
- **Efectos mecánicos**: el metal, los engranajes, el motor, el chirrido de la oruga, el golpe del clac (el más fuerte del
  vídeo). De 8 a 16 por vídeo, cada uno en su palabra.
- **Nivel**: −14 LUFS. Los créditos de música y efectos, en la descripción.

## 7. Los límites del nicho militar

Este formato **explica historia y curiosidades técnicas**, al nivel de un museo o un documental. Por eso:

- **Sí**: cómo se movía, se protegía, se refrigeraba, se apuntaba o se mantenía una máquina; por qué tenía una forma rara;
  qué problema de ingeniería resolvía; máquinas, armas y vehículos históricos (sobre todo de la Segunda Guerra Mundial y de
  antes), y curiosidades públicas de los posteriores.
- **No**: instrucciones para fabricar, reparar, modificar o mejorar armas, munición o explosivos; cómo funcionan por dentro
  la munición, las espoletas, las minas o los explosivos; detalles técnicos de armas en servicio hoy que no sean
  curiosidades conocidas; cómo hacer más daño. Si un tema necesita eso para entenderse, se elige otro.
- **Respeto**: sin glorificar la guerra, a un bando ni crímenes de guerra; sin símbolos de odio (§ 5.1); sin conflictos
  actuales. El tono es el de un museo: curioso y serio.

## 8. La descripción del vídeo (`renders/descripcion.txt`)

Arriba, tres títulos posibles (menos de 60 caracteres, en inglés, sin cebo falso: el gancho o la pregunta que responde,
p. ej. «This tank hits itself. Why?»). Debajo, en inglés:

1. El mecanismo en **tres o cuatro frases** de lenguaje corriente.
2. **Una pregunta** para comentarios («Genius or design flaw? Tell me below.»).
3. **Los matices**: qué versiones sí y cuáles no, qué está simplificado o aproximado en la animación.
4. **Las fuentes consultadas** (sin enlaces de afiliados): el manual, el museo, el libro.
5. Una línea: «3D animated recreation. Not real footage. Synthetic narration.»
6. Hashtags: de 5 a 8 (#history #ww2 #tanks #engineering #military… los que toquen).
7. Debajo, los créditos de música y efectos que pone la mezcla.

## 9. Antes de dar un vídeo por bueno

- [ ] La primera frase es la rareza, se entiende sola y se ve en el primer fotograma.
- [ ] Hay lo que está en juego, la máquina con su versión, de tres a cinco pasos del mecanismo, el giro y el clac.
- [ ] El mecanismo y cada cifra tienen dos fuentes en `investigacion.md`; los matices van en la descripción.
- [ ] De 80 a 120 palabras; el vídeo dura de 28 a 45 s y acaba en el clac.
- [ ] La máquina se reconoce, y cada paso del mecanismo se ve (corte, despiece, cámara lenta) con su rótulo si hace falta.
- [ ] De 10 a 18 planos; ninguno quieto más de 3 s; nada importante en la franja de los subtítulos.
- [ ] Sin esvásticas ni símbolos de odio, sin sangre, sin nada de lo que prohíbe el § 7.
- [ ] Cada cosa que se mueve suena; el clac es el golpe más fuerte.
- [ ] La descripción lleva explicación, pregunta, matices, fuentes y el aviso de recreación animada.
