"""El generador de ideas: se elige un nicho y Claude propone una idea de short ya redactada, con la receta de la historia de
`formato/BIBLIA.md` (§ 3.1, la historia que vale, y § 3.2, el gancho). Se lee de ahí en cada llamada: si cambia la biblia,
cambia el generador.

Una llamada corta al CLI (`claude -p`), sin herramientas, sin MCP y sin guardar la sesión, en una carpeta vacía (que no cargue
ningún CLAUDE.md), con la cuenta y el modelo que usa el panel. Lo que cuesta se apunta en `datos/ideas.jsonl`.

**Que no se repitan** (el dueño, 21-11-2026: de unos veinte vídeos de prueba, dos contaban el mismo cohete, con el mismo
guion casi frase a frase). La receta no se toca (es el formato que funciona); lo que cambia es de dónde sale la historia:

- **Barajas, no dados.** El tema del nicho, el empujón y el nicho de «sorpresa» salen de barajas que se guardan en
  `datos/ideas-barajas.json`: pasan todas las cartas antes de que se repita ninguna. Con dados, en doce ideas de un nicho de
  ocho temas el mismo tema salía cinco veces.
- **Seis candidatas y un número.** Sin herramientas y con el mismo encargo, el modelo propone casi siempre la primera historia
  que le viene a la cabeza (medido ese día: doce ideas de «Espacio» pedidas por separado dieron ocho historias; una salió
  tres veces). Ahora apunta seis candidatas distintas y desarrolla la que le toca por número, que también sale de una baraja.
- **Memoria.** Cada idea se guarda con su ficha (protagonista, suceso y mecanismo) en `datos/ideas.jsonl`, y con los vídeos
  que hay (y los de la papelera) forma la lista de «ya hechas» que lee el modelo. Además se comprueba aquí, sin modelo: si
  la idea nueva lleva el mismo protagonista o el mismo suceso que una anterior, se pide otra (una vez).

**De dónde sale el tema** (el dueño, 17-12-2026: «elijo el tema que me parece más interesante y no lo ve nadie; uno que me
parece aburrido explota»). Antes de pedir la idea se mira `temas.py`, el explorador: si el canal del nicho tiene un short
ganador (5 veces su mediana), una de cada tres ideas es su secuela; si no, el tema es el de más demanda probada en YouTube
que aún no se ha hecho. La baraja de temas de siempre queda para cuando no hay datos (sin internet, o la primera vez,
mientras el explorador trabaja en segundo plano). Y toda idea pasa la prueba del primer plano: la rareza se tiene que poder
enseñar en el primer segundo, sin texto, o se descarta.

**Que no esté ya muy vista** (el dueño, 25-12-2026: «if there's already 5 or 6 viral videos… let's not compete with others»). Con la idea
escrita, `herramientas/competencia.py` busca en YouTube los shorts que cuentan lo mismo: con cinco virales, la idea se tira (queda apuntada, para
que no vuelva) y se pide otra, hasta tres. Lo que ha encontrado sale debajo de la idea en el panel.
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from pathlib import Path

from nucleo import DATOS, IDIOMAS, MODELOS, RAIZ, SIN_VENTANA, VIDEOS, apunta_linea, escribe_json, lee_json, lineas_json
import temas as explorador

sys.path.insert(0, str(RAIZ / "herramientas"))
import competencia  # noqa: E402

BIBLIA = RAIZ / "formato" / "BIBLIA.md"
COMO_FUNCIONA = RAIZ / "formato" / "COMO-FUNCIONA.md"
QUE_PASARIA = RAIZ / "formato" / "QUE-PASARIA.md"
VIDA = RAIZ / "formato" / "VIDA-O-MUERTE.md"
MONSTRUOS = RAIZ / "formato" / "SOBREVIVIRIAS.md"
REGISTRO = DATOS / "ideas.jsonl"
BARAJAS = DATOS / "ideas-barajas.json"
SEGUNDOS = 180                    # lo que se espera a una respuesta (lo normal son de 30 a 60 s; alguna se va a más de 2 min)
TOPE_TOTAL = 285                  # con el segundo intento incluido: el proxy del panel corta una petición a los 300 s
CANDIDATAS = 6                    # las que apunta el modelo antes de desarrollar una

# clave → (nombre, emoji, de qué va, lo que se lleva quien lo ve, temas entre los que se reparte)
# El formato es siempre el mismo (una historia real con un giro: es lo que funciona), pero cada nicho es un canal distinto: la
# historia es el vehículo y lo que cuenta es lo que el espectador se lleva. Sin eso, «Dinero» daba cualquier anécdota en la
# que hubiera dinero (un concurso, un atraco) y no una que enseñe finanzas (el dueño, 20-11-2026).
# Los temas son finos a propósito: con «los cohetes» a secas, la historia era siempre la misma; con unos veinte por nicho hay
# de dónde sacar antes de volver a pasar por el mismo sitio.
NICHOS = {
    "finanzas": ("Finanzas", "💰", "finanzas personales, ahorro, inversión, bolsa y economía",
                 "una idea de finanzas que pueda aplicar a su propio dinero, entendida gracias a la historia",
                 ["el interés compuesto y empezar pronto", "la inflación y lo que le hace al dinero parado",
                  "la deuda y el interés que trabaja en tu contra", "diversificar frente a jugárselo todo a una carta",
                  "los fondos indexados frente a intentar ganar al mercado", "las comisiones pequeñas que se comen una fortuna",
                  "las burbujas y la euforia", "el pánico vendedor y aguantar las caídas", "el riesgo y la rentabilidad",
                  "el coste de oportunidad", "ahorrar una parte del sueldo antes de gastarlo", "el gasto hormiga y el nivel de vida",
                  "el apalancamiento", "las estafas piramidales y lo que suena demasiado bien", "el valor del tiempo en la inversión",
                  "los sesgos del inversor (aversión a la pérdida, exceso de confianza)", "la liquidez y el colchón de emergencia",
                  "cómo se crea el dinero y qué hace un banco con el tuyo", "el tipo de cambio y ahorrar en otra moneda",
                  "los seguros y el riesgo que no se ve", "el coste hundido y saber retirarse a tiempo",
                  "los incentivos de quien te vende un producto financiero", "la oferta, la demanda y el precio de las cosas",
                  "avalar, prestar a un amigo y firmar sin leer"]),
    "ciencia": ("Ciencia", "🔬", "física, química, biología, matemáticas y experimentos",
                "un principio científico que ahora entiende y puede explicar a otro",
                ["física del día a día", "química", "biología y evolución", "matemáticas y probabilidad", "estadística que engaña",
                 "el método científico y los experimentos", "medicina experimental", "geología y clima", "óptica y sonido",
                 "energía y termodinámica", "la presión y el vacío", "la electricidad y el magnetismo",
                 "los materiales y por qué se rompen", "el calor, el frío y los cambios de estado", "la flotación y los fluidos",
                 "las medidas, las unidades y sus errores", "la genética y la herencia", "los microbios", "la radiactividad",
                 "las ondas y la resonancia", "los controles y los sesgos de un experimento", "la geometría y medir sin tocar"]),
    "historia": ("Historia", "🏛️", "episodios reales de cualquier época y lugar",
                 "un episodio que no conocía y la razón por la que salió así",
                 ["decisiones de gobernantes", "comercio y rutas", "la vida diaria de otra época", "errores que cambiaron un país",
                  "exploradores y viajes", "leyes e instituciones", "rebeliones y revoluciones", "diplomacia y engaños",
                  "impuestos y monedas", "epidemias y cómo se frenaron", "mapas, fronteras y medidas",
                  "obras públicas (acueductos, canales, murallas)", "el correo, los mensajes y la información",
                  "hambrunas, cosechas y precios", "ciudades, incendios y reconstrucciones", "calendarios y la hora",
                  "oficios que un invento cambió", "herencias y sucesiones", "piratas, corsarios y aduanas",
                  "censos, archivos y burocracia"]),
    "salud": ("Salud", "🩺", "medicina, cuerpo humano, nutrición, sueño y hábitos",
              "cómo funciona algo de su cuerpo o de su salud, contado sin dar consejos médicos dudosos",
              ["el sueño", "la nutrición y la digestión", "el corazón y el ejercicio", "el sistema inmune y las vacunas",
               "la higiene y las infecciones", "el cerebro y el dolor", "los medicamentos y el placebo", "la cirugía y la anestesia",
               "los sentidos", "las vitaminas y las carencias", "la sangre y las transfusiones", "los huesos y los músculos",
               "las hormonas", "la piel, el sol y las quemaduras", "los ensayos clínicos y cómo se sabe que algo cura",
               "el tabaco, el azúcar y otras adicciones", "el agua, la sal y la deshidratación", "los antibióticos y las resistencias",
               "la respiración y la altura", "los dientes", "la vista y las gafas", "el estrés"]),
    "tecnologia": ("Tecnología", "💻", "ingeniería, ordenadores, internet, hackers e inteligencia artificial",
                   "cómo funciona de verdad una tecnología que usa todos los días",
                   ["el cifrado y las contraseñas", "internet y las redes", "los chips y los ordenadores", "el GPS y los satélites",
                    "la seguridad informática", "la inteligencia artificial", "el software y sus fallos", "las telecomunicaciones",
                    "la ingeniería de grandes obras", "la compresión de imágenes, música y vídeo", "los buscadores y las bases de datos",
                    "los errores de redondeo y de unidades", "las baterías y la energía", "los sensores y los radares",
                    "los códigos que corrigen errores", "el engaño a las personas (ingeniería social)",
                    "los estándares (enchufes, teclados, formatos)", "las pantallas y las cámaras", "la automatización y los robots",
                    "los centros de datos y la nube", "los pagos y el dinero digital"]),
    "espacio": ("Espacio", "🚀", "astronomía, misiones espaciales y astronautas",
                "un hecho del espacio o de cómo se viaja a él que ahora entiende",
                ["las órbitas y la gravedad", "las misiones tripuladas", "las sondas y los robots", "los telescopios",
                 "vivir en el espacio", "los cohetes", "el Sol, los planetas y las lunas", "las estrellas y los agujeros negros",
                 "la reentrada y el calor", "acoplarse y maniobrar en órbita", "el impulso que da la gravedad de un planeta",
                 "hablar con una nave que está muy lejos", "los trajes y los paseos espaciales", "comer, dormir y asearse sin gravedad",
                 "los satélites y la basura espacial", "medir distancias en el cosmos", "los cometas, los asteroides y los meteoritos",
                 "la Luna: mareas, eclipses y cráteres", "los fallos de cálculo y de software en una misión",
                 "los animales y los experimentos en órbita", "buscar planetas y vida fuera", "despegar por etapas y el combustible",
                 "aterrizar en otro mundo"]),
    "crimen": ("Crimen y estafas", "🕵️", "atracos, estafadores, fugas, detectives y juicios",
               "cómo funcionaba el engaño por dentro, para reconocerlo si se lo intentan hacer",
               ["estafas y timos", "atracos", "falsificaciones", "fugas", "la investigación y las pruebas", "juicios y vacíos legales",
                "fraudes de empresa", "suplantaciones", "las pirámides y los esquemas Ponzi", "el fraude contable y cómo se descubre",
                "huellas, ADN y ciencia forense", "fraudes de arte y antigüedades", "el contrabando y las aduanas",
                "trampas en el juego, las loterías y los casinos", "el blanqueo de dinero", "los timos por correo, teléfono e internet",
                "identidades y documentos falsos", "robos sin violencia, a base de labia", "testigos, memoria y ruedas de reconocimiento",
                "seguros y siniestros fingidos"]),
    "deportes": ("Deportes", "⚽", "jugadas, reglas, récords, estrategia y entrenamiento",
                 "la estrategia, la regla o la física que hay detrás de algo que ha visto en el deporte",
                 ["tácticas", "reglas y sus huecos", "física del deporte", "entrenamiento y cuerpo", "psicología de competir",
                  "estadística y datos", "material y tecnología", "récords", "la aerodinámica y los efectos del balón",
                  "la altitud, el calor y el clima", "el arbitraje y la tecnología que lo ayuda", "el dopaje y los controles",
                  "técnicas nuevas que parecían absurdas (un salto, un saque, un estilo)", "la estrategia de carrera y el rebufo",
                  "el descanso, la comida y el peso", "los fichajes y el dinero del deporte", "los deportes de motor y su ingeniería",
                  "las rachas, la suerte y el azar", "los formatos de competición y sus incentivos", "deportes olímpicos y minoritarios"]),
    "naturaleza": ("Animales", "🦁", "animales, plantas y naturaleza",
                   "cómo resuelve un animal o una planta un problema que parece imposible",
                   ["depredadores y presas", "insectos", "el mar", "las aves y la migración", "las plantas y los hongos",
                    "animales que cooperan", "camuflaje y engaño", "sentidos que no tenemos", "animales que usan herramientas",
                    "aguantar el frío y el calor", "venenos y defensas químicas", "parásitos", "orientarse y navegar",
                    "construir (nidos, presas, termiteros)", "el cortejo y las señales", "especies invasoras y equilibrios rotos",
                    "la vida en las profundidades y a oscuras", "la vida en el desierto", "comunicarse (cantos, bailes, olores)",
                    "regenerarse, dormir e hibernar"]),
    "inventos": ("Inventos", "💡", "inventores, patentes y objetos con una historia detrás",
                 "por qué un objeto corriente es como es y el problema que resolvía",
                 ["objetos de casa", "transporte", "materiales", "inventos por accidente", "patentes y peleas por ellas",
                  "herramientas", "comida y conservación", "medición y relojes", "la ropa y sus cierres",
                  "la escritura, el papel y la imprenta", "la luz y la electricidad en casa", "el frío y el calor (neveras, estufas)",
                  "la seguridad (cerraduras, cinturones, cascos)", "los envases y el embalaje", "la música y el sonido grabado",
                  "la fotografía y las imágenes", "inventos que su inventor no supo vender", "formatos que ganaron sin ser el mejor",
                  "la limpieza y la higiene", "juguetes y juegos", "el dinero y sus máquinas (cajeros, códigos de barras)"]),
    "mente": ("Psicología", "🧠", "psicología, sesgos, persuasión y experimentos sociales",
              "un sesgo o un efecto de la mente que ahora reconoce en sí mismo",
              ["sesgos al decidir", "la memoria", "la persuasión y la publicidad", "la presión del grupo", "los hábitos",
               "la percepción", "la motivación", "la negociación", "la atención y lo que no vemos",
               "las recompensas que salen al revés", "la obediencia y la autoridad", "el ancla y los precios",
               "la aversión a la pérdida", "el exceso de confianza y los expertos", "las expectativas y el placebo",
               "las primeras impresiones y los estereotipos", "la fuerza de voluntad y la tentación", "decidir en grupo",
               "aprender y practicar", "el miedo y el riesgo mal medido", "los patrones que vemos donde solo hay azar"]),
    "guerra": ("Guerra", "⚔️", "estrategia militar, espías, engaños y batallas",
               "la idea de estrategia que decidió el resultado, y que vale fuera de la guerra",
               ["engaños y señuelos", "espionaje y códigos", "logística", "asedios y fortificaciones", "la guerra en el mar",
                "la guerra en el aire", "estrategia contra un enemigo mayor", "inventos militares", "el clima y el terreno",
                "los mapas, la información y el reconocimiento", "la propaganda y la guerra psicológica",
                "la medicina y la higiene en campaña", "los mensajes y las comunicaciones", "el camuflaje",
                "los bloqueos y la economía de guerra", "la estadística aplicada a la guerra", "la guerra de guerrillas",
                "los errores de mando", "los animales en la guerra", "la disuasión y los faroles"]),
    # El segundo formato (el dueño, 07-12-2026): cómo funciona una máquina militar, en inglés, con la receta de
    # formato/COMO-FUNCIONA.md. Historia y curiosidades técnicas a nivel de museo: nada de munición, explosivos ni cómo
    # fabricar o modificar un arma (§ 7 de esa biblia).
    "militar": ("Militar · cómo funciona", "🪖", "cómo funcionan tanques, armas, aviones y barcos históricos, sobre todo de la "
                "Segunda Guerra Mundial, y sus curiosidades de ingeniería",
                "por qué una máquina militar histórica tenía una pieza o una forma rara, y el problema de ingeniería que resolvía",
                ["las orugas, las ruedas y la suspensión de los tanques", "el blindaje inclinado y las formas raras de los cascos de tanque",
                 "las torretas: cómo giran, cómo se apuntan y cómo se ve desde dentro", "los periscopios y las mirillas",
                 "los motores, las transmisiones y cómo se arrancaba un tanque en invierno",
                 "la refrigeración de las ametralladoras (agua, aire, cañones de recambio)",
                 "los cerrojos y las acciones de los fusiles históricos, explicados por fuera",
                 "el retroceso de los cañones y cómo se frena", "los aviones de hélice: disparar a través de la hélice, sincronizar",
                 "los trenes de aterrizaje, las alas plegables y los portaaviones", "los submarinos: cómo se sumergen y cómo respiran",
                 "los acorazados: telémetros, torres y cómo se apuntaba en el mar",
                 "los vehículos raros (anfibios, tanques que flotan, motos con oruga)",
                 "el camuflaje y los trucos visuales de los vehículos", "las radios, los teléfonos de campaña y las antenas",
                 "los cascos, los chalecos y la protección del soldado", "los puentes, los ingenieros y cruzar ríos con tanques",
                 "las fortificaciones: búnkeres, dientes de dragón, la línea Maginot",
                 "las máquinas de descifrar y los códigos (Enigma, Bombe)", "los paracaídas, los planeadores y el material lanzado desde el aire",
                 "los jeeps, los camiones y la logística sobre ruedas", "los inventos de la Primera Guerra Mundial (el primer tanque, las máscaras de gas)",
                 "los hidroaviones y los dirigibles", "los cañones antiaéreos y los radares de la época"]),
    # El tercer formato (el dueño, 22-12-2026), con la receta de formato/QUE-PASARIA.md
    "simulacion": ("Militar · ¿qué pasaría si…?", "⏱️", "apuros y pruebas simulados en 3D con máquinas militares históricas: ¿saldrías "
                   "vivo?, ¿aguantaría?, ¿cuál llega?",
                   "por qué lo que harías por instinto es justo lo que no funciona, y la física que decide",
                   ["quedarse atrapado dentro de una máquina (tanque, submarino, avión, búnker)", "el agua: hundirse, flotar, salir",
                    "el hielo y el frío extremo", "el barro, la nieve y la arena: quién se hunde y quién no",
                    "caer desde muy alto y frenar", "la velocidad: quién escapa de algo que le persigue (una avalancha, una ola, una presa rota)",
                    "el peso: puentes, techos y suelos que aguantan o no", "el calor, el fuego y el humo, vistos desde fuera",
                    "la falta de aire y la altura", "el ruido, la vibración y las fuerzas G", "chocar: contra un árbol, un muro, otro vehículo",
                    "empujar, arrastrar y remolcar: quién puede con qué", "ver y esconderse: a qué distancia te encuentran",
                    "frenar a tiempo: distancias y pendientes", "quedarse sin motor, sin luz o sin radio en el peor sitio",
                    "subir y bajar: rampas, escalones, zanjas y taludes", "lo muy pequeño contra lo muy grande",
                    "el equilibrio: volcar, cabecear y quedarse colgando", "las tormentas, las olas y el viento",
                    "los paracaídas, los planeadores y saltar de un avión", "llegar antes de que se acabe algo (combustible, luz, marea)"]),
    # Casos reales con dos o tres salidas (el dueño, 25-12-2026), para un canal nuevo: formato/VIDA-O-MUERTE.md
    "supervivencia": ("Vida o muerte", "🆘", "casos reales de gente corriente que tuvo segundos o minutos para decidir, y se salvó haciendo "
                      "lo que parecía una locura",
                      "qué haría él, qué hizo quien se salvó de verdad, y por qué funcionó",
                      ["osos, lobos y pumas en el monte", "tiburones, cocodrilos e hipopótamos", "leones, elefantes y otros animales de la sabana",
                       "serpientes, abejas y animales pequeños que matan", "incendios forestales", "incendios en edificios y túneles",
                       "aludes y grietas de glaciar", "perderse en la nieve o en una ventisca", "caer al agua helada o romper el hielo de un lago",
                       "a la deriva en el mar", "naufragios y barcos que se hunden", "corrientes de resaca, riadas y presas que revientan",
                       "aviones en apuros: pilotos, pasajeros y aterrizajes imposibles", "caídas desde muy alto", "ascensores, teleféricos y trenes sin freno",
                       "coches: al agua, sin frenos o colgando de un puente", "terremotos y edificios que se caen", "tsunamis, tornados y rayos",
                       "volcanes, lava y gases", "minas y cuevas: atrapados bajo tierra", "desiertos: sin agua y sin rumbo",
                       "montañas: cuerdas, paredes y noches a la intemperie", "el espacio y la alta mar: cuando falla la nave", "globos, paracaídas y alas delta"]),
    # Monstruos propios (el dueño, 25-12-2026): formato/SOBREVIVIRIAS.md. Ficción: se inventa todo menos la física de la calle
    "monstruos": ("¿Sobrevivirías?", "👾", "ficción: un monstruo inventado con un solo poder, tres salidas, y dos matan",
                  "qué habría elegido, y por qué la salida estaba en la primera frase",
                  ["una nave o una estación espacial", "una casa de noche, con un corte de luz", "un pueblo donde nadie habla", "un ascensor parado entre dos pisos",
                   "un supermercado cerrado, de madrugada", "un barco a la deriva", "un hotel vacío en la nieve", "una biblioteca o un museo de noche", "un túnel o un metro vacío",
                   "un camping en el bosque", "un parque de atracciones cerrado", "una mina o una cueva", "un hospital o un laboratorio abandonado", "un coche en mitad de una carretera",
                   "un faro", "una isla que no sale en el mapa", "una lavandería que no cierra", "una oficina en el último turno", "un tren de noche", "una piscina cubierta, con la luz apagada",
                   "un colegio en vacaciones", "un desierto con una sola gasolinera"]),
}
# El formato de cada nicho: si no está aquí, «historia» (formato/BIBLIA.md). El panel lo pasa al encargo (--formato).
FORMATO_NICHO = {"militar": "como-funciona", "simulacion": "que-pasaria", "supervivencia": "que-pasaria", "monstruos": "que-pasaria"}
# El nicho «sorpresa» solo sale de los del formato de siempre: uno de otro formato se elige a propósito
SORPRESA = [k for k in NICHOS if k not in FORMATO_NICHO]
# Un empujón para que dos ideas seguidas no salgan del mismo sitio ni con la misma clase de protagonista. Todos caben en
# cualquier nicho; va detrás de «que sea una historia …» y es solo una sugerencia («si te sirve»).
ANGULOS = ["de antes de 1900", "de la primera mitad del siglo XX", "de los años 50 a 80", "de los últimos treinta años",
           "de Asia", "de América Latina", "de África o de Oriente Medio", "de Europa del Este o de Rusia", "de Oceanía",
           "de un país pequeño", "de una ciudad pequeña o de un pueblo", "protagonizada por una mujer",
           "protagonizada por alguien que no era del oficio (un aficionado, un forastero)",
           "protagonizada por alguien muy joven o de poco rango", "con un grupo de protagonista (una tripulación, un pueblo, un equipo)",
           "con una gran empresa o una institución enfrente", "en la que quien se oponía era su jefe, su socio o su familia",
           "que se decidió en un juicio, un concurso o una apuesta", "que empezó con un error o un accidente",
           "que pasó en el mar, en una mina, en una fábrica o en el campo"]
# y, en los nichos donde cabe una historia antigua, las épocas de siempre
ANGULOS_ANTIGUOS = ["de la Antigüedad", "de la Edad Media", "de los siglos XVI a XVIII", "del siglo XIX"]
CON_PASADO = {"finanzas", "ciencia", "historia", "salud", "crimen", "inventos", "guerra"}
# los empujones del formato «como-funciona»: de qué época o de qué lado sale la máquina
ANGULOS_MAQUINA = ["alemana", "soviética", "estadounidense", "británica", "francesa", "italiana", "japonesa",
                   "de un país pequeño (Suecia, Checoslovaquia, Finlandia, Polonia…)", "de la Primera Guerra Mundial",
                   "de antes de 1914", "de la posguerra (1945-1960)", "un prototipo o una rareza que se fabricó poco",
                   "del mar", "del aire", "de tierra"]

# y los de «que-pasaria»: la forma (§ 2 de su biblia)
ANGULOS_SIMULA = ["un apuro en segunda persona (tú estás dentro)", "una escalera: la misma prueba con tres o cuatro cada vez mejores",
                  "una apuesta: tres opciones, A, B y C, y gana la que casi nadie elegiría"]
# y los de «Vida o muerte»: por dónde se entra en el caso
ANGULOS_VIDA = ["una persona sola con dos salidas, y elige la que parece un suicidio", "una persona con tres salidas (A, B y C), y las dos evidentes matan",
                "un grupo que hace lo contrario de lo que le dice el jefe o el instinto", "alguien sin experiencia que recuerda una sola cosa que había oído",
                "alguien del oficio que rompe la regla de su oficio", "un caso muy poco conocido fuera de su país"]
# y los de «¿Sobrevivirías?»: el poder del monstruo (el encargo pide además el final)
ANGULOS_MONSTRUO = ["caza por un solo sentido (el olfato, el oído, el calor, la vibración del suelo)", "solo se mueve en una condición (a oscuras, cuando nadie habla, si corres)",
                    "imita algo (una voz, un objeto, a alguien que conoces)", "es lentísimo, pero no se para nunca", "cambia de regla a mitad del vídeo, y se podía ver venir",
                    "no quiere matarte: quiere otra cosa, y hay que averiguar cuál"]
# la línea de la ficha con la que `competencia.py` busca si ya está hecha
BUSCA = """busca: (seis búsquedas de YouTube, en el idioma del vídeo, con las que saldría un short viral que cuente esto mismo, de 3 a 8 palabras y
separadas por punto y coma: una con el nombre y cinco sin él, como lo diría un título, cada una con otras palabras)"""
IDEAS_TIRADAS = 2                 # las que se tiran por muy vistas antes de dar la siguiente tal cual, con su aviso

_cerrojo = threading.Semaphore(4)          # cuatro a la vez; las demás esperan su turno (cada una es un CLI de Claude)
_cerrojo_barajas = threading.Lock()
_cerrojo_registro = threading.Lock()


def lista() -> list[dict]:
    return [{"clave": k, "nombre": x[0], "emoji": x[1], "formato": FORMATO_NICHO.get(k, "historia")} for k, x in NICHOS.items()]


def formato_por_nombre(nombre: str) -> str:
    """El formato del nicho que manda el panel al crear un vídeo (manda el nombre que se ve, no la clave)."""
    n = (nombre or "").strip().lower()
    for k, x in NICHOS.items():
        if n in (k, x[0].lower()):
            return FORMATO_NICHO.get(k, "historia")
    return "historia"


def _receta(nicho: str = "") -> str:
    """§ 3.1 y § 3.2 de la biblia del formato del nicho, sin lo que apunta al material de estudio privado."""
    if nicho == "monstruos":
        texto = MONSTRUOS.read_text(encoding="utf-8") if MONSTRUOS.is_file() else ""
        m = re.search(r"## 1\..*?(?=## 4\.)", texto, re.S)
        return m.group(0).strip() if m else ""
    if nicho == "supervivencia":
        texto = VIDA.read_text(encoding="utf-8") if VIDA.is_file() else ""
        m = re.search(r"## 1\..*?(?=## 4\.)", texto, re.S)
        return m.group(0).strip() if m else ""
    biblia = {"como-funciona": COMO_FUNCIONA, "que-pasaria": QUE_PASARIA}.get(FORMATO_NICHO.get(nicho), BIBLIA)
    texto = biblia.read_text(encoding="utf-8") if biblia.is_file() else ""
    m = re.search(r"### 3\.1.*?(?=### 3\.3)", texto, re.S)
    trozo = m.group(0) if m else ""
    return "\n".join(l for l in trozo.splitlines() if "referencias/" not in l).strip()


# ------------------------------------------------------------------------------------------------ las barajas

def _saca(baraja: str, cartas: list[str]) -> str:
    """La siguiente carta de una baraja guardada en disco: salen todas, en un orden al azar propio de esta instalación, antes
    de que se repita ninguna. Al acabarse se baraja de nuevo, sin empezar por la última que salió."""
    with _cerrojo_barajas:
        todas = lee_json(BARAJAS, {})
        if not isinstance(todas, dict):
            todas = {}
        b = todas.get(baraja)
        if not isinstance(b, dict):
            b = {}
        quedan = [c for c in (b.get("quedan") or []) if c in cartas]
        if not quedan:
            quedan = random.sample(cartas, len(cartas))
            if len(quedan) > 1 and quedan[0] == b.get("ultima"):
                quedan.append(quedan.pop(0))
        carta = quedan.pop(0)
        todas[baraja] = {"quedan": quedan, "ultima": carta}
        try:
            escribe_json(BARAJAS, todas)
        except OSError:
            pass                                   # sin disco, al menos esta carta ha salido al azar
        return carta


def _angulos(nicho: str) -> list[str]:
    if nicho == "monstruos":
        return ANGULOS_MONSTRUO
    if nicho == "supervivencia":
        return ANGULOS_VIDA
    if FORMATO_NICHO.get(nicho) == "como-funciona":
        return ANGULOS_MAQUINA
    if FORMATO_NICHO.get(nicho) == "que-pasaria":
        return ANGULOS_SIMULA
    return ANGULOS + (ANGULOS_ANTIGUOS if nicho in CON_PASADO else [])


# ------------------------------------------------------------------------------------------------ la memoria

_VACIAS = {"el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al", "y", "e", "o", "en", "con", "por", "para",
           "que", "su", "sus", "se", "the", "a", "an", "of", "and", "le", "les", "der", "die", "das", "des", "du", "il", "lo",
           "como", "cuando", "donde", "desde", "hasta", "entre", "sobre", "tras", "ante", "este", "esta", "esos", "esas", "mas"}
_PARTICULAS = {"de", "del", "la", "las", "los", "von", "van", "der", "den", "da", "di", "do", "dos", "du", "le", "al", "el",
               "bin", "ibn", "ben", "y", "e", "mac", "st", "san", "santa"}


def _norma(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _palabras(texto: str) -> set[str]:
    return {p for p in _norma(texto).split() if len(p) >= 4 and p not in _VACIAS}


def _apellidos(protagonista: str) -> set[str]:
    """Los apellidos de quienes protagonizan, si son personas con nombre y apellido («el físico Robert H. Goddard» →
    goddard; «Lazzaro Spallanzani y Donald Griffin» → los dos). De un grupo o de alguien sin nombre («unos artilleros
    israelíes») no sale nada: ahí se compara el suceso."""
    salida: set[str] = set()
    racha: list[str] = []

    def cierra():
        if len(racha) >= 2:
            salida.add(_norma(racha[-1]))
        racha.clear()

    for trozo in re.split(r"([,;:()«»\"&/]|\s+)", protagonista or ""):
        p = trozo.strip()
        if not p:
            continue
        n = _norma(p)
        if p in ",;:()«»\"":                       # tras una coma o un paréntesis ya no hay nombre: es quién era
            break
        if p in "&/" or n in ("y", "e", "and"):
            cierra()
        elif p[:1].isupper() and n and n not in _VACIAS:
            racha.append(p)
        elif racha and n in _PARTICULAS:
            continue                               # «de», «von»: el nombre sigue
        else:
            cierra()
    cierra()
    return salida


def _historia(evitar: list[str]) -> list[dict]:
    """Lo ya propuesto o hecho en esta instalación, de lo más viejo a lo más nuevo: las ideas que ha dado el generador (con su
    ficha) y los textos que manda el panel (lo que cuentan los vídeos que hay y las ideas a medio escribir)."""
    hist = []
    for f in lineas_json(REGISTRO):
        ficha = f.get("ficha")
        if not isinstance(ficha, dict):
            ficha = {}
        if f.get("idea") or ficha:
            hist.append({"nicho": f.get("nicho") or "", "texto": str(f.get("idea") or ""),
                         "protagonista": str(ficha.get("protagonista") or ""), "suceso": str(ficha.get("suceso") or ""),
                         "mecanismo": str(ficha.get("mecanismo") or "")})
    vistos = {_norma(h["texto"])[:70] for h in hist if h["texto"]}
    for t in evitar or []:
        t = re.sub(r"\s+", " ", str(t or "")).strip()
        if t and _norma(t)[:70] not in vistos:
            vistos.add(_norma(t)[:70])
            hist.append({"nicho": "", "texto": t, "protagonista": "", "suceso": "", "mecanismo": ""})
    return hist


def _hechas(hist: list[dict], nicho: str, tope: int = 120) -> str:
    """La lista de «ya hechas» que lee el modelo: primero las del mismo nicho, de la más nueva a la más vieja."""
    orden = [h for h in reversed(hist) if h["nicho"] == nicho] + [h for h in reversed(hist) if h["nicho"] != nicho]
    lineas = []
    for h in orden[:tope]:
        if h["protagonista"] or h["suceso"]:
            lineas.append(f"- {h['protagonista'] or 'sin nombre'}: {h['suceso']}" + (f" ({h['mecanismo']})" if h["mecanismo"] else ""))
        else:
            lineas.append("- " + h["texto"][:240])
    return "\n".join(lineas) or "- (ninguna)"


def _repite(ficha: dict, hist: list[dict]) -> dict | None:
    """¿Cuenta lo mismo que una anterior? Sin modelo: el mismo apellido, o un suceso dicho casi con las mismas palabras."""
    apellidos = _apellidos(ficha.get("protagonista") or "")
    suceso = _palabras(ficha.get("suceso") or "")
    for h in hist:
        if h["protagonista"] or h["suceso"]:
            if apellidos & _apellidos(h["protagonista"]):
                return h
            otro = _palabras(h["suceso"])
            if suceso and otro and len(suceso & otro) / len(suceso | otro) >= 0.5:
                return h
        elif {a for a in apellidos if len(a) >= 5} & set(_norma(h["texto"]).split()):
            return h
    return None


def de_videos(carpetas: list[Path] | None = None) -> list[str]:
    """Lo que cuentan los vídeos de esta instalación, también los de la papelera (si se borró, no se quiere otra vez): la idea
    del encargo o, si se hizo con solo un nicho o un enlace, el principio de su guion."""
    if carpetas is None:
        carpetas = [d for raiz in (VIDEOS, DATOS / "papelera") if raiz.is_dir() for d in raiz.iterdir() if d.is_dir()]
    salida = []
    for v in carpetas:
        e = lee_json(v / "encargo.json", {}) or {}
        idea = str(e.get("idea") or "").strip()
        if len(idea) < 60:
            try:
                idea = (idea + " " + (v / "guion.txt").read_text(encoding="utf-8", errors="replace")[:400]).strip()
            except OSError:
                pass
        if idea:
            salida.append(re.sub(r"\s+", " ", idea)[:300])
    return salida


# ------------------------------------------------------------------------------------------------ el encargo

def _pista_texto(pista: dict | None) -> str:
    """Lo que dicen los datos del tema de hoy: una secuela de un ganador del canal o un tema con demanda probada."""
    if not pista:
        return ""
    if pista.get("tipo") == "secuela":
        return (f"""
