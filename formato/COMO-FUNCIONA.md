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

- Un short vertical de **30 a 36 s** (tope 40, nunca 60) que explica **una sola cosa** de **una sola máquina**: por qué un
  tanque se golpea a sí mismo, cómo un avión dispara a través de su hélice sin romperla, por qué una ametralladora lleva
  agua alrededor del cañón.
- Una voz de narrador seria y clara, sin prisa pero sin pausas, desde el primer fotograma. Sin intro, sin logo, sin «sígueme».
- **La máquina es la protagonista**: un modelo 3D realista de la máquina de verdad (con licencia), en su sitio, a pleno día
  y con color (el mar, la pista, el campo, la ciudad), que se vuelve de cristal (rayos X), se corta y se mueve a cámara lenta para enseñar el
  mecanismo. Infografía técnica encima: el nombre de cada pieza, cotas, ángulos, conos de visión.
- Subtítulos de una palabra, como en el otro formato.

## 2. Lo medido en la referencia

| | La referencia | Para la fábrica |
|---|---|---|
| Duración | 28 s | **30 a 36 s** (tope 40) |
| Palabras | unas 75 | **80 a 100** (contadas con `wc -w`) |
| Palabras por segundo | unas 2,7 | **2,8 a 3,2**: más despacio que el otro formato; la imagen tiene que dar tiempo a entender |
| Frases | 10-12, de 3 a 12 palabras | frases **cortas**; ninguna de más de 15 palabras |
| La voz empieza en | 0,0 s | 0,0 s |
| Personajes | maniquíes sin cara | maniquíes sin cara (`maniqui`) solo para la escala y los puestos; nunca protagonistas |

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

Justo después del gancho, **lo que está en juego** en una frase («Y si deja de hacerlo, pierde la oruga»): **una
consecuencia física que se ve** (el cañón se funde, el planeador se rompe, el tanque se queda clavado), nunca una
comparación abstracta («the same steel would stop far less») ni una frase que haya que pensar («Unfold him, and he no
longer fits»). Nada de preguntas de entrada («Did you know…?»), nada de fechas ni de «In World War Two…» delante: el contexto va después.

**Lo medido en el canal (13-12-2026).** Lo que decide si un Short despega es «Se quedaron viendo» en YouTube Studio: la
parte de la gente que no lo desliza al verlo aparecer. La Maxim (74,5 %) hizo 100.000 visitas en dos días; el avión del
planeador (74,2 %) va por el mismo camino; el Tiger I (61 %) y el Maus con «¿adivinas el tanque?» (52,5 %) se quedaron en
1.300-1.400. Lo que tiene el bueno:

1. **Un hecho que parece imposible**, no solo curioso: «This machine gun has a hatch for snow.» Quien lo oye piensa
   «¿por qué?». «Why the Tiger I had 48 wheels» es curioso, pero no imposible (61 %).
2. **Afirmado, o un «why…» sobre lo que se ve** (`GANCHOS.md`), nunca un examen ni contado por un testigo: nada de «Can you guess…» (el Maus: 52,5 %), «They found…» ni
   «Did you know…».
3. **El primer fotograma es la pieza rara haciendo lo raro, en primer plano y con su etiqueta**: las manos metiendo nieve
   en la trampilla abierta («SNOW HATCH»). No un plano general de la máquina.
4. **A los 3 segundos, lo que está en juego** («Without it, the gun can overheat»).
5. **El mecanismo sube** paso a paso (calor, el agua hierve, sale vapor, baja el nivel, las latas congeladas) hasta el
   «clack» (la nieve).

De los tres ganchos que se escriben (§ 4), gana el que pasa la prueba: **¿parece imposible y se puede ver en el primer
fotograma?** El objetivo, a las 24 horas: **75 % o más** en «Se quedaron viendo». Por debajo del 70 %, se apunta el
gancho en el `INFORME.md` para no repetirlo.

**Lo medido en el canal (20-12-2026, con los nueve primeros vídeos del formato).** Las curvas de retención de YouTube Studio
enseñan un precipicio **a los 5-8 s** en los que menos se vieron (el tronco: 60 % visto de media; el IS-3 y la cota de
malla: 69 %; también el Char B1), y **justo ahí todos decían la ficha**: «It's a British Mark Four from nineteen
seventeen», «It's the Soviet IS-3 of nineteen forty-five». Los que no caen ahí (el planeador, 80 %; la Maxim, 76 %) bajan
despacio y sin escalón. Por eso (lo aprobó el dueño, 20-12-2026):

