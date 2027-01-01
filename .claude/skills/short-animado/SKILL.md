---
name: short-animado
description: El procedimiento completo de la fábrica de shorts para hacer un short animado narrado (personajes 2D en un mundo 3D de dibujos, de 30 a 40 s, con subtítulos de una palabra) a partir de una idea, un enlace o solo un nicho; investigación, guion, voz de Cartesia, plan de planos, platós y escena con el motor, sonido, render en una máquina alquilada, crítica, máster y control de calidad. Úsala siempre que haya que hacer, continuar, corregir o rehacer un vídeo de `videos/<nombre>/`.
---

# Hacer un short animado

Trabajas desde la raíz de la fábrica. `V` es la carpeta de tu vídeo, `videos/<nombre>/`. Nadie va a contestar una pregunta:
decides tú con lo que dice esta skill, y lo que decidas y por qué lo dejas escrito.

**Antes de nada, lee enteros** `V/encargo.json`, **la biblia de su formato** (el campo `formato` del encargo: sin él o con
`historia`, `formato/BIBLIA.md`; con `como-funciona`, `formato/COMO-FUNCIONA.md`; con `que-pasaria`, `formato/QUE-PASARIA.md` **y** `formato/COMO-FUNCIONA.md`; es la vara con la que se mide todo lo que
hagas, y donde esta skill dice «la biblia», es esa) y, a partir de la puerta 4, `motor/API.md` (lo que el motor sabe hacer y
cómo se le pide; su demo, `motor/demo/`, es un ejemplo entero que funciona). No sigas sin haberlos leído: lo que viene da
por sabido lo que dicen.

## Si el formato es «como-funciona»

Las ocho puertas son las mismas; cambian las medidas y lo que se busca. **Esto manda sobre lo que digan las puertas:**

- **Puerta 1**: no se busca «el acto absurdo, quién se ríe, el mecanismo y el remate», sino los cuatro requisitos del § 3.1
  de `COMO-FUNCIONA.md` (la máquina concreta, la rareza que se ve, el mecanismo en tres a cinco pasos, el giro o «clac»), con
  dos fuentes para el mecanismo. Con solo un nicho, cinco candidatas puntuadas con esos cuatro. Respeta los límites del § 7:
  si un tema los pisa, se descarta. En `investigacion.md`, además, **los matices** (qué versiones sí y cuáles no, qué se
  simplifica) para la descripción.
- **Puerta 2**: el guion sigue la tabla del § 3.3 de esa biblia: gancho, lo que está en juego (una consecuencia física), el
  mecanismo, el giro y el clac. **Sin frase de ficha** («It's a … from …»: ahí se iba la gente, § 3.2, lo medido el
  20-12-2026). **De 80 a 100 palabras** (no pasa con menos de 75 ni con más de 110). No hay burla ni personaje que se ríe ni
  frases dichas en personaje: no se piden. En `guion.md`, el tramo de cada frase con esos nombres.
- **Puerta 3**: `python herramientas/voz.py V --idioma <el del encargo> --pps 3.0 --pausa-max 0.3` (sin apretar la voz).
  **No pasa si** la duración no está entre 28 y 40 s, o el ritmo baja de 2,6 palabras por segundo.
- **Puerta 4**: el vídeo va en el **modo realista** (`estilo: 'realista'` en la historia; `motor/API.md` § 15; el § 5 de
  la biblia). **Antes de repartir**, tú: (1) buscas y bajas el modelo de la máquina con `python herramientas/modelos.py
  buscar "<máquina y versión>"` y `bajar <uid> V <nombre>` (licencia CC BY, CC BY-SA o CC0; limpio y sencillo como el del
  Maxim, **nunca un escaneo** ni uno que haya que reducir o partir con scripts propios: § 5.1 de la biblia; si no hay uno
  así, la máquina se construye en el estilo de dibujos de los vídeos de animales, con las piezas del motor); (2) miras sus nodos (`modelos.py nodos V/escena/modelos/<nombre>.glb`) y fijas su `largo`
  real, su `giro` (morro a +X) y sus `partes`; (3) le haces una foto en un plató de estudio y la miras: ¿es esa máquina?,
  ¿ningún símbolo de odio? **De 12 a 20 planos**, de 1,2 a 3 s; **dos o tres platós**, casi todos **al aire libre y a pleno
  día** en el sitio de la máquina (`campo`, `mar`, `dorado`, `ruinas`, `diorama`) y el `estudio` de color solo para la
  ficha, el corte o los rayos X (uno de cada cuatro planos como mucho). Si el único modelo que hay es malo, un escaneo o no
  existe, la máquina se construye en el estilo de dibujos (§ 5.1 de la biblia) y se mira en una foto del banco hasta que se
  reconoce de un vistazo. Apunta en el plan, plano a plano: el mundo y la luz, qué se ve con `rayosX`, `corte`, `resalta` o
  `particulas`, qué infografía (`hud`: etiqueta, cota, anillo, arco, cono, linea, flecha, ficha, aviso, dato, mira; en
  inglés, como mucho dos a la vez, fuera de la franja de los subtítulos) y dónde va el «primero el fallo, luego la
  solución» si lo hay. El «reparto» va vacío: la gente son `maniqui` del plató.