HOY ES UNA SECUELA. Este short del canal funcionó {pista['veces']} veces mejor que la media del canal ({pista['vistas']:,}
visitas frente a {pista['mediana']:,}): «{pista['titulo']}». Propón otro de LA MISMA FAMILIA: la misma clase de TRUCO
(lo que hace que suene imposible: allí, meter algo inesperado en la máquina para que funcione), contado igual de directo,
pero con otro protagonista (no el mismo, ni una variante suya). La misma época, el mismo país o el mismo tipo de arma NO
hacen familia: la cota de malla de los tanquistas, secuela de la Maxim por ser de la misma guerra, se quedó en 1.900
visitas. Olvida el tema que toca hoy si no encaja con eso.
""")
    e = pista.get("ejemplo") or {}
    return (f"""
EL TEMA DE HOY SALE DE DATOS: «{pista['protagonista']}» ({pista.get('rareza') or 'con su rareza'}). Tiene público probado
en YouTube: el vídeo más visto sobre él, «{e.get('titulo', '')}», lleva {int(e.get('vistas') or 0):,} visitas. Úsalo antes
que el tema que toca hoy, siempre que cumpla la receta y la prueba del primer plano; si no la cumple o no es verdad, elige
otro protagonista de la misma familia y del mismo interés.
""")


PRIMER_PLANO = """La prueba del primer plano, para las seis candidatas: la rareza se tiene que poder ENSEÑAR en el primer segundo,
en primer plano y sin texto (una pieza o una forma rara, un cuerpo haciendo algo imposible), y entenderse sin saber nada del
tema. Si para entenderla hace falta saber qué es la máquina o el animal, o la rareza solo se puede contar, descártala."""


def _prompt_maquina(nicho: str, idioma: str, hist: list[dict], tema: str, angulo: str, numero: int,
                    repetida: dict | None = None, pista: dict | None = None) -> str:
    """El encargo del formato «como-funciona» (formato/COMO-FUNCIONA.md): una máquina concreta, su rareza y su mecanismo."""
    nombre, _, deque, se_lleva, _temas = NICHOS[nicho]
    lengua = IDIOMAS.get(idioma, {}).get("guion") or "inglés americano"
    otra_vez = ""
    if repetida:
        otra_vez = (f"\nLa que acabas de proponer ({repetida.get('protagonista') or 'esa'}: {repetida.get('suceso') or ''}) "
                    "ya está hecha: tiene que ser otra máquina, o la misma con otra rareza que no se parezca.\n")
    return f"""Propón UNA idea para un short animado en 3D de unos 33 segundos para un canal de «{nombre}» ({deque}).

