"""Renderiza una escena de Blender en una máquina alquilada (RTX 4090/5090) y trae lo que salga.

    python blender/lanzar.py <escena.py> <fotos|video> [plano] [--modelo m.glb] [--salida carpeta]

- fotos: tres fotogramas para mirar (unos 5 min, ~0,05 $); video: los 150 fotogramas y prueba.mp4 (15-25 min, ~0,2 $).
- plano: lo que lea la escena en la variable PLANO (bosque.py: avance | oruga).
- La escena, personaje.py (el de su carpeta si lo hay), blender.sh, descargar.py y el modelo (como /trabajo/modelo.glb)
  van en el paquete. Por defecto el modelo es blender/modelos/maus.glb y la salida blender/salidas/<escena>-<modo>-<plano>.
- Un vídeo de la fábrica pasa sus rutas: --modelo videos/<n>/blender/modelos/x.glb --salida videos/<n>/blender/salidas/…
Ver formato/BLENDER.md.
"""
import argparse, json, sys, tarfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
import manos  # noqa: E402

manos.PERFIL.update(gpu_ram=23000, dph=1.2)
_ofertas = manos.ofertas
manos.ofertas = lambda n=10: [o for o in _ofertas(60) if any(g in str(o.get("gpu_name")) for g in ("4090", "5090"))][:n]

a = argparse.ArgumentParser()
a.add_argument("escena"); a.add_argument("modo", choices=("fotos", "video")); a.add_argument("plano", nargs="?", default="")
a.add_argument("--modelo", default=str(RAIZ / "blender/modelos/maus.glb")); a.add_argument("--salida")
o = a.parse_args()
escena = Path(o.escena).resolve(); B = RAIZ / "blender"
personaje = escena.parent / "personaje.py"
if not personaje.exists(): personaje = B / "personaje.py"
salida = Path(o.salida) if o.salida else B / "salidas" / f"{escena.stem}-{o.modo}{'-' + o.plano if o.plano else ''}"
salida.mkdir(parents=True, exist_ok=True)
paq = salida / "paquete.tar"
with tarfile.open(paq, "w") as t:
    t.add(escena, arcname=escena.name); t.add(personaje, arcname="personaje.py")
    t.add(B / "blender.sh", arcname="blender.sh"); t.add(B / "descargar.py", arcname="descargar.py")
    t.add(o.modelo, arcname="modelo.glb")
orden = f"{'PLANO=' + o.plano + ' ' if o.plano else ''}MODO={o.modo} ESCENA={escena.name} bash blender.sh"
fila = manos.correr(paq, orden, salida, "blender", max_min=55 if o.modo == "video" else 25)
paq.unlink(missing_ok=True)
print(json.dumps(fila, ensure_ascii=False, default=str))