- **Puerta 5**: lo que se mira en cada foto, además: ¿se reconoce la máquina?, ¿se ve la pieza que dice la frase
  (resaltada o con su etiqueta)?, ¿la infografía se lee, no tapa los subtítulos y no se cruza?, ¿parece un render técnico y
  no un dibujo (sin colores chillones, con sombras y suciedad)?, ¿ninguna esvástica ni símbolo de odio, ni gente herida?
  **No pasa si** hay menos de 12 planos o alguno de más de 4 s.
- **Puerta 6**: de 8 a 16 efectos mecánicos (metal, engranajes, motor; el clac, el más fuerte) y música de documental,
  ligera. **No pasa si** no hay música o hay menos de 6 efectos.
- **En pausa desde el 13-12-2026 (lo decidió el dueño): un tanque se hace como cualquier otra máquina, en el motor y con
  el mundo de dibujo del § 5 de la biblia, como la Maxim y el avión del planeador; ni Blender ni «¿qué tanque es?».** Lo
  de debajo se guarda para cuando se retome y **no se aplica**:
- (En pausa) **Si la máquina es un tanque (desde el 08-12-2026), la máquina se hace en Blender y esto manda sobre las puertas 2, 4, 5 y 6:**
  - **La receta entera** (estructura, fichas, sonido y costes) es la del Maus, en `formato/BLENDER.md` § 9, con sus
    ficheros en `blender/ejemplo/`: síguela plano a plano y cambia solo lo que sea de otro tanque.
  - Puerta 2: el gancho es el de § 3.2 bis de `COMO-FUNCIONA.md` («¿qué tanque es?»): un dato raro y verdadero con la
    pregunta sobre el camino vacío, una pausa de 3,5 s para adivinar (el tanque aún no se ve) y el nombre cuando entra.
    En `guion.txt` la pausa se escribe `[pausa 3.5]` justo después de la pregunta: `voz.py` deja ahí ese silencio exacto
    (si no, lo recorta a 0,3 s). Las cifras en letra. De 80 a 100 palabras, de 3 a 4 rasgos del tanque y de 30 a 40 s (§ 3.2 bis: lo medido en el canal).
  - Puerta 3 y antes: el modelo (`formato/BLENDER.md` § 3: `herramientas/modelos.py buscar/ver/bajar/nodos`) y su
    `modelo.json`. Si no hay ningún modelo descargable de ese tanque con licencia válida, o falta el token de Sketchfab,
    para y apúntalo en `ESTADO.md`: sin el tanque no hay vídeo.
  - Puerta 4: además del plan, `V/blender/modelo.json` (el tanque: § 7 de `formato/BLENDER.md`; el `.glb` en
    `V/blender/`) y `V/blender/planos.json` (una ficha por plano de la máquina). **El primero es siempre la presentación**
    (`tipo: marcha`, `camara: presentacion`, `llega: [entra, para]`, con «entra» = final de la pregunta + 2,5 s; un
    soldadito presentador que saluda, piensa en la pausa y se aparta al llegar el tanque; la infografía `pregunta` (el «?» grande con su cuenta atrás) en la pausa).
    Los soldaditos son la cara del canal: en casi todos los planos, haciendo algo (`acciones`, BLENDER.md § 8). El `mundo` (`bosque`, `desierto`, `nieve`, `agua`) es el de donde sirvió el tanque.
    Después, de la mitad a dos tercios del vídeo en Blender: `avance`, `oruga`, `disparo` (si el guion habla del cañón),
    `rayosx` con la tripulación (cuántos eran y dónde iba cada uno) y `soldados` que presentan cada rasgo con una
    `grafica` (el peso contra otros tanques, el calibre) o señalan la pieza de la que habla la voz; los tiempos,
    atados a las palabras (`'p12'`). Los planos del motor quedan para lo que no es el tanque (mapas, diagramas, cifras,
    comparaciones); los clips tapan el motor mientras suenan y llevan su propia infografía (`hud`, con las anclas del tanque).
  - Puerta 5 (manda sobre la regla de 12 planos de 4 s: aquí valen de 7 a 12 planos de Blender de 2 a 6 s): `python blender/clips.py V --fotos` y mira `V/blender/fotos/*.png` (¿se reconoce el tanque?, ¿el camino de la presentación está vacío al principio y el tanque se para en el centro?, ¿se ve lo que dice la frase?, ¿ningún símbolo de odio?); corrige las fichas y repite solo
    las malas (`--solo p03,p05`). Luego `python blender/clips.py V --maquinas 3` (unos 15 min por máquina y 10 s de
    vídeo) y `python herramientas/manos.py render V`: si todo el vídeo son clips, no hace falta montar nada más en el motor.
  - Puerta 6: un efecto en cada disparo (cañonazo y eco), motor y cadenas mientras el tanque rueda, el motor que se acerca y la
    entrada del tanque en la presentación (un golpe grave) y un zumbido del escáner en los rayos X.
- **Puertas 7 y 8**: los críticos miden con `COMO-FUNCIONA.md` (díselo en su encargo). La descripción sigue el § 8 de esa
  biblia: títulos en inglés, el mecanismo en tres o cuatro frases, una pregunta, los matices, las fuentes y la línea
  «3D animated recreation. Not real footage. Synthetic narration.», y debajo los créditos.

## Si el formato es «que-pasaria»

Todo lo de «como-funciona» de arriba (modo realista, modelos, mundos de día, límites del § 7, críticos, descripción), con estos
cambios, que mandan (`formato/QUE-PASARIA.md`):