El formato no cuenta una historia: explica CÓMO FUNCIONA una sola cosa de una sola máquina real, con una rareza que engancha
y un «clac» al final. Quien lo vea tiene que llevarse {se_lleva}.

Para repartir los temas, hoy toca «{tema}». Si te sirve, que la máquina sea {angulo}; si no, de donde encaje.
{_pista_texto(pista)}
Tiene que ser REAL y comprobable en fuentes públicas (museos, manuales de la época, historiadores): si no estás seguro de
cómo funcionaba de verdad o en qué versión, descártala. Poco conocida para el gran público, y que se pueda dibujar: piezas
que se mueven y se ven. Y dentro de estos límites, sin excepción: historia y curiosidad técnica a nivel de museo; nada de
munición, espoletas, minas ni explosivos por dentro; nada que sirva para fabricar, reparar, modificar o mejorar un arma;
nada de armas en servicio hoy salvo curiosidades muy conocidas; sin glorificar la guerra ni a un bando.

La receta del formato:

<receta>
{_receta(nicho)}
</receta>

Estas ya están hechas. No repitas ninguna, ni la misma máquina con la misma rareza:
{_hechas(hist, nicho)}
{otra_vez}
{PRIMER_PLANO}

Cómo se elige, para que no salga siempre la primera que viene a la cabeza:
1. Apunta {CANDIDATAS} candidatas distintas entre sí (otra máquina y, si puede ser, otro país o tipo), una por línea y en
   menos de 15 palabras: la máquina con su versión y la rareza. Las {CANDIDATAS} tienen que cumplir las cuatro cosas de la receta.
