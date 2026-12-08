# Los planos de cámara de la casa, a la medida del tanque (L = su largo). Cada uno es (lente, función) y la función da,
# para el segundo t (u = t/T, de 0 a 1) y la X del tanque en ese momento, dónde está la cámara y adónde mira.
# La cámara siempre está en el lado y < 0 (el bosque deja ese lado libre de árboles cerca).
import math
from mathutils import Vector

def _orbita(c, r, a_grados, z): a = math.radians(a_grados); return Vector((c.x + r * math.cos(a), c.y + r * math.sin(a), z))

def presets(tq):
    L = tq.hi.x - tq.lo.x; A = tq.hi.z; Y = tq.lo.y
    P = {
        # tres cuartos delantero, bajo, acompañando al tanque y acercándose un poco: el plano héroe
        "avance": (30, lambda t, u, x: (Vector((x + 0.95 * L - 0.12 * L * u, -0.78 * L + 0.1 * L * u, 0.12 * L)),
                                       Vector((x + 0.05 * L, 0, 0.5 * A)))),
        # la presentación de cada tanque (el gancho): siempre el mismo encuadre, quieto y bajo, de lado sobre el camino vacío;
        # con «llega» el tanque entra por la izquierda y se para en el centro (x = 0)
        "presentacion": (26, lambda t, u, x: (Vector((tq_x0[0] + 0.3 * L, -1.25 * L + 0.12 * L * u, 0.055 * L)),
                                             Vector((tq_x0[0] + 0.08 * L, 0, 0.5 * A)))),
        # pegado a la oruga, a ras de suelo, mirando las ruedas y los eslabones
        "oruga": (22, lambda t, u, x: (Vector((x + 0.32 * L - 0.25 * L * u, Y - 0.34 * L, 0.03 * L)),
                                      Vector((x + 0.05 * L, Y, 0.0)))),
        # de lado, siguiéndolo como un travelling
        "lateral": (35, lambda t, u, x: (Vector((x + 0.05 * L, -1.55 * L, 0.2 * L)), Vector((x, 0, 0.45 * A)))),
        # de frente, la cámara quieta en el camino y el tanque viniendo hacia ella
        "frente": (40, lambda t, u, x: (Vector((tq_x0[0] + 2.6 * L, -0.12 * L, 0.11 * L)), Vector((x + 0.2 * L, 0, 0.45 * A)))),
        # tres cuartos trasero: el motor, el escape
        "trasera": (30, lambda t, u, x: (Vector((x - 0.95 * L, -0.7 * L, 0.3 * L)), Vector((x - 0.1 * L, 0, 0.45 * A)))),
        # desde arriba, la torreta y el cañón
        "cenital": (28, lambda t, u, x: (Vector((x - 0.15 * L, -0.4 * L, 1.35 * L)), Vector((x + 0.08 * L, 0, 0.3 * A)))),
        # para el disparo: de lado y algo delante, con el cañón cruzando el cuadro
        "disparo": (24, lambda t, u, x: (Vector((x + 0.75 * L, -1.15 * L, 0.12 * L)), Vector((x + 0.35 * L, 0, 0.55 * A)))),
        # vuelta lenta alrededor
        "giro": (30, lambda t, u, x: (_orbita(Vector((x, 0, 0)), 1.15 * L, -25 - 60 * u, 0.25 * L + 0.05 * L * u),
                                     Vector((x, 0, 0.45 * A)))),
        # el plano de rayos X: vuelta lenta y cerca, algo más alto, para ver dentro
        "rayosx": (28, lambda t, u, x: (_orbita(Vector((x, 0, 0)), 1.3 * L - 0.12 * L * u, -30 - 42 * u, 0.28 * L + 0.1 * L * u),
                                       Vector((x - 0.06 * L * u, 0, 0.62 * A)))),
        # detalle: muy cerca de la torreta y el cañón
        "detalle": (45, lambda t, u, x: (Vector((x + 0.4 * L, -0.55 * L, 0.32 * L)), Vector((x + 0.1 * L, 0, 0.75 * A)))),
    }
    return P

tq_x0 = [0.0]   # la X del tanque al empezar (la fija plano.py), para los planos de cámara quieta

NOMBRES = ("presentacion", "avance", "oruga", "lateral", "frente", "trasera", "cenital", "disparo", "giro", "rayosx", "detalle")