- **Puerta 1**: los cuatro requisitos de su § 3.1 y la `forma` (`apuro`, `escalera` o `apuesta`). `investigacion.md` lleva **la cuenta
  entera** de cada cifra (fórmula, datos, resultado, fuente de cada dato) y qué número va a estar en pantalla, de cuánto a cuánto.
- **Puerta 2**: la tabla de su § 3.3, **con su conclusión entera** (alivio, la idea en una frase, el dato de verdad). **De 75 a 95 palabras**, de corrido (su § 3.4: nada de telegrama), y de 3 a 5 marcas `[pausa X]` (no cuentan como palabras).
- **Puerta 2 bis**: entre los arranques, al menos uno con el número `vivo` desde el fotograma 0 y otro sin él; y, en el `apuro`, al
  menos uno desde tus ojos (`manos_yo`) y otro desde el corte lateral.
- **Puerta 3**: `voz.py V --idioma en --pps 2.9 --pausa-max 0.3`. **No pasa si** no dura entre 30 y 40 s; el ritmo medio puede bajar
  hasta 2 palabras por segundo.
- **Puerta 4**: en `planos.md`, dos columnas más: **el número** (cuánto vale al entrar y al salir del plano) y **quién mira** (corte, ojos,
  fuera). De 12 a 18 planos. Las pausas son planos: di qué pasa en cada una.
- **Puerta 5**: el § 18 de `motor/API.md` (`vivo`, `opciones`, `manos_yo` y las acciones nuevas de `soldado`).

## Cómo se trabaja aquí

- **Ocho puertas, en orden.** Cada una deja algo en `V` y no se pasa a la siguiente hasta que lo suyo se cumple. Si una
  puerta no se puede pasar, se vuelve a la anterior y se cambia lo que haga falta (el guion, casi siempre).
- **`V/ESTADO.md` al día**: al pasar cada puerta, apunta en él qué está hecho, qué has decidido y por qué, lo gastado y lo que
  toca ahora. Si la sesión se corta, otra sigue desde ahí. Corto: una lista, no un diario.
- **Tú diriges; lo que se puede repartir, se reparte.** La historia, el guion, el plan de planos y la última mirada son
  tuyos y de nadie más: si los deciden varios, el vídeo pierde el hilo. Lo demás (buscar historias, levantar platós, montar
  actos, poner el sonido, criticar) lo hacen subagentes **a la vez**, lanzados en un solo mensaje. Tienes cinco de la casa
  (`verificador`, `constructor-plato`, `montador-acto`, `sonidista`, `critico`) y los de uso general. A cada uno, su encargo
  completo (no ve lo que tú has leído): qué vídeo, qué fichero, qué tiene que dejar y dónde. Lo que te devuelven lo
  compruebas tú antes de usarlo.
- **Todo en primer plano, y no se acaba el turno «a la espera».** Aquí no hay nadie que te despierte. Los subagentes se
  lanzan con `run_in_background: false`: varios en el mismo mensaje corren a la vez y vuelven todos antes de que sigas. Las
  órdenes largas (un render), en primer plano y con `timeout` de sobra (hasta 50 minutos). Cuando dejas de llamar
  herramientas la sesión se cierra y lo que quedara en marcha se pierde: tu turno acaba cuando tu última puerta está pasada.
- **Mira lo que haces.** Una foto que no has abierto no cuenta, y un vídeo se mira en su hoja de contactos entera. Casi todos
  los fallos de un short se ven en dos segundos y no se ven en el código.
- **Lo que cuesta**: cada llamada a la voz gasta crédito (como mucho cuatro por vídeo: si el guion cambia mucho, se cambia
  antes de locutar) y cada render alquila una máquina unos minutos (céntimos; como mucho dos previas, un render final y uno
  de repuesto). Las fotos no cuestan dinero: úsalas. Pero **sin tarjeta (una VPS) cuestan tiempo**: cada tanda arranca un
  navegador y pinta con el procesador, y las tandas hacen cola de una en una. Pide en **una sola tanda** todo lo que
  quieras mirar (`--at a,b,c,…`, `--planos`), no una tanda por duda; `--entero` y las ráfagas a muchos fps, solo si hace falta.
- **El cupo es lo caro** (medido el 19-11-2026: un vídeo se llevó un tercio del cupo semanal de la cuenta, y casi todo
  se fue en subagentes de 55 turnos con 200.000 tokens a cuestas). Cada turno vuelve a leer todo lo que llevas en el
  contexto, así que: **pocas vueltas y llenas** (varias lecturas, fotos y órdenes en un mismo mensaje, no una por turno);
  **hojas, no fotos sueltas** (`fotos.py --de a --a b --fps 4 --hoja` es una sola imagen con todo el tramo; la foto suelta
  a tamaño completo, solo para una duda concreta); **`motor/API.md` no se lee entero dos veces** (búscalo con Grep); lo que
  acabas de escribir no se relee; y un subagente solo cuando el trabajo es grande y de verdad se puede hacer a la vez: uno
  nuevo empieza de cero y vuelve a leerlo todo.
- **No escribes fuera de `V`.** `V/escena/motor/` es tu copia del motor: si tiene un fallo que te impide seguir, lo arreglas
  ahí y lo apuntas en tu informe con el fichero y el cambio, para que pase al motor de todos.
