# La portada (la miniatura de YouTube)

Todos los vídeos nuevos llevan la suya, en `renders/portada.jpg`. Los ya publicados se quedan como están (dueña, 23-12-2026).

**Para qué sirve.** En el feed de Shorts no se ve: allí hace de portada el primer fotograma, y ese es trabajo del arranque. La
portada se ve en la página del canal, en las búsquedas y en las listas. Sin ella, YouTube coge un fotograma cualquiera con una palabra suelta del
subtítulo encima («Just», «chamber.»). En un vídeo largo sí decide si alguien entra.

**Cómo se hace** (sin gastar nada, con el máster ya hecho):

```bash
python herramientas/portada.py V --hoja                       # los fotogramas con su segundo: míralos y elige
python herramientas/portada.py V --at 3.8 --texto "WON'T OPEN" --resalta OPEN --zoom 1.3 --y 0.62 --lugar abajo
```

Después **mira `renders/portada.jpg`** y corrige hasta que cumpla todo esto:

1. **Un momento sin subtítulo** (una pausa de la voz) y sin tapar: ni palabra, ni rótulo, ni marcador cortado a medias. Lo que sobra
   arriba se deja fuera con `--zoom` y `--y`. Las tarjetas A/B/C enteras sí valen.
2. **El peligro o la duda, nunca la respuesta.** El soldado atascado, no el soldado a salvo.
3. **Una cara o una máquina grande**, reconocible a un dedo de ancho. La cara no la tapa el texto: casi siempre `--lugar abajo`.
4. **De dos a cuatro palabras**, en el idioma del vídeo, que no repitan el título: `WON'T OPEN`, `HOW DEEP?`, `OUTRUN IT?`. Una de ellas en
   amarillo (`--resalta`).
5. **Verdad**: sale del propio vídeo y no promete nada que no pase en él.
