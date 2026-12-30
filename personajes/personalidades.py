"""
Motor de consulta e influencia de personalidades, relaciones y continuidad v4.0.
Permite que PERSONALIDADES_PERSONAJES.json influya directamente en:
  - Intensidad corporal y velocidad de gestos
  - Tiempo de reacción ante eventos / insultos
  - Nivel de reposo orgánico (idle_intensity)
  - Frecuencia de miradas a cámara (4ta pared)
  - Registro seguro de consecuencias según AUTOCONCLUSIVO / CONTINUIDAD_PARCIAL / CONTINUIDAD_TOTAL
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH_PER = ROOT / "PERSONALIDADES_PERSONAJES.json"
PATH_REL = ROOT / "RELACIONES_PERSONAJES.json"
PATH_CON = ROOT / "CONTINUIDAD_EPISODIOS.json"

_CACHE = {}


def load_personalidades(reload=False):
    if reload or "per" not in _CACHE:
        _CACHE["per"] = json.loads(PATH_PER.read_text(encoding="utf-8"))
    return _CACHE["per"]


def get_personalidad(char_id: str) -> dict:
    data = load_personalidades()["personajes"]
    alias = {"Brayan": "ElBrian", "Brian": "ElBrian", "Kevin": "ElKevin", "Valeria": "LaValeria", "DonaRosaura": "Mama"}
    cid = alias.get(char_id, char_id)
    return data.get(cid, {})


def get_acting_modifiers(char_id: str) -> dict:
    """Devuelve modificadores numéricos derivados del JSON de personalidad para biblioteca_actuacion.py."""
    p = get_personalidad(char_id)
    if not p:
        return {"delay_reaccion_s": 0.25, "intensidad_corporal": 1.0, "idle_intensity": 0.5, "frecuencia_cuarta_pared": 0.15}
    return dict(p.get("parametros_actuacion", {}))


def get_relacion(char_a: str, char_b: str) -> dict | None:
    if "rel" not in _CACHE:
        _CACHE["rel"] = json.loads(PATH_REL.read_text(encoding="utf-8"))
    for r in _CACHE["rel"].get("relaciones", []):
        if {r["a"], r["b"]} == {char_a, char_b}:
            return r
    return None


def registrar_episodio_continuidad(
    episodio_id: str,
    titulo: str,
    modo: str = "AUTOCONCLUSIVO",
    consecuencias: dict | None = None,
    guardar: bool = False,
) -> dict:
    """
    Aplica reglas de continuidad (AUTOCONCLUSIVO / CONTINUIDAD_PARCIAL / CONTINUIDAD_TOTAL).
    Si guardar=False (por defecto en pruebas), simula sin alterar el archivo en disco.
    """
    assert modo in ("AUTOCONCLUSIVO", "CONTINUIDAD_PARCIAL", "CONTINUIDAD_TOTAL"), f"Modo inválido: {modo}"
    con = json.loads(PATH_CON.read_text(encoding="utf-8"))
    aplicadas = {}
    if modo != "AUTOCONCLUSIVO" and consecuencias:
        est = con["estado_actual_colonia"]
        for k, v in consecuencias.items():
            if k.startswith("sueno_") or k.startswith("cutaway_"):
                continue  # nunca volver oficial un sueño o cutaway automáticamente
            est[k] = v
            aplicadas[k] = v
    con["estado_actual_colonia"]["episodios_registrados"] += 1
    con["historial_episodios"].append({
        "episodio_id": episodio_id,
        "titulo": titulo,
        "modo": modo,
        "consecuencias_aplicadas": aplicadas,
    })
    if guardar:
        PATH_CON.write_text(json.dumps(con, indent=2, ensure_ascii=False), encoding="utf-8")
    return con