- Aquí el intérprete es `python`. Lo que necesites de usar y tirar (una página bajada, un cálculo), en `V/tmp/`, no en `/tmp`.
- **Una orden que se queda esperando no vuelve sola**: sigue parada hasta su límite (diez minutos o más) y el vídeo con
  ella. Nunca `cat > fichero` sin su `<<'EOF'` (para crear o vaciar uno, `: > fichero`). Nunca `while pgrep -f …` para
  esperar a algo que lanzaste en esa misma orden (la orden se encuentra a sí misma y no acaba nunca): lo que va por detrás
  con `&` se espera con `wait`, o se lanza en primer plano.

## Puerta 1 · La historia (deja `V/investigacion.md`)

Según lo que traiga el encargo:

- **Una idea**: búscala (búsqueda web) hasta saber qué pasó de verdad.
- **Una fuente** (`fuente_url` o `fuente_fichero`): léela entera. Si la dirección no se deja leer, busca el mismo contenido
  por otro lado. Si es un vídeo, no se descarga: se trabaja con lo que haya escrito sobre él y, si no hay nada, con su tema.
- **Solo un nicho**: propón al menos **cinco** historias distintas (lanza dos o tres subagentes a buscarlas a la vez, cada uno
  por un lado del nicho), puntúa cada una con los cuatro requisitos del § 3.1 de la biblia y quédate con la mejor. Las
  descartadas, en una línea cada una, también se apuntan. **Que no esté ya muy vista**: `python herramientas/competencia.py "la idea en una
  frase" --idioma <el del encargo>`; si dice que ya la cuentan cinco shorts virales o más, la siguiente. Con una idea dada no se cambia: solo se apunta.

**En «¿Sobrevivirías?» (`formato/SOBREVIVIRIAS.md`) la historia es inventada**: en vez de fuentes, `investigacion.md` lleva las reglas del mundo y la ficha del monstruo, y se
pasa la prueba del parecido antes de montar nada. No se toma nada de una obra que exista.

Con la historia elegida, comprueba el hecho central, el mecanismo y cada cifra en **dos fuentes independientes** y escribe
`V/investigacion.md`: la historia en cinco líneas; los cuatro requisitos, uno por uno (el acto absurdo, quién se ríe, el
mecanismo y su comparación cotidiana, el remate); lo comprobado con sus enlaces; y lo que es leyenda o no está claro.

**No pasa si**: falta alguno de los cuatro requisitos (se busca otra historia, aunque la idea viniera dada: se cuenta desde
otro lado o se cambia, y se dice en el informe), o el hecho central tiene una sola fuente.

## Puerta 2 · El guion (deja `V/guion.txt` y `V/guion.md`)

**La parada para que comenten**, solo en `que-pasaria` (y sus nichos); las historias van de corrido. **En todos los formatos**, con `"bucle": true`, la última frase se termina con la primera
(`formato/COMENTARIOS.md`, que en esto manda sobre la biblia).

1. Si existe `formato/referencias/` (material de estudio propio; no viene en el repositorio), mira `ganchos.md` y dos o tres
   guiones enteros de `transcripciones.md` para tener el ritmo en el oído. No se copia ninguna frase. Si no existe, la
   tabla de ganchos de la biblia (§ 3.2) basta.
2. **El gancho sale del motor** (`formato/GANCHOS.md`): `python herramientas/ganchos.py escribe V` (timeout 900000), con `investigacion.md` ya
   hecha. Deja `V/ganchos.json` con tres elegidos de ideas distintas, su primer fotograma y los demás detrás. Elige uno de los
   tres (menos de 10 puntos entre dos es un empate: gana el que mejor se ve sin sonido) y ajústalo a la biblia. Si ninguno
   vale, escribe otros y compáralos con `python herramientas/ganchos.py nota "…" "…"`. **En las historias en español el gancho es uno calcado de
   los que ya ganaron** (la tabla de `GANCHOS.md`): apunta en `guion.md` cuál se ha calcado. Y el primer fotograma enseña ese acto, a medias y de cerca. Si contesta que no hay cupo, a mano, como siempre.
3. Escribe el guion con la tabla del § 3.3 de la biblia, en el idioma del encargo y con sus reglas (§ 3.6): escrito de
   primeras en ese idioma, no traducido.
4. `V/guion.txt`: **solo lo que dice la voz, una frase por línea**, sin acotaciones ni títulos. Las cifras, en letra («doce
   metros», «thirty-nine feet»), para que la voz no las lea a su manera.
5. `V/guion.md`: los tres ganchos del motor y por qué ganó uno, el guion con su tramo al lado de cada frase (gancho, situación, burla,
   escalada, pregunta, mecanismo, remate) y la cuenta de palabras (`wc -w V/guion.txt`: se cuenta con la orden, no a ojo).
6. Llama al **`verificador`** con el nombre del vídeo y aplica sus correcciones (`V/verificacion.md`).

**No pasa si**: tiene menos de 110 o más de 140 palabras (en español de Latinoamérica, de 100 a 132); la primera frase no
se entiende sola o no es un hecho paradójico; falta la burla en boca de un personaje, la pregunta, el mecanismo con su
comparación o el remate; la última frase no es el remate; o el verificador dice «no se sostiene».

## Puerta 2 bis · Los arranques (solo si `V/encargo.json` trae `arranques`; deja `V/arranques/` y `V/arranques.json`)

Lo que decide si un vídeo sale de sus primeras 1.200 visitas es cuánta gente no lo desliza en los dos primeros segundos, y
eso se prueba **antes** de gastar en el resto. Con el guion ya verificado:

