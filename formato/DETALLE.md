# El detalle alto

Lo pidió el dueño el 22-12-2026: «escenas más llenas, mejores materiales, más movimiento… pero con el estilo de dibujo». Vale
para los vídeos cuyo `encargo.json` trae `"detalle": true`. **No cambia el estilo** (el mundo sigue siendo de dibujo, § 5 de
la biblia: nada de fotos, escaneos ni Blender): cambia cuánto hay que mirar. El defecto que arregla: la máquina salía
bien y el mundo de alrededor, vacío (suelo liso, cuatro árboles de bola, un fondo azul).

Se enciende con `crearCorto({ estilo: 'realista', detalle: true, … })`; lo que trae, con sus opciones, en `motor/API.md` § 16.

## 1. Las cinco capas (todas, en cada plató al aire libre)

1. **El suelo cuenta algo**: `suelo.relieve` con montículos, las **rodadas** de la máquina (salen de detrás de ella) y las
   **huellas** de quien ha andado por ahí. Nunca un plano liso.
2. **Lo cercano** (de 1 a 5 m de la cámara): matas, piedras, una caja, una rama; dos o tres cosas entran por las esquinas de
   abajo o de los lados del cuadro y dan profundidad. Nunca delante de lo que se explica ni en la franja del subtítulo.
3. **Lo medio** (5 a 25 m): el sitio, con vida: un campamento, un camión, cajas, bidones, una fogata, una valla, un muro.
   Tiene que decir **dónde y cuándo** estamos sin rótulo.
4. **Lo lejano**: una línea densa de árboles (de 60 a 120, de dos clases y tamaños), postes, una casa, lomas. Nunca se ve el
   horizonte pelado. Los `fondos` pintados, del color de la estación (nada de lomas verdes detrás de la nieve).
   En el mar, la pieza `oceano` con `suelo: false` (nunca la textura `agua`, que es plana): lo que flota sube y baja con `agua(x, z, t)`, y lo que
   cae abre `ondas` y una partícula `salpicadura`.
5. **El aire**: `ambiente` (nieve, polvo, polen, ceniza) y, cuando toca, humo, vaho y vapor.

## 2. Los materiales

- La máquina lleva `desgaste` (0,6-0,9) y, si hace el tiempo que dice la historia, `manto` (nieve, polvo). **El manto cuenta
  la historia**: el tanque helado va con `manto: 1` y el que está caliente con `manto: 0`.
- Lo que construyas tú: cantos partidos en piezas, no cajas lisas: tornillos, remaches, juntas, asas, chapas superpuestas,
  tubos con abrazaderas. **Ninguna superficie de más de un metro sin nada encima.** Dos o tres tonos del mismo color.
- El interior (cortes, rayos X, mecanismos) es lo que más se mira: cada pieza con su grosor, su brillo y su color propio;
  detrás, no un fondo azul vacío sino el resto de la máquina en penumbra o el taller.

## 3. El movimiento (cuánto; el cómo, en el § 7)

En cada plano se mueven **por lo menos tres cosas**, en tres profundidades distintas:
- **lo que se explica** (la pieza, el líquido, la máquina), con peso: arranca, se pasa un poco y se asienta; tiembla si hay un
  motor en marcha (1-2 mm, 12-18 Hz), y lo que cuelga se balancea;
- **alguien o algo en el plano medio**: soldaditos (`soldado`) que trabajan: uno martillea, otro carga cajas, otro se frota
  las manos. Con `fase` distinta. Nunca nadie de pie sin hacer nada, ni dos haciendo lo mismo;
- **el aire o el viento**: copos, hierba, humo, la lona.

Y cada cosa que pasa deja algo: la que arranca escupe humo, la que pisa levanta nieve o polvo, lo caliente echa vapor y
derrite, lo que golpea suelta chispas.

## 4. Lo que no se pierde por el camino

- **El centro manda.** El detalle rodea, no compite: la máquina es lo que más contraste y color tiene; lo de alrededor, un
  punto más apagado. Si en la foto a 270 px de ancho no se ve en medio segundo qué es lo importante, sobra algo.
- Alrededor de la máquina, `libre` (el suelo llano y sin matas) para que se vea entera y apoye.
- La gente de fondo no tapa ni distrae: dos o tres, a más de 5 m, salvo cuando son los que hacen la acción.
- Rótulos: los justos. En los dos primeros segundos, ninguno (la prueba del dedo dice que «suenan a lección»).

## 5. La hoja de detalle (puerta 4: en `planos.md`, una fila por plano)

| Plano | Cercano | Medio | Lejano | Aire | Las tres cosas que se mueven | Qué deja la acción |

**No pasa** una fila con un hueco (en el estudio o en un corte: «cercano» y «lejano» pueden ser partes de la propia máquina).

