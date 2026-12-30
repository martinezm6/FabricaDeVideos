"""
Infraestructura de preparacion de voces, dialogos simultaneos y subtitulos con censura
configurable v4.0 para "El Brian".

IMPORTANTE: NO modifica voces_cast.json, NO genera ni clona voces definitivas ni incorpora musica.
Solo prepara las estructuras de datos, canales de entrega, sincronizacion labial independiente
por personaje, marcadores SFX y censura no destructiva de subtitulos.
"""

import re

MODOS_ENTREGA_VOZ = {
    "normal":              {"gain_db": 0.0,  "eq": "flat",      "desc": "Dialogo normal en escena."},
    "grito":               {"gain_db": +3.5, "eq": "bright",    "desc": "Grito o reclamo a distancia."},
    "susurro":             {"gain_db": -5.0, "eq": "soft_high", "desc": "Susurro complice o chisme."},
    "risa":                {"gain_db": +1.0, "eq": "flat",      "desc": "Carcajada o risa contenida."},
    "suspiro":             {"gain_db": -4.0, "eq": "soft",      "desc": "Suspiro de cansancio o resignacion."},
    "carraspeo":           {"gain_db": -2.0, "eq": "flat",      "desc": "Carraspeo incomodo para llamar atencion."},
    "off_camera":          {"gain_db": -1.5, "eq": "flat",      "desc": "Dialogo fuera de cuadro."},
    "narrador":            {"gain_db": +0.5, "eq": "warm_vo",   "desc": "Voz en off del narrador o documental."},
    "pensamiento_interno": {"gain_db": -1.0, "eq": "reverb_in", "desc": "Monologo interno con eco suave."},
    "television":          {"gain_db": -3.0, "eq": "bandpass",  "desc": "Audio filtrado desde television/noticiero."},
    "celular":             {"gain_db": -2.5, "eq": "phone_bp",  "desc": "Audio de llamada telefonica o nota de voz."},
    "otra_habitacion":     {"gain_db": -6.5, "eq": "muffled",   "desc": "Voz amortiguada desde otro cuarto o calle."},
}

# Lista configurable para censura OPCIONAL de subtitulos (jamas altera el texto original del guion)
_GROSERIAS_PATRON = re.compile(
    r"\b(ching[a-z]*|pendej[a-z]*|verga[s]?|cabr[oó]n[a-z]*|pinche[s]?|put[oa][s]?|mames|mamada[s]?|culer[oa][s]?|jodid[oa][s]?|desmadre|chingadera[s]?)\b",
    re.IGNORECASE,
)


def censurar_subtitulo(texto_original: str, modo: str = "sin_censura") -> str:
    """
    Devuelve una copia del subtitulo segun el modo de censura elegido SIN alterar el original:
      - 'sin_censura' : texto integro natural del espanol mexicano
      - 'asteriscos'  : conserva primera letra y reemplaza resto con '*' (ej. 'p*****')
      - 'beep_tag'    : reemplaza palabra por '[BEEP]'
    """
    if modo == "sin_censura":
        return texto_original
    if modo == "beep_tag":
        return _GROSERIAS_PATRON.sub("[BEEP]", texto_original)
    if modo == "asteriscos":
        return _GROSERIAS_PATRON.sub(lambda m: m.group(0)[0] + "*" * (len(m.group(0)) - 1), texto_original)
    raise ValueError(f"Modo de censura invalido: {modo}")


def crear_pista_dialogo(
    lineas: list[dict],
    modo_censura: str = "sin_censura",
) -> dict:
    """
    Prepara la linea de tiempo multi-hablante (soporta dialogos simultaneos, interrupciones,
    pausas, pistas Rhubarb independientes por personaje y marcadores SFX).
    """
    pistas_por_personaje = {}
    eventos_ordenados = []
    sfx_markers = []

    for idx, ln in enumerate(lineas):
        hablante = ln["hablante"]
        t_ini = float(ln.get("t_ini", 0.0))
        dur = float(ln.get("dur_s", max(0.8, len(ln.get("texto", "")) / 13.0)))
        modo = ln.get("modo", "normal")
        if modo not in MODOS_ENTREGA_VOZ:
            raise ValueError(f"Modo de entrega de voz desconocido: '{modo}'")
        evento = {
            "id": f"DLG_{idx+1:03d}",
            "hablante": hablante,
            "texto_original": ln.get("texto", ""),
            "subtitulo": censurar_subtitulo(ln.get("texto", ""), modo=modo_censura),
            "t_ini": t_ini,
            "t_fin": round(t_ini + dur, 3),
            "modo": modo,
            "intensidad_emocional": float(ln.get("intensidad", 1.0)),
            "interrumpe_a": ln.get("interrumpe_a"),
            "simultaneo_con": ln.get("simultaneo_con", []),
            "rhubarb_target": hablante if modo not in ("narrador", "pensamiento_interno", "television") else None,
        }
        eventos_ordenados.append(evento)
        pistas_por_personaje.setdefault(hablante, []).append(evento)
        for sfx in ln.get("sfx", []):
            sfx_markers.append({"t": t_ini + float(sfx.get("offset_s", 0.0)), "sfx": sfx["nombre"], "tipo": sfx.get("tipo", "comico")})

    return {
        "modo_censura": modo_censura,
        "total_lineas": len(eventos_ordenados),
        "hablantes": sorted(pistas_por_personaje.keys()),
        "eventos": sorted(eventos_ordenados, key=lambda e: e["t_ini"]),
        "pistas_lipsync": pistas_por_personaje,
        "sfx_markers": sorted(sfx_markers, key=lambda s: s["t"]),
    }