1. **Piensa tantos arranques como diga el encargo, distintos de verdad**: otra primera frase **y** otra primera imagen (otro
   momento de la historia, otro sujeto, otra acción), no la misma con otro encuadre. En cada uno: alguien o algo que se
   reconoce de un vistazo (una persona, un animal, una máquina entera o un objeto corriente) **haciendo** lo imposible, ya
   empezado en el fotograma 0. Una pieza suelta que nadie sabe qué es no vale por muy cerca que esté (la arandela del
   Spitfire: 59,8 %), ni la cosa quieta o lejos (el cohete: 56 %), ni gente de espaldas (el Tiger: 46 %).
   **Lo raro, a dos tamaños**: del arranque que gane, prueba también una versión más cerca (lo raro a un tercio del cuadro o más) y
   quédate con la de más nota. Más cerca no siempre es mejor: a la bomba que bota el barril al 40 % del ancho le dio 58,7, al 33 %
   61,7 y al 26 % 64 (se entiende porque se ve de dónde cae). Y su acción, siempre por encima de la franja del subtítulo.
   **Al menos uno va sin rótulo ni infografía** en esos dos segundos: el jurado dice una y otra vez que las etiquetas «suenan
   a lección», aunque la biblia de `como-funciona` las pida en el primer fotograma. Aquí manda la prueba.
2. **Monta cada uno como una miniescena** en `V/arranques/a1/`, `a2/`…: una copia de `V/escena/` con un solo plató (lo justo
   para esos dos segundos), un solo plano, `data-duration` 2,5 y un `palabras.json` con las palabras de su primera frase a
   tres por segundo desde 0. Calidad de verdad, no un boceto: lo que gane se queda en el vídeo. Lo que sirva a varios
   (un modelo, un plató) se hace una vez y se copia. Las fotos, a la vez:
   `python herramientas/fotos.py V/arranques/a1 --at 0,0.5,1,1.8 --nombre a1` (y míralas antes de puntuarlas).
3. **La prueba del dedo**: `python herramientas/deslizar.py puntua V/arranques/a1 V/arranques/a2 …`. El jurado no sabe nada
   del vídeo: si lo que cree que ve no es lo que querías enseñar, el arranque no se entiende. No le expliques nada.
4. **Gana el de más nota, si gana por 10 puntos o más.** Con menos es un empate (la prueba acierta seis de cada diez: lo medido, en la
   ayuda de `deslizar.py`) y decides tú, por este orden: el que el jurado **describe bien** en `ve`, el que ya está pasando algo en el
   fotograma 0 y el que tiene a alguien haciendo algo. Si ninguno llega a 55, lee qué vio y por qué se iba, y haz otra ronda de tantos otros (contando
   con lo que ha dicho). **Dos rondas como mucho**: después se sigue con el mejor que haya, y se dice en el informe.
5. `V/arranques.json`: `[{ronda, arranque, frase, imagen, nota, ve, por, gana}]`, todos. Y el guion se queda con la frase que
   ganó: se cambia la primera línea de `guion.txt` (y la segunda, si ya no encaja) y se vuelve a comprobar lo que afirma.
6. En la puerta 4, el plano 1 es el que ganó, tal cual: su plató, su cámara y su acción se copian a `V/escena/`. En la puerta
   7, `deslizar.py puntua V/renders/previa.mp4`: si baja más de 10 puntos de lo que sacó, algo se perdió por el camino, y se
   arregla antes del render final.

**No pasa si**: hay menos arranques de los pedidos, alguno no se ha mirado, falta `arranques.json` o el guion no empieza con la frase que ganó.

## Puerta 3 · La voz (deja `V/voz/voz.wav` y `V/voz/palabras.json`)

```bash
python herramientas/voz.py V --idioma <el del encargo>        # la voz de la casa de ese acento (o --voz <nombre>: voz.py voces;
                                                             # fuera de es-ES, es-MX y en: python herramientas/idiomas.py voces <acento>)
```

Dice cuántas palabras, a qué ritmo y cuánto dura. `V/voz/palabras.json` es la marca de tiempo de cada palabra
(`[{i, texto, ini, fin}]`): **todo lo demás se sincroniza con el índice `i` de la palabra**, no con segundos escritos a mano.

- Lee `palabras.json` de arriba abajo: si una cifra o un nombre salió partido o raro, corrige el guion (escríbelo como
  suena) y vuelve a locutar.
- **El vídeo nunca pasa de su tope** (`duracion_max` en `V/encargo.json`: 40 s; los encargos de antes del 26-12-2026 pueden traer 59,5). `voz.py` lo hace cumplir: si la
  voz se pasa por poco, la acelera lo justo sin cambiar el tono y lo dice; si se pasa más, **sale con error, no escribe
  `voz.wav` ni `palabras.json`**, y dice cuántas palabras quitar: se quitan del guion (una frase de la escalada, casi
  siempre) y se locuta otra vez. Si dura menos de 30 s, se añade una frase. No se toca la velocidad a mano.
- Si la herramienta tuvo que apretar más de x1,2 (lo dice), la voz va a sonar atropellada: quita una frase o prueba otra voz
  de la casa.
- Volver a apretar (`--pps`, `--pausa-max`) no gasta crédito y **cambia todos los segundos, pero no los índices**; cambiar
  una letra de `guion.txt` vuelve a llamar a la voz. Por eso nada se ata a segundos escritos a mano.

**No pasa si**: la duración no está entre 30 y 40 s (o pasa del tope de su encargo), o el ritmo queda por debajo de 3,5 palabras por segundo.

