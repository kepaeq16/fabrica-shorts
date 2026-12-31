# La fábrica de shorts

Un sistema que hace shorts animados narrados (personajes 2D en un mundo 3D de dibujos, de 30 a 40 s) a partir de una idea, un
enlace o solo un nicho. El cerebro corre aquí (y cabrá en una VPS sin tarjeta); el render pesado va a máquinas alquiladas.

## El mapa

| Qué | Dónde |
|---|---|
| Lo que hace que el formato funcione: guion, imagen, sonido, y la lista de comprobación | `formato/BIBLIA.md` (la historia con un giro, el de siempre) |
| El segundo formato: cómo funciona una máquina (el nicho militar, en inglés); el `formato` del encargo dice cuál vale | `formato/COMO-FUNCIONA.md` |
| El tercer formato: ¿qué pasaría si…? (un apuro, una escalera de pruebas o una apuesta A/B/C, con un número vivo) | `formato/QUE-PASARIA.md` |
| La parada para que comenten (solo los de elegir: `que-pasaria` y sus nichos) y el vídeo en bucle (uno de cada tres; `bucle` en el encargo) | `formato/COMENTARIOS.md` |
| La portada: ningún short la lleva; solo la miniatura de los vídeos largos | `formato/PORTADA.md` |
| El vídeo largo en horizontal, en pruebas (`python fabrica.py remasteriza <vídeo> <nuevo> --horizontal`, una muestra de 60 a 90 s), y el episodio por capítulos, que se pega con `python herramientas/unir.py` | `formato/LARGO.md` |
| Los planos de la máquina en Blender (bosque, oruga, rayos X), el soldadito y cómo se renderizan en una máquina alquilada | `formato/BLENDER.md`, `blender/` (`python blender/lanzar.py`) |
| El detalle alto: escenas llenas, materiales con desgaste y más movimiento, sin salir del dibujo (`detalle` en el encargo); y rehacer un vídeo con él (`python fabrica.py remasteriza <vídeo> <nuevo>`) | `formato/DETALLE.md` |
| Si tienes material de estudio propio (ganchos, transcripciones, fotogramas; no viene en el repositorio): se estudia, no se copia | `formato/referencias/` |
| El procedimiento de un vídeo, de la idea al máster, con sus puertas | `.claude/skills/short-animado/SKILL.md` |
| El motor de render (three.js sobre HyperFrames) y todo lo que una historia puede usar | `motor/API.md` |
| Las herramientas: voz (Cartesia), sonido (la biblioteca de la fábrica, `sonidos/`), fotos, manos (vast.ai), mezcla, hoja | `herramientas/*.py`, cada una con su ayuda arriba |
| Los cinco subagentes de la casa: el verificador de hechos, el constructor de platós, el montador de actos, el sonidista y el crítico | `.claude/agents/` |
| La prueba del dedo: si alguien que solo ve los dos primeros segundos se quedaría (y cuánto acierta) | `herramientas/deslizar.py` |
| El inspector de contactos: mira a ciegas el vídeo hecho y dice dónde algo se mete dentro de otra cosa | `herramientas/contactos.py` |
| El motor de ganchos: escribe 24 primeras frases, tira las que no se entienden o no son verdad y deja las tres mejores (y cuánto acierta) | `herramientas/ganchos.py`, `formato/GANCHOS.md` |
| El nicho «¿Sobrevivirías?»: monstruos propios, una regla y tres salidas (ficción; encima de `QUE-PASARIA.md`) | `formato/SOBREVIVIRIAS.md` |
| El nicho «Vida o muerte»: casos reales con dos o tres salidas (encima de `QUE-PASARIA.md`) | `formato/VIDA-O-MUERTE.md` |
| Si una idea ya está muy vista (cinco shorts virales iguales: no se hace); el generador lo mira solo | `herramientas/competencia.py` |
| Los idiomas y acentos (57, con su narrador nativo de Cartesia y su `locale`) | `herramientas/idiomas.py` |
| Los vídeos, uno por carpeta | `videos/<nombre>/` |
| Lanzar y seguir un vídeo | `python fabrica.py` |
| El piloto automático: la reserva de shorts en español para publicar uno al día (lo lanza un temporizador en la VPS; no publica) | `herramientas/piloto.py` |
| De dónde sale el tema de una idea: demanda probada en YouTube y secuelas de los shorts ganadores del canal | `panel/temas.py` (`python panel/temas.py lista militar`) |

## Reglas que valen siempre

- **Un vídeo vive en su carpeta** (`videos/<nombre>/`) y quien lo hace no escribe fuera de ella. El motor de `motor/` no se
  toca desde un vídeo: cada vídeo lleva su copia en `escena/motor/`, y lo que haya que mejorar del motor se apunta en el
  `INFORME.md` del vídeo.
- **Nada de la referencia se copia**: ni frases, ni personajes, ni planos. Y su canal no se nombra en ningún vídeo.
- **Lo que se afirma es verdad** y tiene fuente en `investigacion.md`.
- **Las claves no se leen ni se enseñan**: las herramientas las cogen solas (`herramientas/claves.py`).
- **Lo que cuesta dinero se apunta**: la voz (caracteres) y las máquinas (`python herramientas/manos.py gasto`).
  Ninguna máquina alquilada se queda viva: `python herramientas/manos.py limpiar` al acabar (y el panel corre `manos.py
  repaso` cada 5 minutos, que destruye lo que se ha quedado sin dueño).
- **Aquí el intérprete es `python`** (en Windows `python3` no ejecuta nada), y las órdenes se lanzan desde la raíz de la fábrica.
- La música y los efectos piden atribución: va en la descripción (`renders/descripcion.txt`), nunca en el vídeo.
- **Ningún vídeo llega a 60 s** (de 30 a 40 s en todos los formatos desde el 26-12-2026, tope de 40 en su `encargo.json`; los horizontales de `formato/LARGO.md`, aparte), para poder publicarse en todas las plataformas. Lo
  hacen cumplir la voz (`voz.py`), la mezcla y el control de calidad.
- **Los modelos, a elegir por vídeo** en el panel: Opus 5.6 (por defecto: rinde más con el mismo plan; Opus 5.5 sigue para comparar) y Fable 5.2 (la
  mejor calidad medida). El modelo va en el `encargo.json` (`fabrica.py nuevo --modelo`) y el vídeo entero se
  hace con él, subagentes incluidos; nunca con modelos más pequeños. Fable gasta su propio cupo (la mitad del semanal); Opus,
  el semanal general (`herramientas/cupo.py`).
