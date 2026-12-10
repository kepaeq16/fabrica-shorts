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

1. **El modelo**: `.glb` de Sketchfab con licencia CC BY, CC BY-SA o CC0, de detalle medio, tipo videojuego
   (`python herramientas/modelos.py buscar "tiger i tank"`, `ver <uid>`, `bajar <uid> videos/<n> tiger`: lo deja en
   `escena/modelos/` y apunta el crédito en `creditos.json`, que va a la descripción). Se elige el de la variante que
   cuenta el guion, entero (torreta, cañón, casco, cadenas y ruedas por separado) y de menos de 40 MB.
2. **Las partes**: se miran los nombres (`python herramientas/modelos.py nodos <glb>`) y se escriben en las `partes` de
   `modelo.json` (§ 7): un texto que aparezca en el nombre del objeto o de su material (`Turret`, `Gun`, `Hull`...).
   Nunca se toca el kit para un modelo. Si la torreta y el cañón no vienen separados, el modelo no vale: se busca otro.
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

## 7. Cómo encaja en un vídeo (desde el 08-12-2026, automático)

Un vídeo no copia ni toca escenas: describe sus planos y la fábrica los hace con el **kit** (`blender/kit/`: `comun`,
`tanque`, `bosque`, `rayosx`, `efectos`, `camaras`) y `blender/plano.py`, que sirve para cualquier tanque.

1. **El tanque**: `videos/<n>/blender/modelo.json` (el `.glb` en esa carpeta o en `blender/modelos/`):
   `{ "glb": "maus.glb", "giro": 90, "largo": 10.1, "calibre_mm": 128, "partes": { "torreta": [...], "canon": [...],
   "casco": [...], "cadena": [...], "ruedas": [...] }, "camuflaje": ["#..", "#..", "#.."], "cruz": {"x": -0.9, "z": 1.45} }`.
   Las «partes» son textos que se buscan en el nombre de cada objeto y, si no casan, en el de sus materiales
   (`python herramientas/modelos.py nodos` para verlos). «largo»: metros reales, del morro del cañón a la trasera, **siempre** (cada .glb viene a su escala: sin él, el tanque sale enano o gigante al lado de los soldaditos, y `clips.py` se niega si el modelo no mide entre 4 y 14 m).
   Las «partes» casan con el nombre de la malla, el de sus materiales o el de sus padres (el KV-2 tiene todas las mallas
   llamadas «defaultMaterial» bajo «turret», «hull»…). «quitar»: [nombres] borra lo que sobra (un suelo o sombra pegados).
   «canon_en_torreta»: true si el modelo trae el cañón pegado a la torreta (sin pieza «canon»): gira con ella, sin alza ni
   retroceso, y la boca se busca sola. El catálogo de modelos probados está en `videos/catalogo-tanques/`.
   «electrica»: true solo si el tanque llevaba transmisión eléctrica (Maus, Elefant): el rayos X pinta entonces el generador
   y los motores eléctricos; sin ella no salen (el Tiger I no los tenía).
