# Los ganchos: lo medido y el motor

El motor (`herramientas/ganchos.py`) escribe la primera frase de todos los vídeos. Aquí está lo que se midió para hacerlo (24-12-2026) y
hasta dónde llega. Lo pidió el dueño: «analyze hooks from working shorts and let's build a tool».

## Cómo se midió

15.177 shorts de 405 canales; de los 109 que se parecen a los nuestros (historias, curiosidades, máquinas, ciencia, animales,
supervivencia; en español y en inglés), 839 shorts: 421 éxitos (cuatro veces la mediana de **su** canal, o más) contra los flojos del
mismo canal publicados cerca. Etiquetados a ciegas, sin saber las visitas. Se leyó **el título y el primer fotograma**: lo que dice la
voz no se puede leer desde fuera, así que esto vale para la promesa del vídeo, no para cada palabra de la voz.

## Lo que separa los éxitos de los flojos

| | Éxitos | Flojos | Canales a favor / en contra |
|---|---|---|---|
| El fotograma, pillado en mitad de una acción | 44 % | 35 % | 41 / 24 |
| Es una pregunta | 26 % | 21 % | 25 / 12 |
| Promete un porqué o un cómo | 37 % | 31 % | 34 / 17 |
| Un extremo (el único, el más…) | 15 % | 10 % | 29 / 17 |
| Deja una sola cosa sin contestar (de 0 a 1) | 0,53 | 0,50 | 43 / 25 |
| Se apoya en un nombre famoso | 29 % | 34 % | 24 / 36 |
| Ya cuenta el final | 15 % | 18 % | 12 / 24 |
| Suena imposible (de 0 a 1) | 0,37 | 0,37 | 41 / 43 |
| Hay peligro | 27 % | 27 % | 31 / 25 |

Son diferencias **pequeñas**: con 26 etiquetas, alguna saldría así por azar. Las cuatro primeras son las que pasan de lo que daría la
suerte por poco; las demás, pistas. Lo que no separa nada importa igual: «parece imposible» y «hay peligro» **no bastan por sí
solos**. En nuestros canales sí van con los mejores (`BIBLIA.md` § 3.2), con muchos menos vídeos: se usan, pero no se da por hecho.

## Lo que hace el motor

```bash
python herramientas/ganchos.py escribe V                         # con V/investigacion.md hecha; deja V/ganchos.json
python herramientas/ganchos.py escribe idea.txt --idioma es      # una idea suelta
python herramientas/ganchos.py nota "una frase" "otra"           # comparar frases ya escritas
```

1. **24 frases desde cuatro ángulos** (el acto que parece un error, el porqué, el apuro, el extremo), cada una con su primer fotograma.
2. **Un lector a ciegas** dice qué entiende y qué querría saber. Lo que no se entiende a la primera, fuera.
3. **Un verificador** tira lo que la historia no sostiene o hace creer algo falso.
4. **Un torneo** de dos en dos, y salen tres **de ideas distintas**.

## Hasta dónde fiarse

El jurado acierta cuál de dos fue el éxito el **55 %** de las veces (± 3,5), y el 64 % cuando lo ve claro. Una moneda, el 50 %. **Nadie
sabe qué va a funcionar leyendo una frase**: menos de 10 puntos es un empate, y entre empatados gana el que se entiende sin
sonido. Lo que decide es «Se quedaron viendo» a las 24 horas; se apunta en el `INFORME.md` con el gancho.