## 6. La vuelta de pulido (después de las críticas de la puerta 7 y antes del render final; una sola)

1. `python herramientas/fotos.py V --planos --nombre pulido` y mira cada plano a tamaño completo.
2. Pon a cada plano una nota de 0 a 10 por: se entiende, está lleno, materiales, movimiento, luz. Déjalo en `V/pulido.json`
   (`[{plano, notas: {…}, media, falta}]`).
3. **Rehaz los cinco de peor media** (no un retoque: otra composición, otra distancia, más capas, la pieza construida de
   nuevo si hace falta), y vuelve a puntuar. Si alguno sigue por debajo de 7, otra vez, y ya.
4. En el `INFORME.md`: la nota de antes y de después de cada uno, y **qué le faltó al motor** para quedar mejor.

## 7. La animación: que las cosas pesen

Lo pidió el dueño el 22-12-2026, y es lo que más se notaba: todo se deslizaba de A a B con la misma curva suave. Con `anima`
y `acciones` (`motor/API.md` § 17):

1. **Todo golpe cae en su palabra** (el momento del choque, no el del arranque) y lleva las cuatro partes: coge impulso
   (hacia atrás), va cada vez más deprisa, **choca**, rebota y se asienta. `con: 'golpe'` lo trae hecho.
2. **Cada cosa se mueve según lo que pesa**: lo ligero, rápido y con muelle (`muelle`); lo pesado tarda en arrancar y se pasa un
   poco (`pesado`); lo que cae, cae con gravedad y bota (`cae`). Nada con `suave` si pesa más de un kilo.
3. **Lo que va detrás, llega tarde**: la manguera ondea cuando la sueltan, la lona sigue al camión, las antenas oscilan, el
   macuto bota (`arrastra`, `retrasa`). Una fila de piezas se mueve en ola (0,04-0,06 s entre una y otra), no a la vez.
4. **El choque se nota en lo demás**: la chapa tiembla, salta nieve o polvo, la cámara da su sacudida, el de al lado parpadea.
5. **Una máquina en marcha nunca está quieta**: vibra (`con: 'tiembla'`), y su motor va por `motorEn`: tose, prende, se sube de
   vueltas y cae al ralentí. Helado (`duro: true`), se le ve sufrir en cada vuelta.
6. **Caras**: la gente mira caras. En cuanto un soldadito ocupa más de un tercio del cuadro, su cara cuenta lo que pasa y **cambia en el
   plano** (del esfuerzo a la sorpresa, del frío a la alegría) en la palabra que toca: `userData.cara('sorpresa')`, y los ojos miran a
   lo que importa (`userData.mira(x, y)`). El gancho y el remate llevan una cara. **La gente actúa, no posa**: antes de tirar de algo se agarra y se inclina; al soltarlo, da un paso; mira a lo que va a
   tocar antes de tocarlo. Una acción por plano, entera: empieza, llega y reacciona.
7. **Un plano que respira**: `mano: 0.6` en `crearCorto` (cámara en mano, casi no se nota) y, en los golpes grandes, la cámara
   llega un pelo tarde.
8. Se mira en ráfaga, no en fotos sueltas: `fotos.py V --de 4.2 --a 5.4 --fps 12` de **cada** acción importante. Si entre dos
   fotos seguidas siempre hay la misma distancia, se desliza: está mal.

### 7 bis. Nada atraviesa a nada (el dueño, 23-12-2026)

Lo vio en el de la Maxim: la culata del rifle **dentro** del hombro del niño, cajas metidas en papeles. Son cosas que no se miran al montar y que canta
en cuanto el plano se acerca. Dos cuerpos se **tocan** por la superficie; no se mezclan. Vale para todos los formatos, también los de personajes planos.

1. **Lo que se apoya, se apoya por fuera.** La culata queda **delante** del hombro (la cara de atrás de la culata, a 0-1 cm de la tela), la mejilla al lado de la madera, no
   dentro; la mano rodea el asa o la madera, no la cruza; el sombrero va encima del pelo; la mochila, detrás de la espalda. Se calcula con las medidas de las piezas (`THREE.Box3().setFromObject(pieza)`), no a ojo.
2. **Lo que está sobre algo, está encima**: el papel, a 0,5-1 cm de la mesa y sin que nada le salga por en medio; las cajas apiladas, con su base en la tapa de la de debajo, y
   entre dos cosas de una mesa, aire. Al llenar un plató (las cinco capas), cada cosa nueva se comprueba contra sus vecinas.
3. **También en movimiento**: lo que retrocede, se agacha, gira o se lanza se mira en el peor instante (el retroceso a tope, el brazo doblado del todo), no solo al empezar.
   Un brazo con la mano a menos de 0,35 m del pecho se mete en el cuerpo: se separa el codo o se aleja el objeto.