2. **Los planos**: `videos/<n>/blender/planos.json`, una ficha por plano (ejemplo en `blender/ejemplo/`):
   - `tipo`: `marcha` (el bosque), `disparo` (el bosque y el disparo), `rayosx` (el estudio, cristal y tripulación),
     `estudio` (el estudio sin rayos).
   - `camara`: `presentacion`, `avance`, `oruga`, `lateral`, `frente`, `trasera`, `cenital`, `disparo`, `giro`,
     `rayosx`, `detalle` (`blender/kit/camaras.py`, todas a la medida del tanque).
   - `de`, `a`: cuándo suena en el vídeo, en el lenguaje de tiempos del motor (`3.2`, `'p12'`, `'p12f'`, `'p12+0.2'`).
   - `velocidad` (m/s; 0 parado), `torreta` y `canon` (`[t0, t1, grados]`, segundos desde que empieza el plano),
     `disparo` (el momento en segundos del vídeo, como `de`: no desde el principio del plano), `fuerza`, `rayos` (`[t0, t1]` del barrido; `[0, 0.05]` para que ya sea cristal),
     `tripulacion` (roles: conductor, radio, artillero, jefe, cargador, cargador2; los que llevaba de verdad),
     `sumergido` (cruza un río por el fondo: solo asoma el esnórquel; con `"mundo": "agua"` y mejor `camara: cenital`,
     que desde arriba se ve el tanque bajo el agua), `soldados` (§ 8), `foto` (el segundo de la foto de prueba),
     `muestras`, `lente`.
   - `hud`: la infografía del motor pegada al tanque, con anclas `tanque`, `torreta`, `canon`, `casco`, `frontal`,
     `oruga`, `ruedas`, `motor`, `trasera`, cada rol de la tripulación y `soldado0`…; en los rayos X también `motor_x`,
     `generador` y `electricos` (el motor de dentro, el generador y los motores eléctricos, para los que tenían
     transmisión eléctrica, como el Maus o el Elefant), y `esnorquel` con `sumergido`. Las etiquetas que se pisarían se
     apartan solas; aun así, alterna `lado` (`izq`/`der`) entre las que están cerca.
3. **Fotos primero**: `python blender/clips.py <n> --fotos` (una máquina, un fotograma por plano en `blender/fotos/`). Se
   miran. Luego **el vídeo**: `python blender/clips.py <n> [--maquinas 2] [--solo p03]`. Deja `escena/clips/*.mp4` y
   `*.json` (cámara y anclas por fotograma), `escena/clips.json` y un `<video class="clip">` por clip en
   `escena/index.html`. El motor esconde su 3D mientras suena un clip y pinta encima la infografía (con la cámara de
   Blender) y los subtítulos. `clips.py` pone también la duración de la escena (la de la voz y su cola) y cuadra cada
   corte a un fotograma; para cambiar solo la infografía sin volver a renderizar: `--montar` y otra vez el render.
4. Cuesta unos 8 s de máquina por fotograma: un plano de 4 s, unos 16 min de 4090 (≈0,13 $).
5. En el `INFORME.md`: qué falló y cuánto costó; lo que haya que mejorar del kit, apuntado, no tocado desde el vídeo.

## 8. La presentación de cada tanque y los mundos

- **El plano de presentación** es el mismo en todos los vídeos: `tipo: "marcha"`, `camara: "presentacion"` (quieta,
  baja, de lado sobre el camino) y `"llega": [t0, t1]`: el camino está vacío mientras la voz dice el dato y la pregunta, y
  el tanque entra por la izquierda en t0 y frena hasta pararse en el centro en t1 (`distancia`: de dónde sale, en largos
  del tanque; 1,7 por defecto). La silueta (`silueta`) sigue en el kit, pero el dueño la vio demasiado fácil: no se usa.
- **Los mundos** (`blender/kit/mundos.py`), por `mundo` en la ficha o en `modelo.json` (por defecto `bosque`):
  `bosque` (barro, abetos), `desierto` (arena con dunas, grava, piedras, matas secas, sol alto), `nieve` (nieve con
  roderas de barro, abetos, luz fría), `agua` (mar con olas animadas: el tanque flota hundido `flota` metros, 1,25 por
  defecto, y cabecea; espuma en la proa y estela). El polvo de las cadenas toma el color de cada mundo. Los recursos de
  Poly Haven de cada mundo los baja `descargar.py` con varias candidatas por papel (si una falta, la siguiente).
- **El tanque no se ve hasta después de la pausa**: `llega: [entra, para]` hace que el morro asome por el borde justo en
  «entra» (rueda fuera de cuadro desde antes) y se pare en el centro en «para». «entra» = el final de la pregunta + 3,5 s (la pausa entera).
