# El vídeo largo, en horizontal (en pruebas desde el 22-12-2026)

Lo pidió el dueño: «we could post long videos too apart from shorts». Episodios de 5 a 6 minutos, 1920x1080, con el mismo mundo de dibujo, el
mismo soldadito y el mismo número vivo de `QUE-PASARIA.md`. De momento solo hay **la muestra** (un apuro suelto, de 60 a 90 s); el
episodio entero se escribe cuando los shorts digan qué apuro gusta más.

## Lo que cambia respecto a un short

1. **Quien mira ha elegido verlo** (por la miniatura y el título), y se va si no le das lo prometido. Los primeros 10 s: el peligro ya en
   marcha y **qué se va a llevar** («By the end of this, you'll know the one thing that gets you out.»), dicho una vez, sin saludo.
2. **Se puede respirar y explicar**: 2,3 a 2,7 palabras por segundo contando las pausas, y cada «¿por qué?» se contesta con una prueba que se
   ve. Lo que en el short era un rótulo, aquí es una escena. Pero **cada 15-20 s cambia algo** (sitio, plan, número, una mala noticia).
3. **Los planos duran de 2 a 6 s**; en 60 s, de 14 a 20. Nada quieto.
4. **Una pregunta abierta siempre**: antes de cerrar una, se abre la siguiente («That's the hatch. Now you have another problem.»).
5. La conclusión, como en `QUE-PASARIA.md` § 3.3, y puede durar 10-12 s.

## La imagen en apaisado

- `V/escena/index.html` lleva `data-width="1920" data-height="1080"` (lo pone la fábrica: `"orientacion": "horizontal"` en el encargo). El motor
  se adapta solo: el `vivo`, arriba a la izquierda; las `opciones`, centradas; los subtítulos, abajo (al 89 % del alto) y en trozos de frase.
- **La franja prohibida es ahora la de abajo**: del 82 al 95 % del alto. Arriba a la izquierda va el número. Todo lo demás es tuyo.
- **Un plano pensado para vertical no vale tal cual.** A lo ancho se ve tres veces más: aparecen los bordes del plató y el sujeto se queda
  pequeño. En cada plano: acércate (`apaisado: { zoom: 0.75, sube: 0.05 }` en `crearCorto` o en el plano; `zoom` menor, más cerca; `sube`, el
  sujeto más arriba) o, mejor, **vuelve a componer**: el sujeto a un tercio y al otro lado lo que le amenaza, dos personajes a la vez, el tanque entero.
- **Los platós se ensanchan**: el fondo tiene que llegar de lado a lado (unas 3,2 veces el alto visible) con cosas a dos distancias. Mira las
  cuatro esquinas de cada foto.
- En primera persona, `fov` de 50 a 60 (es el campo de arriba abajo): con 70, a lo ancho se deforma.
- Los instrumentos (`medidor`, `termometro`…), a la derecha.

## El episodio entero, por capítulos (desde el 23-12-2026)

El guion de un episodio (5 a 6 min, unas 850 palabras, cinco capítulos) se escribe y **lo aprueba el dueño** antes de gastar nada:
`formato/episodios/<nombre>.md`. Cada capítulo es un vídeo de la fábrica, de 40 a 100 s, y al final se pegan:

```bash
python fabrica.py remasteriza <short> <ep>-1 --capitulo 1 --episodio formato/episodios/<nombre>.md      # pone la casa: máquina, personajes, colores
python fabrica.py remasteriza <ep>-1 <ep>-2 --capitulo 2 --episodio formato/episodios/<nombre>.md       # los demás salen del 1
```

El 1 se enseña al dueño antes de hacer los otros. El fichero del episodio acaba con «La casa»: el formato (`**Formato**: historia`), la voz, el número vivo, los
personajes que se repiten y la música; es lo que manda en todos los capítulos. La portada y los capítulos de YouTube, aparte.

### Que no se note por dónde se pegan (el dueño, 23-12-2026)

En el de la Maxim se notaba: «a split second of a pause where you can tell two videos were combined». Medido: en cada junta el sonido se
hundía de 10 a 16 dB durante tres décimas (la música y los ambientes de cada capítulo se apagaban al final) y la imagen esperaba un segundo
sin que nadie hablara.

1. **Nada se apaga en una junta.** En el `sonido.json` de cada capítulo: `"enlaza": true` si detrás viene otro y `"sigue": true` si delante hay
   otro. El primero no lleva `sigue`; el último no lleva `enlaza` y es el único que se despide.
2. **La música no vuelve a empezar**: es una sola pista para todo el episodio, al mismo volumen, y el `desde` de cada capítulo es el segundo en que la dejó el
   anterior (su `desde` más su `duracion`; si pasa del largo de la pista, se le resta).
3. **El capítulo se corta pronto**: de 0,1 a 0,25 s después de la última palabra (`duracion`), como cualquier cambio de plano. Si el último plano necesita aire, el
   aire va **antes** de la última frase. Y la voz del siguiente entra en sus primeros 0,3 s.
4. **La imagen pasa como un corte más**: el último plano acaba en movimiento y el primero del siguiente ya empezado (la acción a medias, la cámara andando). Nada de
   planos que se paran ni que arrancan de cero. Lo mejor es un enlace: la misma forma, el mismo gesto o el mismo objeto a los dos lados.
5. **Se pega con la herramienta, y no pasa si se oye**: `python herramientas/unir.py <salida.mp4> videos/<ep>-1 videos/<ep>-2 …`. Copia la imagen sin
   tocarla, da los tiempos de los capítulos y mide cada junta: si ahí hay más silencio que en los huecos normales del propio vídeo, sale con error. Además, se mira a 10 fotogramas por segundo de 0,5 s
   antes a 0,5 s después de cada una.
