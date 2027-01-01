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

## Los que ya ganaron en nuestro canal (1-1-2027): se calcan

El dueño: «hemos tenido vídeos con buenos ganchos, usemos esos de referencia; podemos copiar incluso el mismo gancho, con otra historia».
«Se quedaron viendo» de 35 shorts de Curiosidades al Límite, de YouTube Studio. Los diez primeros:

| Se quedaron | Visitas | La primera frase | Molde |
|---|---|---|---|
| 88,0 % | 27.507 | «Cortó un bichito de charca por la mitad, y a los pocos días tenía dos.» | y |
| 86,8 % | 8.769 | «Él engañó a unos estorninos con un espejo, y giraron noventa grados de golpe.» | y |
| 82,4 % | 127.484 | «Cuadriculó el mapa de las bombas de Londres y demostró que nadie apuntaba a ninguna calle.» | y |
| 81,3 % | 7.306 | «Le quitó la palanca a una fuente para frenar la epidemia que mataba a su barrio.» | para |
| 81,2 % | 6.751 | «Se bebió mil millones de bacterias de un trago para demostrar que los médicos se equivocaban.» | para |
| 79,7 % | 10.589 | «Prendió fuego a propósito a un bosque de secuoyas gigantes, para salvarlas.» | para |
| 78,7 % | 3.215 | «Pintaron dos ojos en el trasero de cientos de vacas, y los leones dejaron de comérselas.» | y |
| 77,5 % | 47.927 | «Copió a un bichito que hunde barcos, y así cavó un túnel bajo un río.» | y |
| 77,5 % | 2.559 | «Ella cazó al calamar gigante con una medusa de juguete que solo parpadeaba.» | con |
| 77,4 % | 4.267 | «Un cocinero les quitó el arroz bueno a unas gallinas paralíticas, y volvieron a andar.» | y |

**Los diez son lo mismo**: alguien hace **a propósito** algo que se ve y parece una tontería, con un verbo de diario en pasado, sobre una cosa que
se puede dibujar. Y la segunda mitad lo vuelve imposible (molde **y**: «[hizo esto], y [pasó lo que no puede ser]») o del revés (molde
**para**: «[hizo una barbaridad] para [lo contrario de lo que parece]»).

Los últimos, para no repetirlos: «Este remolino se traga barcazas enteras…» (34,1 %, a las cinco horas y en Nochevieja), el cuervo que
encontró comida (49,4 %), «Vieron a unas gacelas…» (52,5 %), «Una torre atrapó al vuelo un cohete…» (59,4 %), «Unas abejas mataron a un
avispón…» (60,8 %), «Él vio a un pájaro…» (62,1 %), «Un científico vio hormigas…» (65 %). En casi todos **el que hace la cosa es un animal, un objeto
o un fenómeno, o alguien que solo mira**. El molde no lo garantiza: los imanes de las palomas (58,6 %) y los caballos contra barcos (56,3 %)
lo llevaban y cayeron; en los dos hay que imaginar demasiado para ver qué pasa.

**Cómo se calca**: se coge una de las diez, se dejan su esqueleto y su ritmo y se cambian el verbo, la cosa y el resultado por los de la
historia nueva. Lo que no se toca es la verdad. Si en la historia nadie hace nada a propósito, el sujeto es la persona que **provocó** la cosa (el
lago: quien perforó, no el remolino). El verbo, distinto del de los últimos cinco shorts, para que no suenen todos iguales.

## Lo que hace el motor

```bash
python herramientas/ganchos.py escribe V                         # con V/investigacion.md hecha; deja V/ganchos.json
python herramientas/ganchos.py escribe idea.txt --idioma es      # una idea suelta
python herramientas/ganchos.py nota "una frase" "otra"           # comparar frases ya escritas
```

1. **24 frases desde cuatro ángulos** (el acto que parece un error, el porqué, el apuro, el extremo), cada una con su primer fotograma. En las
   **historias en español**, los ángulos son los dos moldes que ya ganaron (`y`, `para`) y el acto; y de los tres que salen, primero los calcados.
2. **Un lector a ciegas** dice qué entiende y qué querría saber. Lo que no se entiende a la primera, fuera.
3. **Un verificador** tira lo que la historia no sostiene o hace creer algo falso.
4. **Un torneo** de dos en dos, y salen tres **de ideas distintas**.

## Hasta dónde fiarse

El jurado acierta cuál de dos fue el éxito el **55 %** de las veces (± 3,5), y el 64 % cuando lo ve claro. Una moneda, el 50 %. **Nadie
sabe qué va a funcionar leyendo una frase**: menos de 10 puntos es un empate, y entre empatados gana el que se entiende sin
sonido. Lo que decide es «Se quedaron viendo» a las 24 horas; se apunta en el `INFORME.md` con el gancho.