## Puerta 4 · El plan de planos (deja `V/planos.md`)

Con `motor/API.md` leído (sobre todo sus listas del § 14 y el catálogo del kit: lo que ya existe sale gratis). Una tabla,
**una fila por plano**, que cubre todas las palabras del guion sin huecos:

| Plano | Palabras (de `i` a `i`) | Segundos | Lo que dice | Plató y luz | Lo que se ve (literal) | Personajes y su cara | Cámara y transición | Efecto en pantalla | Sonido |

Reglas (biblia § 5):

- **De 10 a 16 planos**, de 1,5 a 4,5 s cada uno; ninguno de más de 5 s. El gancho, de 2 a 4 s, y su primer fotograma ya
  enseña el acto absurdo (no un plano general vacío).
- **De 3 a 5 platós**; se vuelve a un plató cuando la historia vuelve a ese sitio. Al menos **dos cambios de luz** con sentido.
- Cada plano enseña **lo que dice su frase**, con el objeto del chiste en el centro. Si una frase no se puede dibujar, se
  cambia la frase.
- En cada plano se mueve algo, y la cara de quien sale dice lo que siente. Quién habla cuando hay una frase de personaje.
- Cómo se pasa de un plano al siguiente (corte, seguir un objeto, barrido, fundido, destello) y dónde va cada efecto de
  sonido (en qué palabra).
- Deja libre la franja de los subtítulos (del 62 al 78 % de la altura): ninguna cara ni objeto clave ahí.
- Lo que pidas al motor, con sus nombres (expresiones, poses, piezas del kit, efectos, encuadres). Lo que no tenga, se
  marca como pieza nueva: cuantas menos, mejor, y solo las que la historia necesita para entenderse.

Al final de `planos.md`:

- **Los platós**: cada uno con qué sitio es, su luz, sus piezas (del kit, por su nombre, y las nuevas), **sus marcas con
  nombre** (dónde actúa cada personaje, dónde está cada objeto de la historia), los `id` de lo que la historia mueve, qué
  planos lo usan y desde dónde se mira en cada uno.
- **El reparto**: cada personaje con su nombre de una palabra, su color, su sombrero y lo que lo distingue; el
  protagonista, un color que no lleve nadie más ni domine ningún plató.
- **Los actos**: los planos, repartidos en **cuatro o cinco bloques seguidos** de tamaño parecido (el gancho y la situación;
  la burla; la escalada; el mecanismo; el remate), cada uno con su nombre (`acto1`…) y sus números de plano.

**No pasa si**: hay menos de 10 planos, alguna palabra sin plano, un tramo de más de 5 s sin cambio de imagen o un solo ánimo
de luz en todo el vídeo.

**Con `"detalle": true` en el encargo**: `formato/DETALLE.md` manda sobre lo de arriba en lo que se ve (sus cinco capas, los
materiales, el movimiento), la hoja de detalle va en `planos.md`, los platós se hacen con `motor/API.md` § 16, y entre las
críticas y el render final va su vuelta de pulido (`V/pulido.json`). La animación, el sonido y la información, §§ 7, 8 y 9 de
`DETALLE.md`; el `sonidista` entra **después** de los actos (5.3), no a la vez que los platós: necesita saber qué se mueve y cuándo.

## Puerta 5 · La escena (deja `V/escena/` montada, con sus fotos)

**En todos los formatos, nada se mete dentro de nada** (`formato/DETALLE.md` § 7 bis; lo notó el dueño: la culata dentro del hombro, cajas dentro de papeles): cada contacto se
mira de cerca y de lado antes de la previa.

La escena es un proyecto del motor (`motor/API.md`, arriba, dice qué es cada fichero). Se monta en cuatro tiempos, y en el
segundo y el tercero trabajan varios subagentes a la vez.

**5.1 · Lo tuyo, antes de repartir** (unos minutos):

- Si el plan se escribió sin `motor/API.md` delante, repásalo ahora con ella: cambia cada cosa que pide por el nombre que
  tiene en el motor (piezas del kit, expresiones, poses, efectos, encuadres), y completa al final lo que le falte (las marcas
  de cada plató, el reparto con sus nombres, los actos).
- En `V/escena/index.html`, `data-duration` = el `fin` de la última palabra más 0,1 s (la duración la manda ese atributo).
- `V/escena/reparto.js`: `export default { protagonista: {…}, … };` con el reparto del plan.
- `V/escena/historia.js`: importa el reparto, los platós (`./platos/<nombre>.js`) y los actos (`./actos/acto1.js`…), y llama
  a `crearCorto({ duracion, palabras: './palabras.json', platos, reparto, planos: [...acto1, ...acto2, …] })`.
- Para que la escena cargue desde ya, deja cada plató y cada acto como un fichero mínimo que funciona (un plató con su luz
  y su suelo; un acto con un solo plano que empieza en su primera palabra) y borra el ejemplo de la plantilla.
  `python herramientas/fotos.py V --at 1` tiene que dar una foto, no una pantalla negra.

**5.2 · Los platós y el sonido, a la vez** (un solo mensaje con todos los subagentes):

- Un **`constructor-plato`** por plató: el vídeo, el nombre del plató, y su ficha entera copiada del plan (el sitio, la
  luz, las piezas, **las marcas con sus nombres**, los `id`, los planos que lo usan y sus cámaras, y qué personajes actúan
  en él). Deja `V/escena/platos/<nombre>.js` y sus piezas en `V/escena/piezas/`.