1. **No hay frase de ficha.** Nada de «It's a … from …» ni «This is a …» después del gancho: de lo que está en juego se
   pasa **directo al primer paso del mecanismo**. El nombre y la versión van en el rótulo del plano (la etiqueta de la
   máquina) o, si hace falta, dentro de una frase del mecanismo («The Maxim's barrel runs inside a jacket of water»); el
   año y los matices, en la descripción.
2. **Lo que está en juego es una consecuencia física** (arriba).
3. **El primer fotograma es un primer plano de la rareza**, nunca un plano general del sitio: el Tiger que arranca a
   manivela empezó con un plano abierto de la nieve y se quedó en un 47 % de «Se quedaron viendo», el peor del canal.
4. **Más corto**: de 30 a 36 s (tope 40) y de 80 a 100 palabras; los que más se vieron enteros duran de 33 a 36 s.

Las metas, mirando YouTube Studio a las 48 horas: **70 % o más** en «Se quedaron viendo», **75 % o más** de «Porcentaje
medio visto», y **ningún escalón** en la curva entre los 3 y los 10 s. El que no llega, se apunta en su `INFORME.md` con
el segundo donde cae y lo que decía la voz ahí.

### 3.2 bis El gancho de los tanques: «¿Qué tanque es?» (desde el 08-12-2026, lo pidió el dueño del canal)

> **En pausa desde el 13-12-2026** (lo decidió el dueño): el «¿qué tanque es?» midió un 52,5 % en «Se quedaron viendo» y
> los vídeos de Blender no casaban con el resto. Hasta que se retome, un vídeo de un tanque es un vídeo más de este
> formato: el gancho del § 3.2 (un hecho que parece imposible, afirmado), el motor y el mundo de dibujo del § 5, como la
> Maxim y el avión del planeador. Lo de abajo se guarda para cuando se retome.

**Todo vídeo de un tanque empieza igual**, y esa repetición es la marca del canal:

1. **El dato y la pregunta (0 a ~3 s), sin el tanque.** El plano de presentación (`camara: "presentacion"`,
   `formato/BLENDER.md` § 8): siempre el mismo encuadre, quieto y bajo, de lado sobre un camino **vacío**. La voz dice
   **un dato raro y verdadero** y pregunta: «This tank weighs 188 tons. Can you guess which one it is?». Nada de silueta
   (el dueño la vio demasiado fácil): el tanque no se ve hasta que entra.
2. **La pausa para adivinar (3 a 4 s; en el guion `[pausa 3.5]`).** Después de la pregunta, silencio: el camino sigue vacío, el soldadito se rasca
   el casco (`piensa`) y sale un «?» grande. El que mira tiene que tener tiempo de pensar su respuesta: **el tanque no
   asoma ni un centímetro antes** (lo pidió el dueño: en la primera prueba se veía antes de acabar la pregunta).
3. **Entra el tanque.** Por la izquierda, rodando, y se para en el centro (`llega: [entra, para]`); el soldadito da un
   salto, se aparta y lo presenta con la mano; la voz dice su nombre **solo cuando ya está entero en el plano**, nunca
   justo después de la pregunta: «It's the Maus.» (El KV-2, 10-12-2026, decía el nombre a los 2 s de preguntar y fue el
   que menos se vio: el que lo sabe se va y el que no, no tiene por qué quedarse.)
4. **El resto**: los rasgos del tanque, cada uno con su explicación: **los soldaditos de la casa lo presentan** (uno al
   lado del tanque señala y sale una gráfica: el peso contra otros tanques, el calibre, por qué dos cañones, por qué las
   cadenas tan anchas; `soldados` en la ficha y `grafica` en la infografía), luego **los rayos X** con la tripulación (cuántos
   eran y dónde iba cada uno) y lo de dentro, y la historia corta (qué fue de él).

**El vídeo modelo es el del Maus** (09-12-2026, el dueño: «perfecto»): su guion, sus planos y su sonido están en
`formato/BLENDER.md` § 9 y `blender/ejemplo/`. La pausa para adivinar se escribe en el guion `[pausa 3.5]` (el dueño,
09-12-2026: «más tiempo para adivinar»; subida de 2,5 a 3,5 s el 10-12-2026).

