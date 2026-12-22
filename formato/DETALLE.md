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
5. **El aire**: `ambiente` (nieve, polvo, polen, ceniza) y, cuando toca, humo, vaho y vapor.

## 2. Los materiales

- La máquina lleva `desgaste` (0,6-0,9) y, si hace el tiempo que dice la historia, `manto` (nieve, polvo). **El manto cuenta
  la historia**: el tanque helado va con `manto: 1` y el que está caliente con `manto: 0`.
- Lo que construyas tú: cantos partidos en piezas, no cajas lisas: tornillos, remaches, juntas, asas, chapas superpuestas,
  tubos con abrazaderas. **Ninguna superficie de más de un metro sin nada encima.** Dos o tres tonos del mismo color.
- El interior (cortes, rayos X, mecanismos) es lo que más se mira: cada pieza con su grosor, su brillo y su color propio;
  detrás, no un fondo azul vacío sino el resto de la máquina en penumbra o el taller.

## 3. El movimiento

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
