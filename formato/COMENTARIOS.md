# Que comenten, y el vídeo en bucle

El bucle (§ 2) vale para todos los formatos; la parada (§ 1), solo para los de elegir. Donde choque con la biblia del formato en
estas dos cosas, manda este documento. En un vídeo horizontal, solo el § 1.

## 1. La parada (solo donde el espectador elige)

**Desde el 30-12-2026 (el dueño): las historias normales van SIN parada.** Ni «Comment your guess», ni silencio, ni tarjetas, ni cuenta atrás: el vídeo sigue de corrido
y sale más corto. Una pregunta que dé curiosidad por la respuesta sí vale («¿Cuántas salen vivas?»), dicha de paso y contestada enseguida, sin pedir comentarios. La
llevan solo los que van de elegir: el formato `que-pasaria`, con sus nichos «Vida o muerte» y «¿Sobrevivirías?». La carta del encargo dice cuál toca. Lo que sigue, para esos.

**Un momento, uno solo, en que el vídeo se para y le pregunta a quien mira qué haría él.** Va **justo antes de la salida**: el peligro en
lo más alto, el instinto ya ha fallado y la respuesta aún no se ha dicho. Así comentar es jugársela, no hacer un favor.

1. **Dónde**: entre el 30 % y el 55 % del vídeo. Nunca en los 6 primeros segundos ni en la conclusión. En una apuesta A/B/C va antes: con
   los tres delante, después de la primera frase (segundo 3 a 5), porque ahí se elige.
2. **Qué dice la voz**: de 5 a 12 palabras, en el tono del vídeo y en su idioma, con las dos cosas: la pregunta y el sitio. «What would you do? Comment before
   I show you.» / «A, B or C? Comment your pick.» / «¿Tú qué harías? Dilo en los comentarios.» Cada vídeo, su frase: no la misma siempre. Nada de «like», «sígueme» ni «ayuda al canal».
3. **Que se conteste con una letra o tres palabras.** Dos o tres salidas creíbles en pantalla (A y B, o A, B y C), y que la buena no
   sea la evidente. Si las salidas no caben en 14 letras cada una, se deja la pregunta sola.
4. **Cómo se ve**: la acción **se congela** (el tiempo del plano casi a cero: el agua en el aire, la cara de susto), un paso de cámara
   muy lento hacia la cara, el fondo un punto más oscuro y, en grande, la pregunta y las tarjetas (`hud` `opciones`, o rótulos). El número vivo se queda quieto y late.
   Una flecha o un bocadillo de comentario pequeño, dibujado; nada que imite los botones de la aplicación.
5. **Cómo suena**: el ruido se corta de golpe y queda un latido o un tictac. Al volver, golpe y todo otra vez a la vez.
6. **Cuánto: la voz pregunta y luego se calla 2 s enteros** (de 1,8 a 2,3 s, medidos en `voz/palabras.json` desde el final de la última palabra de la
   pregunta hasta la primera palabra siguiente; el dueño, 28-12-2026: «there's very little time for the viewer to decide»). Con la frase, la parada entera
   sale por 4 o 5 s. **Se escribe en `guion.txt`**, justo detrás de la pregunta: `[pausa 2]`. Sin esa marca, `voz.py` recorta el silencio a 0,18 s. Las opciones están en pantalla desde que se nombran y siguen hasta el final del silencio, sin que nada las tape.
   **El silencio no está vacío**: una cuenta atrás que se ve (un aro que se vacía o 3-2-1, fuera de la zona del subtítulo), un tictac y la cámara acercándose
   despacio. Una imagen quieta y muda se la salta la gente. Es lo único del vídeo que puede estar parado, y al acabar se arranca de golpe.
   Si un encargo antiguo pide una parada más corta, manda esto.
7. **La vuelta responde a quien comentó**: la frase siguiente recoge una de las salidas («If you said push harder, you're still
   stuck.»). No se inventa lo que dice «la mayoría».
8. No se cuenta en el tope de palabras de la biblia, pero sí en el de segundos (40): si no cabe, se quita texto de otro sitio, nunca del silencio.

Con parada: en `renders/descripcion.txt`, la pregunta de la descripción es **la misma** que la de la parada. Y en `renders/comentario.txt`, el comentario que se
deja fijado al publicar: la pregunta y las opciones, en una línea.

## 2. El bucle (uno de cada tres: `"bucle": true` en el encargo)

**La última frase se termina con la primera.** El vídeo vuelve a empezar y durante un segundo nadie sabe que ya lo ha visto.

1. **Se hace con la voz**, y la imagen la acompaña. La última frase queda abierta y la primera la cierra: «…so
   remember that lever, because» → «your submarine is sinking.» Se escriben juntas y se leen seguidas, dos vueltas, en alto.
2. **Primero se remata y luego se enlaza.** El remate, el alivio y el dato de verdad van enteros, como en cualquier vídeo; el enlace es
   solo la última frase, de 4 a 10 palabras. Un bucle que se come el final no vale: antes sin bucle.
3. **La imagen vuelve al sitio del primer plano** en el último segundo y medio: el mismo encuadre o el mismo movimiento de cámara, de camino
   al primer fotograma. El número vivo ya no está, o vuelve a su valor de salida.
4. **El sonido no se despide**: nada de acorde final ni de silencio. La música sigue viva hasta el último fotograma y el ambiente del final es el del
   principio. El vídeo acaba de 0,05 a 0,15 s después de la última palabra (`duracion` en `sonido.json`).
5. Aquí no valen «el último plano aguanta 1 s» ni «la música termina».
6. Se comprueba pegando los 4 últimos segundos con los 4 primeros y escuchándolo: si se nota el salto, se corrige.
7. Si la historia no lo pide y el enlace suena forzado, se quita, se pone `"bucle": false` en el encargo y se dice en el `INFORME.md`.