**Lo medido en el canal (10-12-2026, con los tres primeros vídeos)**: el Maus (38 s) y el Tiger I (37 s, hecho por la
fábrica sola; 1.400 vistas, el 57 % lo vio entero) funcionaron; el KV-2 (52 s, con más datos y más planos) se quedó en
173 vistas y un 34 %. En los shorts, cuanto más largo, menos parte se ve, y eso es lo que mira YouTube para repartirlo.
Por eso, en los vídeos de tanques (lo pidió el dueño, 10-12-2026):

- **De 30 a 40 s, nunca más de 40** (el dueño, 25-12-2026), también en los vídeos «especiales» o hechos a mano. Más datos no es mejor.
- **De 3 a 4 rasgos del tanque**, no 5 o más: los más raros, cada uno con su imagen.
- **Un rasgo por plano**, al ritmo del Tiger I: nada de planos lentos de ambiente ni de presentación del sitio fuera del
  plano de la pregunta.
- La pausa para adivinar y el nombre del tanque, como dice el paso 2 y el 3: nunca se acortan para que quepa más.

**Los soldaditos son la cara del canal** (lo pidió el dueño): salen en casi todos los planos y hacen cosas, no posan.
Uno presenta el vídeo desde el camino (saluda, pregunta con las manos, piensa, se aparta cuando llega el tanque), otros
señalan la pieza de la que se habla, enseñan las gráficas, van dentro en los rayos X y celebran o saludan al final.
Siempre el mismo muñeco (casco grande, ojos redondos, verde plástico), para que se le reconozca de un vídeo a otro.

**El sitio cambia con el tanque** (`mundo` en `modelo.json` o en cada ficha): el encuadre de la presentación es siempre el
mismo, pero el fondo es el de donde sirvió: `bosque` (Europa), `desierto` (África del Norte, Oriente Medio), `nieve` (el
frente del Este en invierno), `agua` (los anfibios, flotando). Un vídeo puede mezclar mundos si la historia lo pide (se
probó en el bosque y se usó en el desierto).

Aquí la pregunta de entrada sí vale (es el juego del canal); el resto de las reglas del 3.2 siguen: corta, en presente, y
el dato tiene que ser verdad y tener fuente.

### 3.3 La estructura (para unos 33 s y 90 palabras)

| Tramo | Segundos | Qué pasa |
|---|---|---|
| Gancho | 0 a 3 | La rareza, en una frase, y ya se ve |
| Lo que está en juego | 3 a 5 | Qué pasaría si no lo hiciera: una consecuencia física que se ve |
| El mecanismo | 5 a 26 | Empieza ya en el segundo 5, sin frase de ficha (§ 3.2, lo medido el 20-12-2026). De tres a cinco pasos, uno por frase, cada uno con su imagen: la pieza, cómo se mueve, por qué se sale, se rompe o se calienta |
| El giro | 26 a 30 | «Parece un error… hasta que llega aquí.» El hueco que se cierra |
| El clac | 30 a 34 | La pieza que lo resuelve, en acción. Una palabra de sonido («Clack.») si cabe. Fin |

Variante: **«dos maneras»** (cómo lo hacía uno y cómo lo hacía otro), solo si la diferencia se ve de un vistazo.

### 3.4 Cómo se escribe

- **Inglés americano, hablado**: frases cortas, sujeto y verbo, contracciones («it's», «doesn't»). Una idea por frase.
- **Presente**: «The pins slide out», no «would slide out».
- **Concreto y verificable**: piezas con su nombre corriente («the track pins», «the propeller», «the barrel»), una o dos
  cifras como mucho. Nada de jerga sin explicar.