4. **Se comprueba, plano a plano, antes de la previa**: por cada contacto (mano y objeto, objeto y cuerpo, objeto y mesa, persona y máquina) una foto de cerca a tamaño completo y
   **desde el lado** (la del plano a veces lo tapa). En `planos.md`, columna `contactos`: qué toca a qué y «bien» o lo que se corrigió. Un contacto sin mirar no está hecho.
5. **Alguien que asoma por un roto, una ventana o una escotilla** (el tripulante del Wellington, 25-12-2026, parecía incrustado en la pared): el hueco es
   más ancho que sus hombros y **se ve aire alrededor**; lo de dentro queda dentro, y ni borde, ni retal, ni barra le pasan por delante del cuerpo.
6. Y al final lo mira otro, a ciegas: `python herramientas/contactos.py <vídeo>`.
7. Las únicas excepciones: lo que de verdad se hunde (pies en la nieve, un niño en las hojas) y lo que va dentro de otra cosa (la bala en la recámara).

## 8. El sonido: un sitio, no una lista de efectos

La primera versión: 22 efectos de una docena de ficheros (la misma agua, tres veces), nada debajo, y el «clac» con la música encima.

1. **La lista sale de la escena**: `node motor/herramientas/acciones.mjs V/escena` da, con su segundo exacto, todo lo que se
   mueve. El `sonidista` trabaja sobre ella cuando los actos ya están montados (se hace otra pasada si cambian). **Lo que se ve
   chocar, suena; lo que suena, se ve.** El tiempo, el de la acción (`t`), no el de la palabra más cercana.
2. **Siempre hay un sitio debajo**: `ambientes`, uno por plató, y cambia al cambiar de plató (viento y árboles; dentro del motor,
   sordo y con eco). Un motor en marcha es un ambiente que dura lo que se ve, no un efecto de un segundo.
3. **Los golpes que importan, en tres capas**: el toque (metal seco), el cuerpo (grave, corto) y la cola (la chapa que vibra, el
   eco). Los otros, uno solo y más flojos: si todo suena fuerte, nada suena fuerte.
4. **El silencio es el mejor efecto**: 0,4 s de `silencios` justo antes del clac (y, si lo pide, antes de lo peor). Uno o dos por vídeo.
5. **La música cuenta la historia** (`momentos`): baja mientras se explica, sube cuando va a pasar y suelta en el remate. Termina,
   no se corta.
6. **Cada cosa en su lado** (`pan`, de −0,7 a 0,7, y `[de, a]` si cruza el cuadro) y a su distancia (`filtro: 'lejos'`).
7. `"variar": true` y `"afinar": true` (cada efecto cae por su golpe y no por el principio del fichero, el silencio calla también
   las colas, la música se pone a su nivel y ninguna palabra queda tapada: ayuda de `mezcla.py`), y ningún fichero más de cuatro veces. De 28 a 45 sonidos en 35 s, contando las capas.
8. **El golpe que remata, con `"manda": true`** (la explosión, el clac): lo demás se aparta para que se oiga crecer.
9. La gente también suena: un gruñido de esfuerzo, unas botas en la nieve, un «brr». Sin palabras.

## 9. La información: que se aprenda algo que la voz no dice

Un rótulo que repite la voz («STUCK», «HOT IN») no informa. Lo que sí:

1. **Cada paso del mecanismo lleva su medida**, y se ve cambiar: temperatura (`termometro`), vueltas o presión (`medidor`), espeso
   o fluido (`barra`), veces (`contador`). Es lo que convierte «se calienta» en «de −25 a 60 °C». Las cifras salen de
   `investigacion.md`; si una es una estimación, se dice en la descripción, y si no hay fuente, se usa `barra` (sin número).
2. **Por dónde vamos**: `pasos` arriba con los tres o cuatro del mecanismo, desde que empieza (nunca antes del segundo 2,5).
3. **Lo que se compara, junto**: el que funciona y el que no, a la vez en el cuadro o con el mismo encuadre.
4. **Un dato que sorprenda** que no está en el guion, donde la voz deja un hueco: lo que pesa, lo que tardaba, cuántos había.
5. **Cuánto**: un instrumento y una etiqueta a la vez, como mucho (los `pasos` no cuentan); cada cosa en pantalla 1,5 s o más; en
   todo el vídeo, de 4 a 7 datos. Más texto no es más información: el KV-2 (52 s, el más cargado) fue el que menos se vio.
6. Un instrumento **se queda en su sitio** (con el mismo `titulo` en dos planos seguidos, el motor lo deja puesto en el corte) de un plano a otro mientras mida lo mismo: el ojo lo busca allí. Y se mueve con lo que pasa:
   si el motor tose, la aguja salta.