2. Desarrolla la número {numero}. Si al escribirla ves que le falta alguna de las cuatro cosas, que pisa los límites o que no
   estás seguro de que sea verdad, pasa a la siguiente de la lista.

Escribe en {lengua}. Devuelve exactamente estos tres bloques, con sus tres etiquetas tal cual, sin markdown y sin explicar
lo que haces:

CANDIDATAS
(las {CANDIDATAS}, numeradas)
IDEA
(sin título y sin comillas: primero el gancho, una frase de 4 a 10 palabras que afirma la rareza; luego, en un solo párrafo
de 3 a 5 frases, lo que está en juego (una consecuencia física que se ve), el mecanismo en pasos que se ven, el giro que lo
convierte de error en solución y el clac final. Sin frase de ficha («It's a … from …»): la máquina y su versión van dentro
del gancho o de una frase del mecanismo, el año no hace falta. Como mucho 100 palabras)
FICHA
protagonista: (la máquina, con su modelo y versión)
suceso: (la rareza, en menos de 14 palabras)
mecanismo: (la pieza o el principio que lo resuelve, en menos de 7 palabras)
primer plano: (lo que se ve en el primer segundo, sin texto, en menos de 15 palabras)
{BUSCA}"""


def _prompt_simula(nicho: str, idioma: str, hist: list[dict], tema: str, angulo: str, numero: int,
                   repetida: dict | None = None, pista: dict | None = None) -> str:
    """El encargo del formato «que-pasaria» (formato/QUE-PASARIA.md): un apuro o una prueba, su número y lo que da la vuelta."""
    nombre, _, deque, se_lleva, _temas = NICHOS[nicho]
    lengua = IDIOMAS.get(idioma, {}).get("guion") or "inglés americano"
    otra_vez = ""
    if repetida:
        otra_vez = (f"\nLa que acabas de proponer ({repetida.get('protagonista') or 'esa'}: {repetida.get('suceso') or ''}) "
                    "ya está hecha: tiene que ser otro apuro u otra prueba.\n")
    return f"""Propón UNA idea para un short de unos 33 segundos que es una simulación en 3D, para un canal de «{nombre}» ({deque}).

La situación se inventa («what if»); la física, las medidas y las máquinas son de verdad. Quien lo vea tiene que llevarse {se_lleva}.

Hoy toca «{tema}», y la forma: {angulo}. Si el tema no da para esa forma, cambia el tema antes que la forma.
{_pista_texto(pista)}
Tiene que poder calcularse con datos públicos (dos fuentes) y entenderlo alguien que no sabe nada de tanques. Límites, sin
excepción: nadie muere ni sufre en pantalla; nada que se pueda imitar en casa; nada de munición, espoletas, minas ni explosivos por
dentro ni de cómo hacer más daño; nada de guerras de hoy; sin glorificar a un bando.

La receta del formato:

<receta>
{_receta(nicho)}
</receta>

Estas ya están hechas. No repitas ninguna:
{_hechas(hist, nicho)}
{otra_vez}
{PRIMER_PLANO}

Cómo se elige, para que no salga siempre la primera que viene a la cabeza:
1. Apunta {CANDIDATAS} candidatas distintas entre sí, una por línea y en menos de 15 palabras: el apuro o la prueba, y el número que
   se mueve. Las {CANDIDATAS} tienen que cumplir las cuatro cosas de la receta.
2. Desarrolla la número {numero}. Si al escribirla ves que le falta alguna, que pisa los límites o que no estás seguro de la física,
   pasa a la siguiente de la lista.

Escribe en {lengua}. Devuelve exactamente estos tres bloques, con sus tres etiquetas tal cual, sin markdown y sin explicar
lo que haces:

CANDIDATAS
(las {CANDIDATAS}, numeradas)
IDEA
(sin título y sin comillas: primero la primera frase del vídeo, de 4 a 9 palabras; luego, en un solo párrafo de 3 a 5 frases: la
forma, el número que está siempre en pantalla y de cuánto a cuánto va, lo que haría cualquiera y por qué falla, la salida o el orden
de las pruebas y quién gana, y lo que nadie espera al final. Como mucho 110 palabras)
FICHA
protagonista: (la máquina o el sitio, con su modelo)
suceso: (el apuro o la prueba, en menos de 14 palabras)
mecanismo: (la física que decide, en menos de 7 palabras)
primer plano: (lo que se ve en el primer segundo, sin texto, en menos de 15 palabras)
{BUSCA}"""


def _prompt_vida(nicho: str, idioma: str, hist: list[dict], tema: str, angulo: str, numero: int,
                 repetida: dict | None = None, pista: dict | None = None) -> str:
    """El encargo de «Vida o muerte» (formato/VIDA-O-MUERTE.md): un caso real, dos o tres salidas y la que nadie elegiría."""
    nombre, _, deque, se_lleva, _temas = NICHOS[nicho]
    lengua = IDIOMAS.get(idioma, {}).get("guion") or "inglés americano"
    otra_vez = ""
    if repetida:
        otra_vez = (f"\nLa que acabas de proponer ({repetida.get('protagonista') or 'esa'}: {repetida.get('suceso') or ''}) "
                    "ya está hecha o muy vista: tiene que ser otro caso, menos contado, con otra salida.\n")
    return f"""Propón UNA idea para un short animado en 3D de unos 35 segundos para un canal de «{nombre}» ({deque}).

Es un caso REAL. Quien lo ve tiene que decidir qué haría antes de saber qué pasó, y llevarse {se_lleva}.

Hoy toca «{tema}», y la forma: {angulo}. Si el tema no da un caso bueno, otro del mismo canal.
{_pista_texto(pista)}
Comprobable en fuentes públicas: si no estás seguro de quién fue, dónde y cuándo, descártalo. **Huye de los casos que cuenta todo el
mundo** (la chica que cayó de un avión en la selva, el del brazo atrapado, los del avión de los Andes…): con cinco shorts virales de lo mismo, no se hace.

La receta del nicho, con lo que queda fuera:

<receta>
{_receta(nicho)}
</receta>

Estas ya están hechas o descartadas. No repitas ninguna:
{_hechas(hist, nicho)}
{otra_vez}
{PRIMER_PLANO}

Cómo se elige, para que no salga siempre la primera que viene a la cabeza:
1. Apunta {CANDIDATAS} candidatas distintas entre sí (otro peligro, otro sitio, otra época), una por línea y en menos de 15 palabras:
   quién, qué peligro, qué hizo. Las {CANDIDATAS} tienen que cumplir la receta.
2. Desarrolla la número {numero}. Si al escribirla ves que incumple algo o no estás seguro de que sea verdad, pasa a la siguiente.

Escribe en {lengua}. Devuelve exactamente estos tres bloques, con sus tres etiquetas tal cual, sin markdown y sin explicar
lo que haces:

CANDIDATAS
(las {CANDIDATAS}, numeradas)
IDEA
(sin título y sin comillas: primero la primera frase del vídeo, de 4 a 11 palabras: alguien haciendo algo que parece una locura, sin
decir por qué; luego, en un solo párrafo de 4 a 6 frases: el peligro y el tiempo que hay, lo que haría cualquiera y por qué mata, las salidas A
y B (y C), la que eligió y por qué funciona, cómo acaba, y quién fue, dónde y en qué año. Como mucho 120 palabras)
FICHA
protagonista: (nombre y apellido; si fue un grupo, cuál)
suceso: (qué pasó, dónde y en qué año, en menos de 14 palabras)
mecanismo: (por qué funcionó, en menos de 7 palabras)
primer plano: (lo que se ve en el primer segundo, sin texto, en menos de 15 palabras)
{BUSCA}"""


def _prompt_monstruo(nicho: str, idioma: str, hist: list[dict], tema: str, angulo: str, numero: int, repetida: dict | None = None) -> str:
    """El encargo de «¿Sobrevivirías?» (formato/SOBREVIVIRIAS.md): un monstruo inventado, su regla, tres salidas y dos muertes."""
    nombre, _, deque, se_lleva, _temas = NICHOS[nicho]
    lengua = IDIOMAS.get(idioma, {}).get("guion") or "inglés americano"
    otra_vez = (f"\nLa que acabas de proponer ({repetida.get('protagonista') or 'esa'}: {repetida.get('suceso') or ''}) ya está hecha o muy vista: otra, con otro poder.\n"
                if repetida else "")
    return f"""Inventa UNA idea para un short animado en 3D de unos 35 segundos para un canal de «{nombre}» ({deque}).

Es ficción y es original: ni el monstruo, ni la escena, ni el nombre pueden recordar a una película, serie, libro, juego o leyenda de internet. Se puede
partir de una idea general («caza por el oído»), nunca de una criatura que exista. Quien lo ve se lleva {se_lleva}.

Hoy toca, de sitio, «{tema}», y de poder: {angulo}. Si no sale nada bueno, otro sitio.

La receta:

<receta>
{_receta(nicho)}
</receta>

Estas ya están hechas o descartadas. No repitas ninguna ni su poder:
{_hechas(hist, nicho)}
{otra_vez}
{PRIMER_PLANO}

Cómo se elige, para que no salga siempre la primera que viene a la cabeza:
1. Apunta {CANDIDATAS} candidatas distintas entre sí (otro poder, otro sitio, otra salida), una por línea y en menos de 15 palabras.
2. Desarrolla la número {numero}. Si al escribirla ves que se parece a algo que existe, o que la salida no se deduce de la primera frase, pasa a la siguiente.

Escribe en {lengua}. Devuelve exactamente estos tres bloques, con sus tres etiquetas tal cual, sin markdown y sin explicar
lo que haces:

CANDIDATAS
(las {CANDIDATAS}, numeradas)
IDEA
(sin título y sin comillas: primero la primera frase del vídeo, de 4 a 12 palabras: qué puede y qué no puede el monstruo; luego, en un solo párrafo: cómo es,
dónde estás, las salidas A, B y C, por qué dos matan y una salva, y cómo acaba: serie, suelto o bucle. Como mucho 130 palabras)
FICHA
protagonista: (el monstruo, con un nombre interno inventado)
suceso: (dónde y qué quiere, en menos de 14 palabras)
mecanismo: (su poder y su debilidad, en menos de 9 palabras)
primer plano: (lo que se ve en el primer segundo, sin texto, en menos de 15 palabras)
{BUSCA}"""


def _prompt(nicho: str, idioma: str, hist: list[dict], tema: str, angulo: str, numero: int, repetida: dict | None = None,
            pista: dict | None = None) -> str:
    if nicho == "monstruos":
        return _prompt_monstruo(nicho, idioma, hist, tema, angulo, numero, repetida)
    if nicho == "supervivencia":
        return _prompt_vida(nicho, idioma, hist, tema, angulo, numero, repetida, pista)
    if FORMATO_NICHO.get(nicho) == "que-pasaria":
        return _prompt_simula(nicho, idioma, hist, tema, angulo, numero, repetida, pista)
    if FORMATO_NICHO.get(nicho) == "como-funciona":
        return _prompt_maquina(nicho, idioma, hist, tema, angulo, numero, repetida, pista)
    nombre, _, deque, se_lleva, _temas = NICHOS[nicho]
    lengua = IDIOMAS.get(idioma, {}).get("guion") or "español de España"
    otra_vez = ""
    if repetida:
        otra_vez = (f"\nLa que acabas de proponer ({repetida.get('protagonista') or 'esa'}: {repetida.get('suceso') or ''}) "
                    "ya está hecha: tiene que ser otra historia, con otro protagonista.\n")
    return f"""Propón UNA idea para un short animado narrado de unos 35 segundos para un canal de «{nombre}» ({deque}).

Lo que manda es el canal: quien lo vea tiene que llevarse {se_lleva}. La historia es el vehículo, no el tema: si solo roza
el nicho (pasa por allí, pero al acabar no se ha aprendido nada de «{nombre}»), no vale; busca otra. El mecanismo que
explica la historia (el punto 3 de la receta) tiene que ser precisamente esa idea del canal.

Para repartir los temas, hoy toca «{tema}»: busca historias reales que lo enseñen. Si no encuentras buenas de ese tema,
otras del mismo canal. Si te sirve, que sea una historia {angulo}; si no, de donde encaje.
{_pista_texto(pista)}
La historia tiene que ser REAL y comprobable en fuentes públicas (nada inventado ni dudoso: si no estás seguro de quién lo
hizo, dónde y cuándo, descártala), poco conocida para el gran público, y cumplir la receta del formato:

<receta>
{_receta(nicho)}
</receta>

Estas ya están hechas. No repitas ninguna, ni otra con el mismo protagonista, el mismo suceso o el mismo mecanismo:
{_hechas(hist, nicho)}
{otra_vez}
{PRIMER_PLANO}

Cómo se elige, para que no salga siempre la primera que viene a la cabeza:
1. Apunta {CANDIDATAS} candidatas distintas entre sí (otro protagonista y, si puede ser, otro país u otra época; no variantes de
   la misma), una por línea y en menos de 15 palabras: quién, qué hizo, dónde y cuándo. Las {CANDIDATAS} tienen que cumplir las
   cuatro cosas de la receta.
2. Desarrolla la número {numero}. Si al escribirla ves que le falta alguna de las cuatro cosas, que solo roza el canal o que
   no estás seguro de que sea verdad, pasa a la siguiente de la lista.

Escribe en {lengua}. Devuelve exactamente estos tres bloques, con sus tres etiquetas tal cual, sin markdown y sin explicar
lo que haces:

CANDIDATAS
(las {CANDIDATAS}, numeradas)
IDEA
(sin título y sin comillas: primero el gancho, una frase con uno de los moldes buenos; luego, en un solo párrafo de 3 a 5
frases, quién hizo qué, quién se rió o se opuso, el mecanismo real explicado con una comparación de andar por casa (ahí va lo
que se aprende) y el remate. Tiene que poder contarse entera en 35 segundos: uno o dos golpes de escalada, sin vueltas. Como mucho 100 palabras)
FICHA
protagonista: (nombre y apellido de quien lo hizo; si fue un grupo, cuál)
suceso: (qué pasó, dónde y en qué año, en menos de 14 palabras)
mecanismo: (la idea que se aprende, en menos de 7 palabras)
primer plano: (lo que se ve en el primer segundo, sin texto, en menos de 15 palabras)
{BUSCA}"""


def _trocea(texto: str) -> tuple[str, dict, list[str]]:
    """La respuesta, en sus tres bloques: la idea limpia (lo único que ve quien usa el panel), la ficha y las candidatas. Si
    el modelo no pone las etiquetas, la idea es todo lo que no sea lista ni ficha."""
    idea: list[str] = []
    cand: list[str] = []
    ficha: list[str] = []
    bloque, etiquetada = idea, False
    for linea in (texto or "").replace("\r", "").split("\n"):
        m = re.match(r"^\W*(CANDIDATAS|IDEA|FICHA)\b\W*(.*)$", linea.strip())
        if m and (not m.group(2) or m.group(1) == "IDEA"):
            bloque = {"CANDIDATAS": cand, "IDEA": idea, "FICHA": ficha}[m.group(1)]
            if m.group(1) == "IDEA":
                etiquetada = True
                idea.clear()                      # lo de antes de la etiqueta no era la idea
                if m.group(2).strip():
                    idea.append(m.group(2).strip())
            continue
        bloque.append(linea.rstrip())
    if not etiquetada:                            # sin etiqueta: fuera las líneas numeradas del principio
        while idea and (not idea[0].strip() or re.match(r"^\s*\d+[.)]\s", idea[0])):
            idea.pop(0)
    datos = {}
    for linea in ficha:
        m = re.match(r"^\W*(protagonista|suceso|mecanismo|primer plano|busca)\W*[:：]\s*(.+)$", linea.strip(), re.I)
        if m:
            valor = m.group(2).strip()
            if valor.startswith("(") and valor.endswith(")"):     # si el modelo deja los paréntesis de la plantilla
                valor = valor[1:-1].strip()
            datos[m.group(1).lower().replace(" ", "_")] = valor[:480 if m.group(1).lower() == "busca" else 160]
    limpia = re.sub(r"\n{3,}", "\n\n", "\n".join(idea)).strip()
    limpia = re.sub(r"^\s*[\"“«]|[\"”»]\s*$", "", limpia).strip()
    return limpia, datos, [c.strip() for c in cand if c.strip()]


SISTEMA = ("Eres el guionista jefe de un canal de shorts animados que enseña con historias reales con un giro. Escribes ideas "
           "concretas, verdaderas, fáciles de dibujar y de las que se sale sabiendo algo del tema del canal.")
SISTEMA_EXPLORADOR = ("Eres el editor de temas de un canal de shorts. Propones protagonistas concretos y reales, con público "
                      "probado y una rareza que se ve en el primer segundo. Respondes solo con las líneas pedidas.")
SISTEMA_MAQUINA = ("Eres el guionista jefe de un canal de shorts animados en 3D que explica cómo funcionan máquinas históricas, "
                   "con el rigor de un museo. Escribes ideas concretas, verdaderas y fáciles de animar, nunca instrucciones "
                   "para fabricar o mejorar armas.")


def _llama(claude: str, modelo: str, entorno: dict, prompt: str, limite: float = SEGUNDOS,
           sistema: str = SISTEMA) -> tuple[str, dict]:
    with tempfile.TemporaryDirectory(prefix="fabrica-idea-") as vacia:
        cmd = [claude, "-p", "--model", modelo, "--tools", "", "--strict-mcp-config", "--no-session-persistence",
               "--output-format", "json",
               "--system-prompt", sistema]
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               cwd=vacia, env=entorno, timeout=limite, **SIN_VENTANA)
        except subprocess.TimeoutExpired:
            raise RuntimeError("Claude ha tardado demasiado: prueba otra vez") from None
    try:
        d = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
    except ValueError:
        d = {}
    texto = (d.get("result") or "").strip()
    if r.returncode != 0 or d.get("is_error") or not texto:
        motivo = texto or (r.stderr or r.stdout or "").strip().splitlines()[-1:] or ["sin respuesta"]
        motivo = motivo if isinstance(motivo, str) else motivo[0]
        if re.search(r"(?i)limit|quota|usage", motivo):
            raise RuntimeError("Tu cupo de Claude está agotado ahora")
        raise RuntimeError(f"Claude no ha dado una idea: {motivo[:160]}")
    return texto, d


def _pista(nicho: str, hist: list[dict], llama) -> dict | None:
    """El tema de hoy según los datos (temas.py): la secuela de un ganador del canal una de cada tres veces, si los hay; si
    no, el tema libre de más demanda. Si la lista de temas está vacía o vieja, se rehace en segundo plano. Sin internet o
    sin datos, None: la idea sale de la baraja de siempre."""
    try:
        g = explorador.ganadores(nicho)
        hechos = [h["texto"] + " " + h["protagonista"] for h in hist]
        if g["ganadores"] and _saca("secuela:" + nicho, ["si", "no", "no"]) == "si":
            titulos = [s["titulo"] for s in g["ganadores"]]
            elegido = _saca("ganador:" + nicho, titulos)
            s = next(x for x in g["ganadores"] if x["titulo"] == elegido)
            veces = round(s["vistas"] / max(1, g["mediana"]))
            return {"tipo": "secuela", "titulo": s["titulo"], "vistas": s["vistas"], "mediana": g["mediana"], "veces": veces,
                    "porque": f"Secuela de «{s['titulo']}» ({s['vistas']:,} visitas, {veces}× la media del canal)"}
        if explorador.caducada(nicho):
            explorador.explora_en_segundo_plano(nicho, llama, _hechas(hist, nicho))
        t = explorador.siguiente(nicho, hechos)
        if t:
            e = t.get("ejemplo") or {}
            return {**t, "tipo": "demanda",
                    "porque": f"Demanda probada: «{e.get('titulo', '')}» tiene {int(e.get('vistas') or 0):,} visitas"}
    except Exception:
        pass
    return None


def _competencia(idea: str, ficha: dict, idioma: str, pregunta) -> dict | None:
    """¿La cuentan ya cinco shorts virales? Si no se puede mirar (sin red, Claude no contesta), None, y la idea sigue."""
    consultas = [c for c in (ficha.get("busca") or "").split(";") if c.strip()] or [ficha.get("suceso") or "", ficha.get("protagonista") or ""]
    if not any(c.strip() for c in consultas):
        return None
    try:
        return competencia.mira(f"{idea}\n({ficha.get('protagonista') or ''}: {ficha.get('suceso') or ''}. Language: {idioma})", consultas, pregunta)
    except Exception:
        return None


def genera(cuenta: Path | None, claude: str | None, entorno: dict, nicho: str, idioma: str, modelo: str,
           evitar: list[str]) -> dict:
    if nicho == "sorpresa" or nicho not in NICHOS:
        nicho = _saca("nichos", SORPRESA)
    if modelo not in MODELOS:
        modelo = next(iter(MODELOS))
    if not claude:
        raise RuntimeError("No encuentro el CLI de Claude en esta máquina")
    if cuenta is None:
        raise RuntimeError("Conecta Claude primero")
    if not _cerrojo.acquire(timeout=120):
        raise RuntimeError("Hay muchas ideas pensándose a la vez: prueba otra vez en un momento")
    t0 = time.time()
    try:
        tema = _saca("temas:" + nicho, NICHOS[nicho][4])
        angulo = _saca("angulos:" + ("pasado" if nicho in CON_PASADO else "hoy"), _angulos(nicho))
        numero = int(_saca("candidata", [str(i) for i in range(1, CANDIDATAS + 1)]))
        pista = _pista(nicho, _historia(evitar),
                       lambda prompt: _llama(claude, modelo, entorno, prompt, 240, sistema=SISTEMA_EXPLORADOR)[0])
        coste, repetida, intentos, tiradas = 0.0, None, 0, 0

        def pregunta(texto: str) -> str:
            nonlocal coste
            t, dd = _llama(claude, modelo, entorno, texto, max(15.0, min(60.0, TOPE_TOTAL - (time.time() - t0))), sistema=SISTEMA_EXPLORADOR)
            coste += float(dd.get("total_cost_usd") or 0)
            return t
        while True:
            intentos += 1
            limite = SEGUNDOS if intentos == 1 else max(60.0, TOPE_TOTAL - (time.time() - t0))
            sistema = {"sistema": SISTEMA_MAQUINA} if nicho in ("militar", "simulacion") else {}
            texto, d = _llama(claude, modelo, entorno, _prompt(nicho, idioma, _historia(evitar), tema, angulo, numero, repetida, pista),
                              limite, **sistema)
            coste += float(d.get("total_cost_usd") or 0)
            idea, ficha, _candidatas = _trocea(texto)
            if not idea:
                raise RuntimeError("Claude no ha dado una idea: prueba otra vez")
            vista = _competencia(idea, ficha, idioma, pregunta) if time.time() - t0 < TOPE_TOTAL - 30 else None
            # muy vista: se apunta para que no vuelva y se pide otra, si queda tiempo para pensarla y mirarla
            if vista and vista["saturada"] and tiradas < IDEAS_TIRADAS and time.time() - t0 < TOPE_TOTAL - 110:
                tiradas += 1
                apunta_linea(REGISTRO, {"ts": round(time.time()), "nicho": nicho, "modelo": modelo, "idioma": idioma, "ficha": ficha, "idea": idea[:900],
                                        "descartada": competencia.frase(vista), "competencia": vista})
                repetida, numero, pista = ficha, numero % CANDIDATAS + 1, None
                continue
            with _cerrojo_registro:               # otra idea pedida a la vez puede haber acabado mientras tanto
                repetida = _repite(ficha, _historia(evitar)) if ficha else None
                if repetida is None or intentos >= 2 + tiradas:
                    apunta_linea(REGISTRO, {"ts": round(time.time()), "nicho": nicho, "modelo": modelo, "idioma": idioma,
                                            "segundos": round(time.time() - t0, 1), "coste_api_usd": round(coste, 6),
                                            "cuenta": str(cuenta), "tema": tema, "angulo": angulo, "candidata": numero,
                                            "intentos": intentos, "ficha": ficha, "idea": idea[:900], "competencia": vista,
                                            "pista": {k: (pista or {}).get(k) for k in ("tipo", "protagonista", "titulo", "porque")}
                                            if pista else None})
                    break
            repetida = ficha                      # se lo decimos, y que desarrolle la siguiente de su lista
            numero = numero % CANDIDATAS + 1
        return {"idea": idea, "nicho": nicho, "formato": FORMATO_NICHO.get(nicho, "historia"),
                "segundos": round(time.time() - t0, 1), "ficha": ficha, "porque": (pista or {}).get("porque") or "",
                "competencia": {"frase": competencia.frase(vista), "saturada": bool(vista and vista["saturada"]), "tiradas": tiradas,
                                "ejemplos": (vista or {}).get("ejemplos") or []}}
    finally:
        _cerrojo.release()
