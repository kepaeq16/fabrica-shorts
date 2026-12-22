"""La mezcla de un short y su máster: voz + música + efectos, a -14 LUFS, unidos al render.

    python mezcla.py <carpeta del vídeo>                      mezcla (audio/mezcla.wav) y, si hay render, el máster
    python mezcla.py <carpeta del vídeo> --solo-audio         solo la mezcla
    python mezcla.py <carpeta del vídeo> --render <mp4>       otro render que no sea renders/render.mp4

Lee `<carpeta>/voz/voz.wav`, `<carpeta>/voz/palabras.json` y `<carpeta>/sonido.json`, el plan de sonido que escribe quien hace
el vídeo (todo es opcional; sin él, sale la voz sola):

    {"duracion": 58.4,                       // la del vídeo; si falta, la voz más 0,35 s de cola
     "voz": {"nivelar": true},               // por defecto; false la deja como sale de voz.py
     "musica": {"archivo": "audio/musica.mp3", "desde": 12.0, "db": 0, "entrada": 0.2, "salida": 0.6},
     "efectos": [{"archivo": "audio/whoosh.mp3", "t": 3.21, "db": -4},
                 {"archivo": "audio/golpe.mp3", "palabra": 37, "antes": 0.05, "db": 0, "recorta": 1.2}]}

Para que suene lleno (todo opcional; `formato/DETALLE.md` § 8 dice cuándo):

     "variar": true,                         // un efecto repetido no suena igual dos veces (cambia un poco de tono)
     "musica": {…, "momentos": [{"palabra": 0, "db": -2}, {"palabra": 92, "db": 3}]},      // sube y baja con la historia
     "ambientes": [{"archivo": "audio/viento.mp3", "palabra": 0, "hasta_palabra": 38, "db": 0, "filtro": "lejos"}],
     "silencios": [{"palabra": 95, "antes": 0.45, "dur": 0.42, "db": -22}],                // música y ambientes se callan
     "efectos": [{…, "pan": -0.6, "tono": -3, "filtro": "dentro", "capas": [{"archivo": "audio/cola.mp3", "retraso": 0.04, "db": -5}]}]

`ambientes`: el fondo de un sitio (viento, taller, un motor al ralentí), en bucle, con sus fundidos, unos 17 dB por debajo de
la voz, y se agacha con ella. `pan`: de -1 (izquierda) a 1 (derecha), o `[de, a]` si cruza el cuadro. `tono`: en semitonos.
`filtro`: `lejos` (sin agudos), `dentro` (dentro de una máquina: sordo y con eco corto) o `sala` (eco de nave). `capas`: el
mismo golpe hecho de varios sonidos (el toque, el cuerpo, la cola). Los tiempos, por `palabra` o en segundos (`t`, y `hasta`).

`db` es un retoque sobre el nivel de la casa (la música va unos 11 dB por debajo de la voz y se agacha un poco más cuando la
voz habla). **Los efectos se igualan por lo fuerte que suenan**, no por su pico: su momento más fuerte (la sonoridad en
ventanas de 400 ms) queda a -23 LUFS con `db: 0`, unos 9 dB por debajo de la voz. Igualados por el pico, los cortos y secos
(un pop, una moneda, una palmada) quedaban hasta 12 dB más bajos que los largos, y los tonos puros (un silbido) muy altos:
cada vídeo los corregía a mano con `db` de -13 a +8. Ningún efecto pasa de -1 dBFS de pico antes de mezclarse (si para
sonar a su nivel tendría que pasar, se queda en -1 y lo dice un aviso). `palabra` pone el efecto en el arranque de esa
palabra de la voz (su índice en palabras.json), `antes` lo adelanta. La referencia del formato: -14 LUFS, muy comprimido, y
la música y los efectos se oyen pero nunca tapan una palabra.

**La voz se nivela hacia arriba** (`compand`): las voces de Cartesia dejan caer la última palabra de cada frase de 10 a 21 dB,
y en el altavoz de un móvil se pierde bajo la música. Es la curva que midió y probó el crítico técnico de jugada-de-loco
(los finales pasaron a quedarse de 4 a 12 dB por debajo; el suelo de ruido no se mueve), aplicada a la voz a -26 LUFS, como
estaba allí. **El máster lleva margen de pico verdadero**: el limitador trabaja a 192 kHz con techo de -1,5 dB, porque el
AAC del máster rebota hasta 2 dB por encima del pico de la mezcla en los golpes secos (opus-deportes dio +0,5 dBFS).

Deja `<carpeta>/renders/<nombre>.mp4` (el máster: H.264, AAC 192 kb/s, arranque rápido), su `descripcion.txt` (los créditos
de la música y los efectos que entraron, de creditos.json: van en la descripción, nunca en el vídeo) y lo medido en
`<carpeta>/renders/mezcla.json`.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

VOZ_LUFS, MUSICA_LUFS, EFECTO_M, FINAL_LUFS = -16.0, -27.0, -23.0, -14.0
AMBIENTE_LUFS = -33.0
FILTROS = {"lejos": "lowpass=f=1500,highpass=f=90,", "dentro": "lowpass=f=1100,aecho=0.8:0.55:23|41:0.35|0.22,",
           "sala": "aecho=0.85:0.6:60|110|170:0.28|0.18|0.1,"}
VARIA = [0, -1.3, 0.9, -2.2, 1.7, -0.6]                 # semitonos: la 1.ª vez que suena un efecto, la 2.ª, la 3.ª…
COLA = 0.35
# la voz se nivela a -26 LUFS (donde se midió la curva), sube por abajo y luego va a su nivel. Sube unos 0,9 dB en total.
NIVELA = "compand=attacks=0.003:decays=0.06:points=-90/-90|-60/-60|-46/-32|-34/-25|-22/-20|0/-6:soft-knee=4:gain=0"
NIVELA_LUFS, NIVELA_SUBE = -26.0, 0.9


def _corre(cmd: list, texto: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=texto, encoding="utf-8" if texto else None,
                          errors="replace" if texto else None)


def _lufs(ruta: Path) -> float:
    r = _corre(["ffmpeg", "-hide_banner", "-nostats", "-i", ruta, "-af", "ebur128", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", r.stderr)
    return float(m[-1]) if m else -70.0


def _momento(ruta: Path) -> tuple[float, float]:
    """Lo fuerte que suena un sonido en su momento más fuerte (sonoridad momentánea, ventanas de 400 ms, en estéreo como
    entra en la mezcla) y su pico, en dB."""
    r = _corre(["ffmpeg", "-hide_banner", "-nostats", "-i", ruta, "-af", "aformat=channel_layouts=stereo,apad=pad_dur=0.5,ebur128,volumedetect",
                "-f", "null", "-"])
    ms = [float(x) for x in re.findall(r"\bM:\s*(-?\d+(?:\.\d+)?)", r.stderr)]
    pico = re.search(r"max_volume: (-?\d+(?:\.\d+)?) dB", r.stderr)
    return (max(ms) if ms else -70.0), (float(pico.group(1)) if pico else 0.0)


def _dur(ruta: Path) -> float:
    r = _corre(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta])
    return float(r.stdout.strip() or 0)


def _cuando(e: dict, palabras: list, clave: str = "") -> float | None:
    """El segundo de algo del plan: `palabra` (con su `antes`) o `t`; con clave «hasta», `hasta_palabra` (su final) o `hasta`."""
    if clave == "hasta":
        if e.get("hasta_palabra") is not None:
            return float(palabras[int(e["hasta_palabra"])]["fin"])
        return float(e["hasta"]) if e.get("hasta") is not None else None
    if e.get("palabra") is not None:
        return max(0.0, palabras[int(e["palabra"])]["ini"] - float(e.get("antes") or 0))
    return max(0.0, float(e.get("t") or 0))


def _silencios(plan: dict, palabras: list) -> str:
    """La orden de volumen que calla la música y los ambientes en los `silencios` (con su filo: 60 ms al irse, 30 al volver)."""
    fs = []
    for s in plan.get("silencios") or []:
        a = _cuando(s, palabras) or 0.0
        b, g = a + float(s.get("dur") or 0.4), 10 ** (float(s.get("db", -22)) / 20)
        fs.append(f"(1-{1 - g:.4f}*clip((t-{a:.3f})/0.06,0,1)*clip(({b:.3f}-t)/0.03,0,1))")
    return f"volume='{'*'.join(fs)}':eval=frame," if fs else ""


def _momentos(mus: dict, palabras: list) -> str:
    """La música que sube y baja: entre dos `momentos` va de un nivel al otro en 0,6 s, terminando en el suyo."""
    ms = sorted((_cuando(m, palabras) or 0.0, float(m.get("db") or 0)) for m in mus.get("momentos") or [])
    if not ms:
        return ""
    ex = f"{ms[0][1]:.2f}"
    for (_, antes), (t, db) in zip(ms, ms[1:]):
        ex += f"+({db - antes:.2f})*clip((t-{t - 0.6:.3f})/0.6,0,1)"
    return f"volume='pow(10,({ex})/20)':eval=frame,"


def _color(e: dict, tono: float, dur: float) -> str:
    """Tono, filtro y sitio de un sonido."""
    s = f"rubberband=pitch={2 ** (tono / 12):.5f}," if abs(tono) > 0.05 else ""
    if e.get("filtro"):
        if e["filtro"] not in FILTROS:
            sys.exit(f"sonido.json: filtro «{e['filtro']}» (los que hay: {', '.join(FILTROS)})")
        s += FILTROS[e["filtro"]]
    p = e.get("pan")
    if p:
        a, b = (float(p[0]), float(p[1])) if isinstance(p, list) else (float(p), float(p))
        x = f"({a:.3f}+{b - a:.3f}*clip(t/{max(dur, 0.1):.3f},0,1))"
        # como un mando de balance: baja el lado contrario (hasta 12 dB), nunca lo apaga (en un móvil se oye en mono)
        s += (f"channelsplit=channel_layout=stereo[@L][@R];[@L]volume='1-0.75*max({x},0)':eval=frame[@l];"
              f"[@R]volume='1-0.75*max(-{x},0)':eval=frame[@r];[@l][@r]join=inputs=2:channel_layout=stereo,")
    return s


def mezcla(video: Path) -> dict:
    voz = video / "voz" / "voz.wav"
    if not voz.is_file():
        sys.exit(f"no hay {voz}: antes, voz.py")
    palabras = json.loads((video / "voz" / "palabras.json").read_text(encoding="utf-8"))
    plan_ruta = video / "sonido.json"
    plan = json.loads(plan_ruta.read_text(encoding="utf-8")) if plan_ruta.exists() else {}
    dur = float(plan.get("duracion") or (palabras[-1]["fin"] + COLA))
    entradas, filtros, pistas = ["-i", str(voz)], [], []
    llenos = bool(plan.get("variar"))                       # el sonido cuidado de DETALLE.md § 8
    # la voz, a su nivel (cada voz de Cartesia sale a uno distinto: de -25 a -15 LUFS medidos)
    l_voz = _lufs(voz)
    g_voz = VOZ_LUFS - l_voz
    nivelar = (plan.get("voz") or {}).get("nivelar", True) is not False
    cadena = (f"volume={NIVELA_LUFS - l_voz:.2f}dB,{NIVELA},volume={VOZ_LUFS - NIVELA_LUFS - NIVELA_SUBE:.2f}dB" if nivelar
              else f"volume={g_voz:.2f}dB")
    limpia = "highpass=f=75,equalizer=f=240:t=q:w=1.1:g=-1.5,deesser=i=0.25:m=0.4:f=0.5," if llenos else ""      # sin retumbe ni eses
    filtros.append(f"[0:a]aresample=48000,{limpia}{cadena},acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=2dB,"
                   f"apad=whole_dur={dur:.3f},asplit={2 + bool(plan.get('ambientes'))}[voz][llave]{'[llave2]' if plan.get('ambientes') else ''}")
    calla = _silencios(plan, palabras)
    pistas.append("[voz]")
    n = 1
    mus = plan.get("musica") or {}
    informe = {"duracion": round(dur, 3), "voz_db": round(g_voz, 2), "voz_nivelada": nivelar, "efectos": 0, "musica": None, "avisos": []}
    medidos: dict = {}
    encargo = video / "encargo.json"
    tope = json.loads(encargo.read_text(encoding="utf-8")).get("duracion_max") if encargo.is_file() else None
    if tope and dur > float(tope):
        informe["avisos"].append(f"el vídeo dura {dur:.2f} s y su tope es {float(tope):g} s: no se puede publicar así "
                                 "(vuelve a pasar voz.py, que lo ajusta, y no alargues `duracion` en sonido.json)")
    if mus.get("archivo"):
        ruta = video / mus["archivo"]
        if not ruta.is_file():
            sys.exit(f"sonido.json nombra {mus['archivo']} y no está")
        desde = float(mus.get("desde") or 0)
        if _dur(ruta) - desde < dur:
            informe["avisos"].append(f"la música dura menos que el vídeo desde {desde} s: se repite")
        g = MUSICA_LUFS - _lufs(ruta) + float(mus.get("db") or 0)
        entradas += ["-stream_loop", "-1", "-ss", f"{desde:.3f}", "-i", str(ruta)]
        fi, fo = float(mus.get("entrada") or 0.15), float(mus.get("salida") or 0.5)
        filtros.append(f"[{n}:a]aresample=48000,atrim=0:{dur:.3f},volume={g:.2f}dB,afade=t=in:d={fi},"
                       f"afade=t=out:st={max(0, dur - fo):.3f}:d={fo}[musc]")
        # la música se agacha cuando la voz habla (poco: va ya baja)
        filtros.append("[musc][llave]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=350[musa]")
        # con el sonido cuidado, la música deja un hueco donde vive la voz (2-4 kHz): se oyen las dos sin pelearse
        hueco = "equalizer=f=2800:t=q:w=0.8:g=-4,equalizer=f=9000:t=h:w=4000:g=-1.5," if llenos else ""
        filtros.append(f"[musa]{hueco}{_momentos(mus, palabras)}{calla}anull[mus]")
        pistas.append("[mus]")
        informe["musica"] = {"archivo": mus["archivo"], "db": round(g, 2)}
        n += 1
    else:
        filtros.append("[llave]anullsink")
    # los ambientes: en bucle, cada uno en su tramo, juntos por un compresor que los agacha con la voz
    lechos = []
    for e in plan.get("ambientes") or []:
        ruta = video / e["archivo"]
        if not ruta.is_file():
            sys.exit(f"sonido.json nombra {e['archivo']} y no está")
        a, b = _cuando(e, palabras) or 0.0, min(_cuando(e, palabras, "hasta") or dur, dur)
        if b - a < 0.2:
            informe["avisos"].append(f"el ambiente {e['archivo']} no dura nada ({a:.2f} a {b:.2f} s)")
            continue
        largo, fi, fo = b - a, min(float(e.get("entrada") or 0.35), (b - a) / 2), min(float(e.get("salida") or 0.35), (b - a) / 2)
        g = AMBIENTE_LUFS - _lufs(ruta) + float(e.get("db") or 0)
        entradas += ["-stream_loop", "-1", "-i", str(ruta)]
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{largo:.3f},"
                       f"{_color(e, float(e.get('tono') or 0), largo).replace('@', f'a{n}')}volume={g:.2f}dB,afade=t=in:d={fi:.3f},"
                       f"afade=t=out:st={largo - fo:.3f}:d={fo:.3f},adelay={int(a * 1000)}:all=1[amb{n}]")
        lechos.append(f"[amb{n}]")
        n += 1
    if lechos:
        filtros.append(f"{''.join(lechos)}amix=inputs={len(lechos)}:normalize=0:dropout_transition=0,apad=whole_dur={dur:.3f}[lecho]")
        filtros.append(f"[lecho][llave2]sidechaincompress=threshold=0.04:ratio=2:attack=20:release=300,{calla}anull[lechos]")
        pistas.append("[lechos]")
    elif plan.get("ambientes"):
        filtros.append("[llave2]anullsink")
    informe["ambientes"] = len(lechos)
    # los golpes de varias capas, desplegados; y cuántas veces ha sonado ya cada fichero (para que no suene igual dos veces)
    todos = []
    for e in plan.get("efectos") or []:
        todos.append(e)
        for c in e.get("capas") or []:
            t0 = _cuando(e, palabras) or 0.0
            todos.append({**{k: v for k, v in e.items() if k in ("pan", "filtro")}, **c, "palabra": None, "t": t0 + float(c.get("retraso") or 0),
                          "db": float(e.get("db") or 0) + float(c.get("db") or 0)})
    veces: dict = {}
    secos: list = []
    for e in todos:
        ruta = video / e["archivo"]
        if not ruta.is_file():
            sys.exit(f"sonido.json nombra {e['archivo']} y no está")
        if e.get("palabra") is not None:
            t = palabras[int(e["palabra"])]["ini"] - float(e.get("antes") or 0)
        else:
            t = float(e.get("t") or 0)
        t = max(0.0, t)
        if t >= dur:
            informe["avisos"].append(f"{e['archivo']} cae fuera del vídeo ({t:.2f} s)")
            continue
        # cada efecto a lo fuerte que suena (su momento más fuerte), y de ahí su retoque; su pico, nunca por encima de -1 dBFS
        if ruta not in medidos:
            medidos[ruta] = _momento(ruta)
        m, pico = medidos[ruta]
        g = EFECTO_M - m + float(e.get("db") or 0)
        if pico + g > -1.0:
            if pico + g > 2.0:
                informe["avisos"].append(f"{e['archivo']} ({t:.2f} s) se queda {pico + g + 1:.0f} dB por debajo de su nivel: "
                                         "con más se pasaría de pico (es un golpe muy corto o muy flojo; busca otro si no se oye)")
            g = -1.0 - pico
        entradas += ["-i", str(ruta)]
        recorta = f"atrim=0:{float(e['recorta']):.3f},afade=t=out:st={max(0, float(e['recorta']) - 0.08):.3f}:d=0.08," if e.get("recorta") else ""
        vez = veces.get(ruta, 0)
        veces[ruta] = vez + 1
        tono = float(e["tono"]) if e.get("tono") is not None else VARIA[vez % len(VARIA)] if llenos else 0.0
        color = _color(e, tono, float(e.get("recorta") or 0) or _dur(ruta)).replace("@", f"e{n}")
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,{recorta}{color}volume={g:.2f}dB,"
                       f"adelay={int(t * 1000)}:all=1[e{n}]")
        (secos if llenos else pistas).append(f"[e{n}]")
        informe["efectos"] += 1
        n += 1
    if secos:
        # todos los efectos en la misma sala: un poco de eco común los pega entre sí y a la escena, y una compresión suave
        filtros.append(f"{''.join(secos)}amix=inputs={len(secos)}:normalize=0:dropout_transition=0,highpass=f=35,"
                       "acompressor=threshold=-14dB:ratio=2:attack=12:release=120,asplit=2[seco][sala]")
        filtros.append("[sala]highpass=f=250,lowpass=f=5200,aecho=0.9:0.7:29|43|67|97:0.42|0.33|0.25|0.18,volume=-13dB[mojado]")
        filtros.append(f"[seco][mojado]amix=inputs=2:normalize=0:dropout_transition=0,apad=whole_dur={dur:.3f}[efectos]")
        pistas.append("[efectos]")
    if llenos:                                              # lo que haría que se note hecho a máquina
        ts = sorted([0.0, *[min(_cuando(e, palabras) or 0.0, dur) for e in todos], dur])
        a, b = max(zip(ts, ts[1:]), key=lambda x: x[1] - x[0])
        if b - a > 1.8:
            informe["avisos"].append(f"{b - a:.1f} s seguidos sin ningún efecto (de {a:.2f} a {b:.2f} s): ahí también se mueve algo")
        for r, v in veces.items():
            if v > 4:
                informe["avisos"].append(f"{r.name} suena {v} veces: usa otro parecido en alguna")
        if not lechos:
            informe["avisos"].append("no hay ningún ambiente: debajo de la voz solo está la música")
    filtros.append(f"{''.join(pistas)}amix=inputs={len(pistas)}:normalize=0:dropout_transition=0,atrim=0:{dur:.3f},"
                   f"aformat=channel_layouts=stereo[out]")
    salida = video / "audio" / "mezcla.wav"
    salida.parent.mkdir(exist_ok=True)
    previa = salida.with_name("premezcla.wav")
    r = _corre(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[out]", "-ar", 48000,
                "-c:a", "pcm_f32le", previa])
    if r.returncode:
        sys.exit(f"ffmpeg (mezcla): {r.stderr[-900:]}")
    # el nivel final, en dos pasadas: medir y subir lo que falte, con un limitador (el loudnorm de una pasada se pasaba 1 LU
    # en un vídeo corto)
    g = FINAL_LUFS - _lufs(previa)
    for _ in range(3):
        # el limitador a 192 kHz ve los picos entre muestras (el pico verdadero), con techo de -1,5 dB (0,84). Con su ataque
        # de siempre (5 ms): con 2 ms distorsionaba un golpe metálico y el AAC lo convertía en un pico de +8 dB
        r = _corre(["ffmpeg", "-v", "error", "-y", "-i", previa, "-af",
                    f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false,aresample=48000",
                    "-ar", 48000, "-c:a", "pcm_s16le", salida])
        if r.returncode:
            sys.exit(f"ffmpeg (nivel): {r.stderr[-600:]}")
        informe["lufs"] = _lufs(salida)
        if abs(informe["lufs"] - FINAL_LUFS) <= 0.4:
            break
        g += FINAL_LUFS - informe["lufs"]          # el limitador se comió parte: se sube lo que falta
    previa.unlink(missing_ok=True)
    return informe


def descripcion(video: Path) -> str:
    plan_ruta, cred_ruta = video / "sonido.json", video / "creditos.json"
    if not cred_ruta.exists():
        return ""
    plan = json.loads(plan_ruta.read_text(encoding="utf-8")) if plan_ruta.exists() else {}
    usados = {Path((plan.get("musica") or {}).get("archivo") or "").name} | {Path(e["archivo"]).name for e in plan.get("efectos") or []}
    lineas = []
    for c in json.loads(cred_ruta.read_text(encoding="utf-8")):
        if c.get("tipo") == "modelo":   # los modelos 3D (herramientas/modelos.py): si están en la escena, se citan
            if (video / "escena" / "modelos" / c["archivo"]).exists() and c["licencia"] != "CC0":
                lineas.append(f"3D model: \"{c['titulo']}\" by {c['autor']}, {c['licencia']}" + (f" - {c['pagina']}" if c.get("pagina") else ""))
            continue
        if c["archivo"] not in usados or c["licencia"] == "CC0":
            continue
        que = "Music" if c["tipo"] == "musica" else "Sound"
        linea = f"{que}: \"{c['titulo']}\" by {c['autor']}, {c['licencia']}"
        # los créditos de antes llevaban también de dónde salía y su página; los de la biblioteca, título, autor y licencia
        if c.get("fuente"):
            linea = linea.replace(f" by {c['autor']},", f" by {c['autor']} ({c['fuente']}),")
        lineas.append(linea + (f" - {c['pagina']}" if c.get("pagina") else ""))
    return "\n".join(lineas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    video = Path(sys.argv[1]).resolve()
    informe = mezcla(video)
    renders = video / "renders"
    renders.mkdir(exist_ok=True)
    creditos = descripcion(video)
    (renders / "descripcion.txt").write_text(creditos + ("\n" if creditos else ""), encoding="utf-8")
    render = Path(sys.argv[sys.argv.index("--render") + 1]).resolve() if "--render" in sys.argv else renders / "render.mp4"
    if "--solo-audio" not in sys.argv and render.is_file():
        master = renders / f"{video.name}.mp4"
        dv = _dur(render)
        if abs(dv - informe["duracion"]) > 0.25:
            informe["avisos"].append(f"el render dura {dv:.2f} s y la mezcla {informe['duracion']:.2f} s")
        r = _corre(["ffmpeg", "-v", "error", "-y", "-i", render, "-i", video / "audio" / "mezcla.wav", "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", master])
        if r.returncode:
            sys.exit(f"ffmpeg (máster): {r.stderr[-600:]}")
        informe["master"] = str(master)
        informe["master_mb"] = round(master.stat().st_size / 1e6, 1)
    (renders / "mezcla.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{video.name}: mezcla de {informe['duracion']} s a {informe['lufs']} LUFS · música {'sí' if informe['musica'] else 'no'} · "
          f"{informe['efectos']} efectos" + (f" · máster {informe.get('master_mb')} MB" if informe.get("master") else " · sin render todavía"))
    for a in informe["avisos"]:
        print("  ⚠", a)


if __name__ == "__main__":
    main()
