# Los planos de Blender (formato «cómo funciona»)

Desde el 08-12-2026 los planos de la máquina del formato «cómo funciona» se hacen en **Blender**, renderizados con Cycles
en una máquina alquilada (una RTX 4090 de vast.ai). El motor de three.js se queda para la infografía, los rótulos y lo
que no es la máquina. Esto es la receta que salió de las pruebas con el Maus (08-12-2026); el código de partida está en
`blender/` y cada vídeo lleva su copia en `videos/<nombre>/blender/` (como el motor: lo que haya que mejorar de la copia
de `blender/`, al `INFORME.md`).

## 1. El estilo: un poco de dibujo

- **Ni foto ni juguete**: un render limpio con luz de día, colores algo apagados (nada de colores chillones para la
  Segunda Guerra Mundial) y modelos de **detalle medio, tipo videojuego**, no fotorrealistas. Lo decidió el dueño: los
  modelos de millones de polígonos «se ven completamente realistas» y no casan con el muñeco.
- **La tripulación es siempre nuestro soldadito** (`blender/personaje.py`): cabezón, casco grande, ojos redondos, sin
  insignias ni nación. Verde en la mascota, gris en la tripulación, de cristal esmerilado en los rayos X. Nada de
  maniquíes ni de personas realistas.
- Cielo con nubes (HDRI de Poly Haven), sol cálido algo lateral que dé en la cara que ve la cámara, AgX «Medium High
  Contrast». Nunca escenas oscuras.

## 2. Los planos que ya existen

| Plano | Escena | Qué es |
|---|---|---|
| `avance` | `blender/escenas/bosque.py` (`PLANO=avance`) | La máquina avanza por un camino embarrado entre abetos; cámara baja por delante y a un lado, que la acompaña y se abre. La torreta gira hacia la cámara y el cañón sube. |
| `oruga` | `blender/escenas/bosque.py` (`PLANO=oruga`) | Primer plano bajo de las ruedas y la cadena, de lado, con terrones de barro saltando. Para que se vea que las orugas ruedan (en el plano general el faldón las tapa casi enteras). |
| `rayosx` | `blender/escenas/rayosx.py` | Estudio azul gris claro. Una línea de escaneo recorre la máquina de delante atrás y la vuelve de cristal: se ven la tripulación de cristal, la recámara, la munición, el motor y los generadores. La cámara gira despacio. |
| hoja del muñeco | `blender/escenas/hoja_personaje.py` | Las poses y los acabados del soldadito, para revisarlo. |

Cada plano dura 5 s a 30 fps (vertical 1080×1920). Un vídeo de 45 s se monta con 6 a 10 de estos planos (cortados a
1,5-3 s) más los de infografía del motor.

## 3. Cómo se prepara una máquina nueva

1. **El modelo**: `.glb` de Sketchfab con licencia CC BY o CC0 (`python herramientas/modelos.py`), de detalle medio. Se
   apunta el crédito en la descripción. Va a `videos/<nombre>/blender/modelos/`.
2. **Las partes**: la escena clasifica las mallas por nombre (`que()` en la escena): `Turret` → torreta, `Gun` → cañón,
   `Hull` → casco, y los materiales de la cadena y de las ruedas. **Cada modelo nombra distinto**: se miran los nombres
   (`python herramientas/modelos.py nodos`) y se cambia `que()`. Con un modelo sin nombres hay que separar por posición.
3. **El tamaño real**: se lleva a metros y el morro a +X, apoyado en z = 0 (lo hace la escena).
4. **Pivotes**: la torreta gira sobre el centro de su caja (abajo); el cañón, sobre su extremo trasero. Se cuelgan
   (`cuelga()`) para que el cañón gire con la torreta.
5. **Ruedas**: la malla de las ruedas se separa por piezas sueltas y se quedan las que son ruedas (casi redondas y
   delgadas); cada una gira `distancia / radio` sobre su eje Y.
6. **La cadena: eslabones de verdad.** Deslizar la textura de la cadena del modelo no vale: el dueño la vio «sólida»,
   como si no se moviera. La cadena del modelo se esconde y se hace una nueva. De la caja de la cadena de cada lado sale
   un bucle (tramo de abajo, arco delantero, tramo de arriba y arco trasero, `en_bucle()`), y por él avanzan unos 90
   eslabones por lado. Cada uno es una malla compartida con teja, garra hacia fuera y diente guía hacia dentro, separados
   para que se vea el hueco. Llevan una clave lineal en cada fotograma; el tramo de abajo queda quieto respecto al suelo.
   En el Maus el faldón tapa casi toda la cadena: para enseñarla está el plano `oruga`, a ras de suelo.