- El **`sonidista`**, con el nombre del vídeo: hace entera la puerta 6 mientras tanto.

**Lo que comparten varios platós lo escribes tú antes de lanzarlos** (una pieza que sale en tres sitios, como la Mona
Lisa de opus-atracos o el bichito de opus-inventos): `V/escena/piezas/<pieza>.js`, con su foto, y cada constructor la
recibe hecha y la usa sin registrarla otra vez. Y a cada constructor, que **ponga el nombre de su plató delante de las
piezas que registre** (`cuartel-techo`, `sorteo-bombo`): dos constructores a la vez que registran el mismo nombre tumban el
kit entero (pantalla roja).

Cuando vuelvan, **mira tú las fotos de cada plató** (`V/escena/fotos-banco/<plató>/`): un plató que no se reconoce de un
vistazo o que se ve vacío vuelve a su constructor con lo que falla, dicho en concreto. Apunta en `planos.md` las marcas y
los `id` que de verdad han quedado (si alguno cambió de nombre).

**5.3 · Los actos, a la vez** (un solo mensaje): un **`montador-acto`** por acto, con el vídeo, el nombre del acto y sus
números de plano. Cada uno deja `V/escena/actos/<acto>.js` y las fotos de sus planos.

**5.4 · Juntar y mirar** (tú):

```bash
python herramientas/fotos.py V --tiempos                  # cuántos planos hay y cuánto dura cada uno
python herramientas/fotos.py V --planos --nombre todos    # una foto a mitad de cada plano, y su hoja
python herramientas/fotos.py V --de 0 --a 3.5 --fps 8 --nombre gancho     # el gancho, casi fotograma a fotograma
python herramientas/fotos.py V --comprobar                # la puerta del motor: tiene que pasar
```

Mira la hoja de todos los planos y cada plano dudoso a tamaño completo, con la lista de abajo. Y lo que solo se ve con
todo junto: que el paso de un acto al siguiente no salte (un personaje que cambia de sitio o de ropa, una luz que no
toca), que el protagonista sea el mismo de principio a fin, que la luz cuente la historia. Lo pequeño lo corriges tú en el
fichero del acto; un acto entero que no funciona vuelve a su montador con lo que falla.

**Lo que se mira en una foto**:
- ¿Se entiende en un segundo qué pasa y dónde? ¿Está el objeto del chiste a la vista y se reconoce?
- Los personajes: de pie en el suelo (ni flotando ni hundidos), enteros, de tamaño parecido a lo que tienen al lado, mirando
  a lo que pasa, con la cara que toca; el protagonista se distingue.
- Nada importante en la franja de los subtítulos, ni pegado a un borde, ni tapado por algo en primer término.
- Color y luz: saturado, con contraste, la luz del momento de la historia. Nada gris, nada quemado, nada a oscuras.
- La tinta negra dibuja el mundo; ningún plano de color liso sin nada.
- El subtítulo se lee, dice la palabra que toca y no tapa una cara.

**No pasa si**: `--comprobar` falla, hay menos de 10 planos o alguno de más de 5 s, o queda algún plano que no pasa esa lista.

## Puerta 6 · El sonido (deja `V/sonido.json` y `V/audio/mezcla.wav`)

Lo hace el `sonidista` mientras se levantan los platós (5.2). Cuando vuelva, comprueba que hay música, entre 18 y 25
efectos, cada uno en una palabra en la que pasa algo que se ve, y que `python herramientas/mezcla.py V --solo-audio` no
avisa de nada. Si al montar los actos cambió dónde pasa algo, corrige su `palabra` en `V/sonido.json` y vuelve a mezclar.

**No pasa si**: no hay música, hay menos de 10 efectos, o la mezcla avisa de algo.

## Puerta 7 · La previa y la crítica (deja `V/renders/previa.mp4` y `V/critica-*.json`)

```bash
python herramientas/manos.py render V --previa       # en una máquina alquilada: de 4 a 12 minutos. En primer plano, timeout 2400000
python herramientas/mezcla.py V --render V/renders/previa.mp4       # deja V/renders/<nombre>.mp4 con su sonido
python herramientas/hoja.py V/renders/<nombre>.mp4 --fps 2 -o V/renders/hojas
```

1. Mira **todas** las hojas de la previa (cada fila, 4 s) con la lista de la puerta 5, y ahora además el ritmo: ¿cambia la
   imagen casi cada segundo?, ¿algún tramo se queda quieto?, ¿la luz acompaña a la historia?
2. **Tres críticos a la vez** (un solo mensaje), cada uno con el nombre del vídeo, el fichero (`renders/<nombre>.mp4`), su
   enfoque y la vuelta (`vuelta 1`): `guion` (gancho, guion y ritmo), `imagen` (personajes, platós, luz, cámara y
   subtítulos) y `tecnico` (fallos, sincronía y sonido). Cada uno deja `V/critica-<enfoque>.json` con su `vuelta`.
   **A la vez, el inspector de contactos**, a ciegas (timeout 600000): `python herramientas/contactos.py V/renders/<nombre>.mp4 --json
   V/contactos.json`. Busca solo cuerpos y cosas que se meten unos en otros, que es lo que el dueño ya ha tenido que señalar dos veces.
   Cada `FALLO` se corrige en la postura o en la geometría (no tapándolo con la cámara), por delante de cualquier retoque.