- **Los soldaditos actúan** (la cara del canal): `"soldados": [{"x": 0.16, "y": -0.6, "giro": -90, "alto": 1.8,
  "acciones": [{"t": 0.2, "hace": "saluda"}, {"t": 1.6, "hace": "presenta"}, {"t": 3, "hace": "piensa"},
  {"t": 4.3, "hace": "mira", "a": "tanque"}, {"t": 4.5, "hace": "salta"}, {"t": 5.2, "hace": "camina", "a": [0.32, -0.82],
  "dur": 0.8}, {"t": 6.4, "hace": "presenta"}]}]` (x, y en largos del tanque desde donde se para; `giro` -90 mira a la
  cámara). Gestos: `saluda` (agita la mano), `presenta` (la mano abierta hacia un lado), `senala`, `piensa`, `jarras`,
  `arriba` (celebra a saltos), `saludo_militar`, `firmes`; y `salta`, `mira` (`"camara"`, `"tanque"` o [x, y]),
  `camina` (a saltitos, como un juguete). Sentados (`pose`: `sentado`, `volante`, `cargando`) no se animan.
  La infografía `grafica` con `"junto": "soldado0"` sale encima de su mano (anclas `soldadoN` = la mano derecha,
  `soldadoN_cabeza`).

## 9. La receta de un vídeo de tanque (el Maus, 09-12-2026: «perfecto», dijo el dueño)

El modelo que hay que seguir está en `blender/ejemplo/` (`guion.txt`, `planos.json`, `modelo.json`): 113 palabras, 37 s,
ocho planos de Blender, todo el vídeo en clips. Por orden:

| Plano | Qué dice la voz | Ficha |
|---|---|---|
| Presentación | el dato raro y la pregunta, `[pausa 3.5]`, «It's the X.» (con el tanque ya entero) | `presentacion`, `llega`, el soldadito que saluda, piensa y se aparta; `pregunta` en la pausa |
| Peso (o el dato del gancho) | la comparación («more than three Tigers») | `lateral`, parado, un soldadito que presenta una `grafica` con `junto: soldado0` |
| El arma | el calibre y lo que tiene de raro | `disparo` (dispara en la palabra del cañón), `grafica` de calibres arriba (`y: 0.07`) y `etiqueta` en `canon` |
| Rayos X, la tripulación | cuántos y quiénes | `rayosx`, `tripulacion` con todos, una `etiqueta` por rol en la palabra que lo nombra |
| Rayos X, el mecanismo | cómo funciona por dentro (motor, transmisión, munición) | `rayosx` con `camara: lateral` y `rayos: [0, 0.05]`; etiquetas en las anclas de dentro |
| Lo raro de su historia | puentes, ríos, frío, desierto... | el `mundo` que toque (aquí, dos planos `sumergido`: `cenital` y `avance` con la `etiqueta` del esnórquel) |
| El final | qué fue de él | `presentacion` parado y tres soldaditos (`x` 0,03 / 0,2 / 0,36) que hacen `saludo_militar` y luego celebran; `dato` arriba |

- Los planos duran lo que su frase (de 2 a 6 s), atados a las palabras. Un plano de Blender de 6 s vale: se mueve.
- Primero las fotos (8 fotos, unos 0,12 $), se miran y se corrigen; luego los clips con `--maquinas 3` (unos 50 min y
  1,5 $ para 37 s), el render del motor y la mezcla.
- El sonido: música épica de la biblioteca (CC BY: va en la descripción), un pop en el «?» y en cada gráfica, un tictac
  en la pausa, un retumbo grave cuando entra el tanque, el cañonazo en el disparo, un bip de escáner por cada etiqueta de
  la tripulación, un zumbido eléctrico si hay motores eléctricos, burbujas en el agua, un whoosh en cada cambio de mundo
  y una fanfarria corta en el saludo final (`sonido.json`, unos 18 efectos, casi todos CC0).