7. **Pintura**: la textura del modelo solo da el detalle (su luminancia); el color es nuestro: camuflaje de tres tonos en
   bandas onduladas, suciedad en los rincones (AO), barro abajo, acero en las aristas gastadas y cruces de balcón en los
   costados. **El camuflaje de la torreta y del cañón usa sus propias coordenadas** (`piv_t`, `piv_c`); si no, el dibujo
   se queda quieto mientras la pieza gira y parece que resbala.
8. **Insignias**: las de su ejército (la cruz de balcón alemana vale); **nunca esvásticas ni símbolos de odio**.

## 4. El mundo del bosque

- Recursos CC0 de Poly Haven que baja `blender/descargar.py` en la máquina: abetos, abetos jóvenes, matas de hierba,
  piedras, troncos y ramas (modelos glTF 1k); texturas `muddy_tracks` (camino), `forest_ground_04` y `sparse_grass`.
- Se colocan como **instancias de colección** (baratísimas): 650 abetos en un anillo de 30 a 160 m, 13 000 matas junto al
  camino. **Nada alto entre la cámara y la máquina** (los abetos jóvenes y troncos no van a menos de 18 m del lado de la
  cámara).
- El camino: barro con **roderas** húmedas (oscuras, hundidas con un bump) y **charcos** que reflejan el cielo.
- Efectos sin simulación (todo con claves, para que salga igual en cada render): polvo de las cadenas (volúmenes),
  **humo del escape** que sube y se va hacia atrás, **terrones de barro** que saltan de la cadena en parábola.
- Neblina por profundidad en el compositor y un brillo suave (`FOG_GLOW`).

## 5. El estudio de rayos X

- Fondo y suelo azul gris claros (`#56657a` → `#8d9bb0`), cuatro luces de área (clave cálida, relleno frío, contraluz
  cian, cenital).
- El cristal es transparente + brillo de Fresnel + un borde cian que se ilumina; la línea de escaneo es una franja
  brillante que avanza con un vacío (`barrido`).
- Dentro: piezas sencillas en su sitio real (recámara que gira con la torreta, vainas de latón y proyectiles en los
  costados, motor y generadores atrás) y la tripulación (soldaditos de cristal). El modelo de juego no trae interior: hay
  que ponerlo; las medidas salen de la caja del casco y de la torreta.

## 6. El render

- `python blender/lanzar.py <escena> <fotos|video> [PLANO]` desde la raíz: alquila una RTX 4090 (filtro en el lanzador),
  sube la escena, `blender.sh` baja Blender 4.2 y el cielo, renderiza y trae `salida/`. Primero **fotos** (3 fotogramas,
  unos 5 min, 0,05 $) y se miran; luego el **vídeo** (150 fotogramas, de 15 a 25 min, de 0,15 a 0,25 $).
- Cycles con OptiX, 80-96 muestras con el denoiser, desenfoque de movimiento 0,35, datos persistentes.
- Lo que se aprendió a golpes:
  - **Nada de `bpy.ops` en bucles** (crear 1 400 primitivas así tarda minutos y deja la GPU parada): mallas con `bmesh`
    compartidas y objetos enlazados.
  - La salida de Python con `line_buffering` y marcas `PASO` para ver por dónde va (`mirar.py` entra por SSH y las lee).
  - El Python de Blender no trae certificados: las descargas van con `SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt`.
  - El sol en un render de cielo HDRI: que dé desde el lado de la cámara (si no, la máquina sale a contraluz y negra).
  - Los árboles de un solo cono y el suelo liso delatan la prueba: siempre recursos de verdad.

## 7. Cómo encaja en un vídeo

1. El guion y el plan de planos se hacen como siempre (`COMO-FUNCIONA.md`).
2. Cada plano de la máquina se marca en el plan como `blender: avance | oruga | rayosx | …` con su duración y lo que se
   mueve (torreta a la cámara, cañón arriba, escotilla…).
3. Se copian las escenas a `videos/<nombre>/blender/`, se adaptan a la máquina (§ 3) y a lo que pide cada plano
   (cámara, tiempos, qué se ve en rayos X) y se renderizan.
4. Los vídeos de Blender entran en la mezcla como planos ya hechos; encima van los subtítulos y la infografía del motor.
5. En el `INFORME.md`: qué se cambió en la copia, qué falló y cuánto costó.