- **Honesto con las versiones**: si no todas las versiones lo hacían, el guion lo dice dentro de una frase del mecanismo o
  del gancho («a late T-34-85's tracks…»), nunca en una frase de ficha aparte, y la descripción matiza (§ 8). Nada de «all tanks» si no es verdad.
- **Sin adjetivos de relleno** («incredible», «insane», «genius»): la rareza ya es el gancho.
- **Nunca se describe lo que ya se ve** y nunca se explica el clac después de que suene.
- **Verdad**: el mecanismo y cada cifra, comprobados en dos fuentes (§ 4). Si las fuentes no coinciden, se dice lo seguro.

### 3.5 El ritmo de la voz

**2,8 a 3,2 palabras por segundo**: la voz de la casa al natural, sin apretarla. Se locuta con
`python herramientas/voz.py V --idioma en --pps 3.0 --pausa-max 0.3` (una pausa corta tras el gancho y antes del clac
ayuda). **De 80 a 100 palabras** para 30-36 s. Con más de 110 se pasa de 40 s; con menos de 75 se queda en un vídeo de 25 s.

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
4. **Sacar los ganchos del motor** (`GANCHOS.md`) y quedarse con el más corto que se entiende solo.
5. **Escribir el guion** con la tabla del 3.3 y contar las palabras con `wc -w`.
6. **Apuntar los matices** para la descripción: qué versiones sí y cuáles no, qué está simplificado en la animación.

## 5. La imagen

**Desde el 13-12-2026 todo se hace en el motor, tanques incluidos; Blender queda en pausa** (lo pidió el dueño). El
Mark IV del tronco (13-12-2026) salió de Blender con árboles, hierba y cielo de foto, y el tanque y los soldaditos de
dibujo encima: no casaban. La Maxim (108.000 vistas) y el avión del planeador se hicieron en el motor y su mundo es de
dibujo, y esos son los que funcionan. La receta de Blender (`formato/BLENDER.md`) se guarda para cuando se retome.

**El mundo es de dibujo, en el mismo estilo que la máquina y los soldaditos**: suelo de color liso o con la textura
sencilla del motor (`hierba`, `tierra`, `roca`; la nieve y la arena, de color liso), árboles, rocas, sacos y casas del kit (formas sencillas,
de pocas caras, colores planos y vivos), y el cielo de las luces del motor. **Nada de fotos**: ni cielos de HDRI, ni
texturas fotográficas de hierba, tierra o corteza, ni escaneos (§ 5.1). Si una foto del banco parece un paisaje de
verdad con un dibujo pegado encima, está mal: se cambia el fondo, no la máquina. El modelo de referencia es la Maxim: la
nieve lisa, los abetos de cono, los sacos redondos y el cielo azul con nubes.

Desde el 07-12-2026 este formato va en el **modo realista** del motor (`motor/API.md` § 15): `crearCorto({ estilo:
'realista', ... })`. La referencia visual es un segundo canal de animaciones 3D de tanques, estudiado en privado (sus Shorts
pasaron de 1 a 7 millones de visualizaciones en su primer mes): **realismo técnico estilizado**, unos dos tercios de render
realista y un tercio de infografía. Se aprende el aspecto; nada se copia (ni sus temas uno a uno, ni planos, ni frases, ni
rótulos), y el canal no se nombra nunca.

### 5.1 La máquina

- **Un modelo 3D de verdad**, no una pieza de cajas: se busca y se baja con `python herramientas/modelos.py` (solo CC BY,
  CC BY-SA o CC0; el crédito va solo a la descripción). La pieza `modelo` lo mide a su **largo real** y le pone las
  **partes** que el guion mueve (torreta, cañón, escotilla, rueda): `python herramientas/modelos.py nodos` enseña cómo se
  llaman.
- Antes de usarlo, mírale la cara en una foto del banco: **que sea la máquina y la versión que dice el guion** (un Sherman
  no es un Sherman cualquiera: M4A1, M4A3E8…). Si no hay un modelo bueno de esa versión, se cuenta la versión que sí hay
  o se construye (abajo). Nunca un modelo de otra máquina «parecida».
- **Limpio y sencillo, como el del Maxim** (11-12-2026, el que mejor ha funcionado: 59.000 vistas, el 81 % lo vio): piezas
  separadas, con sus colores o texturas, de pocas a medias caras, que casa con el mundo de dibujos del motor. **Nunca un
  escaneo** (fotogrametría o láser: una sola malla de cientos de miles o millones de caras, colores por vértice, sin
  texturas, con trozos del suelo y de lo que tenía alrededor) **ni un modelo que haya que reducir, partir o repintar con
  scripts propios** para que sirva: el cañón de Taiaroa (11-12-2026) se hizo con un escaneo reducido a mano y salió
  grumoso, sucio y de otro estilo que el resto; el dueño lo vio «horrible». Si `modelos.py ver` enseña un escaneo, se
  descarta aunque sea la máquina exacta.
- **Si no hay un modelo limpio, la fábrica la construye** en el mismo estilo de dibujos que los vídeos de animales (lo
  pidió el dueño, 12-12-2026): con las piezas del motor, con cuidado, hasta que se reconozca de un vistazo en una foto del
  banco (las proporciones, las piezas que la hacen única y las que mueve el guion), con sus colores y nunca gris sobre
  negro. Se dice en el `INFORME.md` y en la descripción («recreación animada»).
- **Que se mueva lo que se mueve en la realidad**: las partes (`partes`) giran, suben o se abren al ritmo de la voz
  (hélices que giran, ruedas, torreta, compuertas); la máquina se desplaza por su mundo en los planos de consecuencia. Una
  máquina quieta de principio a fin es un fallo.
- **Insignias**: las del modelo, si son las de su ejército y no son de odio; **nunca esvásticas ni símbolos de odio**,
  aunque la máquina los llevara (se tapa la pieza con `ocultar` o se elige otro modelo). Sin logotipos de terceros.
- Lo de dentro: la **tripulación es nuestro soldadito** (`blender/personaje.py`; de cristal esmerilado en los rayos X) y
  el mecanismo, piezas sencillas colocadas en su sitio real (`formato/BLENDER.md` § 5).

### 5.2 Los mundos: a pleno día, con color

- **Su sitio, al aire libre** (la mayoría de los planos): `luz: 'campo'` (cielo azul con nubes, la de por defecto),
  `'mar'` (barcos, aviones sobre el agua), `'dorado'` (atardecer: el gancho bonito o el final), `'ruinas'` (la ciudad en
  guerra). Suelo con textura (`hierba`, `tierra`, `adoquin`, agua) y cosas alrededor con color: el kit «guerra», edificios,
  árboles, vehículos. Para el **problema histórico** y para la **consecuencia** (la máquina haciendo lo suyo).
- **El diorama** (`luz: 'diorama'`): un trozo de mundo de 20 a 30 m flotando en un cielo claro. Para tácticas, posiciones
  y vistas de pájaro.
- **El estudio** (`luz: 'estudio'`, fondo degradado azul → turquesa, contraluz naranja, `suelo: '#2a3340'`): solo para
  la **ficha**, los **cortes y rayos X** de la pieza suelta y el **dato final**; como mucho uno de cada cuatro planos.
  Nunca un vídeo entero en el estudio.
- Dos o tres platós por vídeo; cada cambio de mundo, con un corte seco o un `destello`.

### 5.3 Cómo se enseña el mecanismo

- **Rayos X** (`rayosX`): el blindaje se vuelve cristal y se ve dentro (la tripulación, el proyectil, el mecanismo).
  `excepto` deja opaca la pieza que se explica.
- **Corte en sección** (`corte`): la mitad de la máquina desaparece con un barrido y se ve el interior; con `particulas:
  flujo` los gases, el fuego o el aceite recorren el camino que explica la voz (naranja que brilla).
- **Resaltar** (`resalta`): la pieza de la que se habla se enciende en cian mientras una `etiqueta` la nombra.
- **Primero el fallo, luego la solución**: cuando el mecanismo resuelve un problema, se enseña antes qué pasaría sin él:
  rótulo `aviso` rojo («WHAT IF», «WITHOUT IT») y la versión que sale mal; después, la de verdad. Es lo que más engancha de
  la referencia.
- **Infografía** (`hud`), en inglés y en mayúsculas, corta: `etiqueta` (una o dos palabras: «MUZZLE BRAKE»), `cota` en
  amarillo con la medida real («4.75 M»), `anillo` alrededor de la rareza en el gancho, `arco` para ángulos, `cono` rojo
  para lo que ve o barre el enemigo, `linea` para la línea de tiro, `flecha` para movimientos, `ficha` técnica al presentar
  la máquina, `dato` grande para la cifra final («18 EVER BUILT») y `mira` para la vista por el visor. Como mucho **dos
  elementos a la vez**, fuera de la franja de los subtítulos (del 62 al 78 % de la altura).
- **Cámara lenta y repetición**: el movimiento clave se ve dos veces, la segunda más cerca y más despacio.
- **Cada frase, su imagen**, literal. El primer fotograma ya enseña la rareza en primer plano, con un `anillo` encima.

### 5.4 La luz y el color

- **Luz de día y color vivo**: cielos azules con nubes, sol cálido, contraluz que recorta la máquina; las luces del modo
  realista ya traen la saturación y la exposición subidas. Nada de fondos negros ni grises, ni de gradaciones lavadas: el
  pulgar se para con color. Los acentos (resaltes, flujo, rótulos) en cian, naranja y amarillo saturados.
- Ni foto ni juguete: los colores son los de la cosa de verdad (verde oliva, gris naval, cielo, hierba), limpios y algo
  apagados en la Segunda Guerra Mundial; los modelos, de detalle medio, con un punto de dibujo que case con el soldadito.
- Nada de sangre, heridos ni muertos; ningún combate contra personas. Cuando el guion habla de un impacto o una explosión,
  se ve contra un edificio, un blanco de pruebas o una máquina vacía, con `humo`, `polvo` y `chispas`, nunca con gente.

### 5.5 La cámara

- **De 12 a 20 planos** en 35 s, de 1,2 a 3 s cada uno (la referencia corta cada 1,5 a 3 s). **Ningún plano quieto**: cada
  clave de cámara lleva `orbita` (8-15 grados por segundo alrededor de la máquina) o `empuje`, o las dos, y además algo se
  mueve en el cuadro (una parte, la máquina, partículas). Varía el sentido de la órbita de un plano al siguiente.
- Cuatro vistas que se alternan: **primerísimo plano** que gira alrededor de la rareza (el gancho), **contrapicado** que
  sigue a la máquina (fuerza y escala), **picado de diorama** o **cenital** (posiciones y ángulos) y **la mira** (lo que ve
  el tirador).
- El último plano vuelve al del gancho, más cerca: el círculo se cierra.

### 5.6 Los subtítulos

Como en `formato/BIBLIA.md` § 5.4. La infografía nunca los tapa.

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
7. Debajo, los créditos de música, efectos y **modelos 3D** que pone la mezcla (de `creditos.json`: los modelos los apunta
   `herramientas/modelos.py` al bajarlos).

## 9. Antes de dar un vídeo por bueno

- [ ] La primera frase es la rareza, se entiende sola y se ve en el primer fotograma.
- [ ] La rareza parece imposible (no solo curiosa), va afirmada (nada de «Can you guess…» ni «They found…») y el primer
      fotograma es la pieza rara haciendo lo raro, en primer plano y con su etiqueta (§ 3.2, lo medido).
- [ ] Tanques: el dato y la pregunta, `[pausa 3.5]` con el camino vacío, y el nombre solo cuando el tanque ya está entero
      en el plano; de 3 a 4 rasgos, uno por plano; de 30 a 40 s.
- [ ] Hay lo que está en juego (una consecuencia física), de tres a cinco pasos del mecanismo, el giro y el clac.
- [ ] **No hay frase de ficha** («It's a … from …», «This is a …»): del segundo 5 en adelante ya habla el mecanismo; el
      nombre va en el rótulo y el año en la descripción.
- [ ] El primer fotograma es un primer plano de la rareza (que ocupe al menos un tercio del cuadro), no un plano general.
- [ ] El mecanismo y cada cifra tienen dos fuentes en `investigacion.md`; los matices van en la descripción.
- [ ] De 80 a 100 palabras; el vídeo dura de 28 a 40 s y acaba en el clac.
- [ ] Va en el modo realista; el modelo es la máquina y la versión del guion (mirado en una foto), con licencia válida y su
      crédito en `creditos.json`; limpio y sencillo como el del Maxim, nunca un escaneo ni uno rehecho con scripts. Si no
      lo había, la máquina está construida en el estilo de dibujos y se reconoce de un vistazo en la foto del banco.
- [ ] Mirando la hoja de contactos: luz de día y color en la mayoría de los planos; estudio en uno de cada cuatro como
      mucho; nada negro ni gris; cada plano con `orbita` o `empuje` y algo que se mueve.
- [ ] Cada paso del mecanismo se ve (rayos X, corte, resalte, cámara lenta) con su etiqueta; si hay problema, primero el
      fallo y luego la solución.
- [ ] De 12 a 20 planos; ninguno quieto más de 3 s; infografía como mucho de dos en dos y nada en la franja de los
      subtítulos.
- [ ] Sin esvásticas ni símbolos de odio, sin sangre, sin nada de lo que prohíbe el § 7.
- [ ] Cada cosa que se mueve suena; el clac es el golpe más fuerte.
- [ ] La descripción lleva explicación, pregunta, matices, fuentes y el aviso de recreación animada.