3. Junta sus cambios en una sola lista, de lo que más espectadores salva a lo que menos, sin repetidos, y **aplícalos tú**,
   acto por acto: son retoques (un encuadre, un tiempo, una expresión, un efecto de sonido) sobre ficheros que ya existen,
   y un subagente por acto cuesta diez veces más que hacerlos tú. Los de sonido van a `V/sonido.json` y se vuelve a pasar
   `mezcla.py --solo-audio`. Cada acto tocado se comprueba con **una hoja** de su tramo, no foto a foto. Un `montador-acto`
   solo si un acto hay que rehacerlo entero. Si un cambio es un error (pide lo que el motor no hace o va contra la biblia),
   no lo hagas y di por qué en el informe; no discutas lo demás. Las cámaras que propone un crítico son orientativas (no
   las ha fotografiado): el encuadre lo decides tú con la hoja delante.
4. **Otra previa y otra crítica solo si algún veredicto era `rehacer`**, y entonces solo el crítico que lo dio, con
   `vuelta 2`. Antes de lanzarlo, aparta lo de la primera vuelta: `mkdir -p V/renders/previa1 && mv V/critica-*.json
   V/renders/previa.mp4 V/renders/previa1/` (y su hoja), y apúntalo en `ESTADO.md`. Así nadie toma una crítica vieja por
   nueva si la sesión se corta a medias. Con todo en
   `mejorar`, lo corregido lo compruebas tú en las hojas y se va al render final: una segunda vuelta de tres críticos
   costó tanto como montar medio vídeo y devolvió otra lista de retoques. **Dos vueltas como mucho, en cualquier caso.**

**No pasa si**: el render falla (lee el final de `V/renders/manos-previa/manos.log`: si es de la escena, se corrige; si es
de la máquina, se pide otra vez, una vez), o la última crítica de algún enfoque sigue en `rehacer`, o el **máster final** no sale limpio de
`contactos.py` (se pasa otra vez sobre él; con `--de` y `--a` basta el tramo de lo corregido). Lo que se deje por ser un falso positivo se
explica en el `INFORME.md` con su segundo.

## Puerta 8 · El máster (deja `V/renders/<nombre>.mp4`, `V/renders/descripcion.txt` y `V/INFORME.md`)

```bash
python herramientas/manos.py render V                # el render final (primer plano, timeout 2400000)
python herramientas/mezcla.py V                      # la mezcla y el máster, y los créditos en renders/descripcion.txt
python herramientas/hoja.py qa V/renders/<nombre>.mp4     # el control de calidad: tiene que pasar
python herramientas/hoja.py V/renders/<nombre>.mp4 --fps 2 -o V/renders/hojas
python herramientas/manos.py limpiar                 # ninguna máquina se queda viva
```

**Los shorts no llevan portada** (`formato/PORTADA.md`): el primer fotograma es el del máster, y tiene que enganchar él solo, ya en
movimiento y con el peligro a la vista. Solo los vídeos largos en horizontal llevan miniatura: su encargo, en `V/renders/portada.txt`.

Mira las hojas del máster una última vez. Completa `V/renders/descripcion.txt`: arriba, tres títulos posibles (menos de 60
caracteres, sin cebo falso) y una descripción de dos líneas en el idioma del vídeo; debajo, los créditos que puso la mezcla.

**`V/INFORME.md`**, lo único que leerá quien lo encargó, además del vídeo:
- La historia y el gancho elegidos, y por qué. Las fuentes.
- Las medidas: palabras, duración, planos, platós, cambios de luz, efectos de sonido.
- Lo gastado: llamadas a la voz y caracteres; `python herramientas/manos.py gasto --dias 1` (lo de este vídeo); y el tiempo
  que llevó cada puerta.
- Las críticas: sus veredictos, lo que cambiaste y lo que no (y por qué).
- **Lo que falló y cómo lo resolviste**, con el detalle que le ahorre el tropiezo al siguiente: qué pediste al motor que no
  sabía hacer, qué tuviste que arreglar en tu copia (fichero y cambio), qué herramienta dio un error o tardó de más, qué
  subagente volvió con algo que no valía, qué parte de esta skill, de la biblia o de `motor/API.md` no estaba clara o
  estaba equivocada.
- Lo que, mirándolo ahora, sigue sin estar al nivel de la referencia.

## Si algo falla

- **Una herramienta da un error**: léelo entero, casi siempre dice qué hacer. Si es de la red o de la máquina alquilada,
  una vez más enseguida; si falla igual, se apunta y se sigue por otro lado. Nunca una espera larga a que se arregle solo.
- **La pantalla sale negra**: un fichero de la escena no carga; `fotos.py` dice cuál. **Roja**: el motor dice qué le falta.
- **El motor no sabe hacer algo**: primero, otra forma de enseñar lo mismo con lo que hay; si no, una pieza nueva escrita
  con las ayudas del kit (`motor/API.md` § 12); en último caso, se cambia el plano.
- **No llegas al final** (el cupo, el tiempo): deja `ESTADO.md` exacto y `INFORME.md` con lo hecho y lo que falta.
- **Retomas una sesión que se cortó desde fuera**: lo primero, `python herramientas/manos.py limpiar`. Una máquina que
  alquiló la sesión cortada puede seguir viva y cobrando (pasó en opus-deportes), y `limpiar` deja en paz las que otro
  vídeo esté usando. Luego, `ESTADO.md` contra los ficheros: puede ir por detrás (mira la `vuelta` de cada
  `critica-*.json` y las fechas de los renders).