7. Los dos primeros segundos, limpios.
8. `node motor/herramientas/acciones.mjs V/escena` acaba diciendo qué rótulos no dan tiempo a leerse, cuáles repiten la voz y si hay demasiados
   (también sale en `fotos.py V --comprobar`). Los ⚠ se arreglan antes del render, no después de la crítica.

## 10. Lo que falló en los primeros (y no se repite)

Lo que vieron los tres críticos en el tanque helado, el primero hecho con detalle:

1. **Nada borroso delante de quien importa.** Una ráfaga de nieve entre la cámara y el soldado le dejó las piernas transparentes;
   el vapor del clac tapó la cara y el acople. Nieve, vapor y humo van **detrás** o a un lado de lo que se mira, y se apartan
   en el momento que importa.
2. **El plano que explica el giro es el que más se trabaja.** «Ese motor es también el calentador» se quedó en un motor que se ponía
   rojo: hay que ver qué lo calienta (los cilindros se encienden en ola) y que el calor **sale** (un pulso que se va por la manguera).
   Prueba: tapa el subtítulo y quita el sonido. ¿Se entiende?
   Para lo que circula (agua, aceite, aire, combustible), la pieza `manguera`: bandas que corren, tragos que viajan (`pulsos`) y
   un `frente` que la va calentando; `userData.punto(k)` da el sitio de cada punto.
3. **Cada flujo empieza y acaba en algo que se ve.** Unas mangueras que salen del cuadro hacia nadie no cuentan que un tanque
   ayuda a otro: los dos extremos, dentro.
4. **Lo que se mira, en el centro y sin tapar.** Una oruga negra llenaba el cuarto de abajo y una torreta el de arriba.
5. **El hielo, la nieve y las gotas nacen de algo.** Carámbanos sueltos en el aire o a medio cortar por una ventana de corte
   se ven a la primera: mira cada plano con hielo buscando justo eso.
6. **Un corte de máquina llega ya abierto**, o se abre con una pieza entera que se va. Un corte que avanza rozando la chapa
   parece un fallo de render.
7. **La recompensa, en grande y con su reacción**: el escape en primer término, la sacudida, el hielo que cae de golpe, y la gente
   después y cada uno a su manera (no los dos a la vez con los mismos brazos). Las caras cambian (`cara`).
8. **Un contador es uno**: LAP 1, LAP 2 y LAP 3 como tres rótulos parpadean; uno fijo en el que cambia el número se lee.
9. **El bucle encaja**: el último fotograma tiene la postura, el encuadre y las cosas del primero. Compáralos lado a lado.
10. **Una bocanada nace en un tubo**: el humo de un escape sale de su boca, comprobado en foto, y no de mitad del casco.
11. **Las manos tocan lo que hacen.** `soldado` lleva cada mano a un punto (`userData.agarra({ i, d, k })`) e inclina el cuerpo para llegar;
    `userData.accion('celebra')` cambia lo que hace en su palabra (celebra, empuja, tirita, saluda…), y cada uno, 0,15 o 0,2 s después que el otro.
12. **Lo que se prueba, se apaga**: al acabar los arranques, `python herramientas/manos.py guardia-fin <vídeo>` si no vas a hacer fotos
    en un rato. Las miniescenas de `V/arranques/` usan ya la máquina de guardia del vídeo: no alquilan una cada una.

## 11. La segunda pasada (`"pase": "vida"` en el encargo)

La imagen ya está hecha: se rehacen el movimiento (§ 7), el sonido (§ 8) y la información (§ 9), y se deja todo lo demás. Antes de
tocar, `V/vida.md`: plano por plano, qué se mueve ahora y cómo se va a mover, qué se oye y qué se aprende. Al acabar, en el
`INFORME.md`, lo mismo con lo que ha quedado, y qué le faltó al motor.

## 12. Lo que ya está hecho (se copia a `V/escena/piezas/` y se adapta)

| Qué | Dónde |
|---|---|
| Agua cortada tipo acuario, columna de agua, torrente, burbujas | `videos/this-bomb-skips-across-water/escena/piezas/agua.js` |
| Una presa que se rompe por sillares, laderas con bosque | la misma carpeta: `presa.js`, `valle.js` |
| Cadenas que azotan, tierra cortada con lo enterrado, hierba que se aparta | `videos/this-tank-whips-the-ground/escena/piezas/` (`crab.js`, `tierra.js`) |
| Nieve posada según la forma, losas que resbalan, motor V12 en corte | `videos/frozen-tank-full/escena/piezas/` (`panzer.js`, `base.js`, `motor12.js`) |
| Gente que reacciona: bufanda que llega tarde, respingo en cada golpe | la misma carpeta: `actua.js`, `gente.js` |

Y son el listón: antes de la puerta 4, mira sus hojas (`renders/hojas/`). Lo nuevo no puede quedar por debajo.
