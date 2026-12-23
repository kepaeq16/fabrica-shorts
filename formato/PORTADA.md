# La portada (la miniatura de YouTube)

Todos los vídeos nuevos llevan la suya; los ya publicados se quedan como están (dueña, 23-12-2026). **Es una imagen diseñada aparte,
no un fotograma del vídeo** (los fotogramas con letras encima no le gustan), y **se ve el primer medio segundo**: así vale de
miniatura y, en el feed, de gancho. La voz arranca debajo desde el primer instante: ni silencio, ni vídeo más largo.

## Lo que hace la fábrica en la puerta 8

La fábrica no tiene generador de imágenes: deja escrito el encargo en `renders/portada.txt`, en inglés, con dos propuestas distintas.
Cada una lleva la escena y las palabras exactas. Quien publica genera la imagen (9:16, 2k), elige y la pega:

```bash
python herramientas/portada.py V --pega imagen.jpg        # deja renders/<vídeo>-portada.mp4 y renders/portada.jpg
```

El máster no se cambia: el que se sube es el de `-portada`.

## Cómo se pide

> Viral YouTube thumbnail, vertical 9:16, glossy high-end 3D animated movie style, extremely bold and simple composition. **[una
> sola cosa enorme: una cara aterrada de cerca, o la máquina en el peor momento]**. **[una luz y dos colores que chocan]**. Gigantic heavy
> condensed capitals in the upper third, bright yellow with thick black outline, slight tilt: "**[PALABRA]**". Very high contrast,
> saturated, uncluttered. No other text, no logos, no watermark, no border.

1. **Una o dos palabras**, tres como mucho, que no repitan la primera frase de la voz: `TRAPPED`, `HOW?!`, `FASTER!`, `PICK ONE`.
2. **Una cara con miedo o rabia**, de cerca, siempre que haya alguien. Con dos cosas que se comparan, el dato que choca sobre cada una
   (`220 LB` hundido, `4,450 LB` encima de la nieve).
3. **El peligro o la duda, nunca la respuesta.** Si la gracia es que correr no sirve, la portada grita `FASTER!`.
4. **Verdad**: la misma máquina, la misma ropa y la misma situación que el vídeo, y nada que no pase en él. Los números, los del vídeo.
5. Sin sangre, sin muertos, sin personas reales, sin marcas y sin nada del canal de referencia.
6. Antes de pegarla se mira: letras bien escritas, manos y máquina en su sitio, y que se entienda del tamaño de un sello.
