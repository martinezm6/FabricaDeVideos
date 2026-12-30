"""
Sistema de Posicionamiento Inteligente y Anclajes Semanticos V5.0 para "El Brian".

Resuelve ubicaciones semanticas ('banqueta_norte_centro', 'detras_mostrador', 'atril',
'cliente_mostrador_1', 'junto_a_puerta', 'izquierda', 'centro', 'detras_personaje', etc.)
a coordenadas 3D reales ancladas a la geometria exacta de cada escenario (Colonia San Judas
del Sur, 10 interiores modulares, 72 escenarios v4, mundo interior y estudio neutro).

Valida:
  - Separacion minima entre personajes (evita solapamientos).
  - Limites de paredes y muebles conocidos (ej. mostradores/escritorios).
  - Orientacion natural (yaw) hacia el objetivo de mirada manteniendo lectura hacia camara.
  - Coordenadas forzadas explicitas [x, y, z] cuando el guionista lo necesite.
"""

from __future__ import annotations

import math
from typing import Any

# Anclajes calibrados por escenario (coordenadas en mundo o locales respecto a origin)
# Convencion de orientacion del proyecto: yaw=0 mira hacia -Y (frente a camara); yaw=pi mira hacia +Y.
ESCENARIO_ANCHORS: dict[str, dict[str, dict[str, Any]]] = {
    # --- COLONIA SAN JUDAS DEL SUR ---
    "COLONIA_CALLE_BRIAN": {
        "banqueta_norte_centro": {"loc": (-14.0,  4.72, 0.16), "yaw": 0.0},
        "banqueta_norte_izq":    {"loc": (-15.45, 4.72, 0.16), "yaw": 0.38},
        "banqueta_norte_der":    {"loc": (-12.55, 4.72, 0.16), "yaw": -0.38},
        "banqueta_sur_centro":   {"loc": (-14.0, -4.72, 0.16), "yaw": math.pi},
        "banqueta_sur_izq":      {"loc": (-15.45,-4.72, 0.16), "yaw": math.pi - 0.35},
        "banqueta_sur_der":      {"loc": (-12.55,-4.72, 0.16), "yaw": math.pi + 0.35},
        "frente_casa":           {"loc": (-14.0, -5.05, 0.16), "yaw": math.pi},
        "junto_a_puerta":        {"loc": (-14.0,  5.18, 0.16), "yaw": 0.0},
        "calle_centro":          {"loc": (-14.0,  0.00, 0.02), "yaw": 0.0},
        "junto_bache":           {"loc": (-18.0,  0.55, 0.02), "yaw": 0.0},
        "centro":                {"loc": (-14.0,  4.72, 0.16), "yaw": 0.0},
        "izquierda":             {"loc": (-15.45, 4.72, 0.16), "yaw": 0.32},
        "derecha":               {"loc": (-12.55, 4.72, 0.16), "yaw": -0.32},
        "fondo":                 {"loc": (-14.0,  5.25, 0.16), "yaw": 0.0},
        "primer_plano":          {"loc": (-14.0,  4.25, 0.16), "yaw": 0.0},
        "frente_izq":            {"loc": (-15.30, 4.45, 0.16), "yaw": 0.25},
        "frente_der":            {"loc": (-12.70, 4.45, 0.16), "yaw": -0.25},
    },
    "COLONIA_GUADALUPANA": {
        "centro":                {"loc": (-14.0,  4.72, 0.16), "yaw": 0.0},
        "izquierda":             {"loc": (-15.45, 4.72, 0.16), "yaw": 0.35},
        "derecha":               {"loc": (-12.55, 4.72, 0.16), "yaw": -0.35},
        "junto_a_puerta":        {"loc": (-14.0,  5.22, 0.16), "yaw": 0.0},
        "puerta_umbral":         {"loc": (-14.0,  5.35, 0.16), "yaw": math.pi},
        "banqueta_norte_centro": {"loc": (-14.0,  4.72, 0.16), "yaw": 0.0},
        "banqueta_norte_izq":    {"loc": (-15.45, 4.72, 0.16), "yaw": 0.35},
        "banqueta_norte_der":    {"loc": (-12.55, 4.72, 0.16), "yaw": -0.35},
        "banqueta_sur_centro":   {"loc": (-14.0, -4.72, 0.16), "yaw": math.pi},
        "calle_centro":          {"loc": (-14.0,  0.20, 0.02), "yaw": 0.0},
        "primer_plano":          {"loc": (-14.0,  4.25, 0.16), "yaw": 0.0},
        "fondo":                 {"loc": (-14.0,  5.28, 0.16), "yaw": 0.0},
        "frente_izq":            {"loc": (-15.30, 4.50, 0.16), "yaw": 0.28},
        "frente_der":            {"loc": (-12.70, 4.50, 0.16), "yaw": -0.28},
    },
    "COLONIA_CALLEJON": {
        "centro":                {"loc": (-26.0, 14.5, 0.02), "yaw": 0.0},
        "izquierda":             {"loc": (-27.0, 14.8, 0.02), "yaw": 0.30},
        "derecha":               {"loc": (-25.0, 14.8, 0.02), "yaw": -0.30},
        "fondo":                 {"loc": (-26.0, 19.5, 0.02), "yaw": 0.0},
        "primer_plano":          {"loc": (-26.0, 12.6, 0.02), "yaw": 0.0},
        "frente_izq":            {"loc": (-26.9, 13.6, 0.02), "yaw": 0.22},
        "frente_der":            {"loc": (-25.1, 13.6, 0.02), "yaw": -0.22},
    },
    "COLONIA_CANCHA": {
        "centro":                {"loc": (19.0, 21.5, 0.02), "yaw": 0.0},
        "izquierda":             {"loc": (17.2, 21.5, 0.02), "yaw": 0.35},
        "derecha":               {"loc": (20.8, 21.5, 0.02), "yaw": -0.35},
        "fondo":                 {"loc": (19.0, 24.5, 0.02), "yaw": 0.0},
        "primer_plano":          {"loc": (19.0, 19.5, 0.02), "yaw": 0.0},
        "frente_izq":            {"loc": (17.5, 20.4, 0.02), "yaw": 0.25},
        "frente_der":            {"loc": (20.5, 20.4, 0.02), "yaw": -0.25},
    },
    "COLONIA_PLACITA": {
        "centro":                {"loc": (35.8, 39.2, 0.16), "yaw": 0.0},
        "izquierda":             {"loc": (34.1, 39.2, 0.16), "yaw": 0.32},
        "derecha":               {"loc": (37.5, 39.2, 0.16), "yaw": -0.32},
        "fondo":                 {"loc": (35.8, 43.2, 0.16), "yaw": 0.0},
        "primer_plano":          {"loc": (35.8, 38.0, 0.16), "yaw": 0.0},
        "sentado_silla":         {"loc": (33.5, 41.2, 0.36), "yaw": 0.0, "seated": True},
    },
    "COLONIA_KIOSCO": {
        "centro":                {"loc": (25.0, -25.2, 0.16), "yaw": 0.0},
        "izquierda":             {"loc": (23.3, -25.2, 0.16), "yaw": 0.32},
        "derecha":               {"loc": (26.7, -25.2, 0.16), "yaw": -0.32},
        "fondo":                 {"loc": (25.0, -22.2, 0.16), "yaw": 0.0},
        "primer_plano":          {"loc": (25.0, -26.4, 0.16), "yaw": 0.0},
    },

    # --- INTERIORES MODULARES (RELATIVOS AL ORIGIN DEL INTERIOR = (0,0,0)) ---
    "interior_la_guadalupana": {
        "puerta_umbral":         {"loc": (-2.05, -2.55, 0.0), "yaw": math.pi - 0.35},
        "junto_a_puerta":        {"loc": (-1.95, -2.15, 0.0), "yaw": math.pi - 0.40},
        "cliente_mostrador_1":   {"loc": (-0.50, -0.58, 0.0), "yaw": 2.45},
        "frente_mostrador":      {"loc": (-0.50, -0.58, 0.0), "yaw": 2.45},
        "cliente_mostrador_2":   {"loc": (-1.62, -0.88, 0.0), "yaw": 2.25},
        "detras_mostrador":      {"loc": ( 0.35,  1.62, 0.0), "yaw": 0.16},
        "superficie_mostrador":  {"loc": (-0.30,  0.48, 1.03), "yaw": 0.0, "es_superficie": True},
        "libreta_fiado":         {"loc": (-0.80,  0.55, 1.08), "yaw": 0.0, "es_superficie": True},
        "centro":                {"loc": (-0.55, -0.70, 0.0), "yaw": 0.0},
        "izquierda":             {"loc": (-1.65, -0.95, 0.0), "yaw": 0.45},
        "derecha":               {"loc": ( 0.85, -0.85, 0.0), "yaw": -0.45},
        "fondo":                 {"loc": ( 0.35,  1.62, 0.0), "yaw": 0.0},
        "primer_plano":          {"loc": (-0.50, -1.25, 0.0), "yaw": 0.0},
    },
    "interior_tortilleria": {
        "cliente_mostrador_1":   {"loc": (-0.65, -0.72, 0.0), "yaw": 2.50},
        "frente_mostrador":      {"loc": (-0.65, -0.72, 0.0), "yaw": 2.50},
        "cliente_mostrador_2":   {"loc": (-1.75, -0.92, 0.0), "yaw": 2.20},
        "detras_mostrador":      {"loc": ( 0.45,  1.42, 0.0), "yaw": 0.15},
        "superficie_mostrador":  {"loc": ( 0.00,  0.42, 1.07), "yaw": 0.0, "es_superficie": True},
        "centro":                {"loc": (-0.65, -0.85, 0.0), "yaw": 0.0},
        "izquierda":             {"loc": (-1.75, -0.95, 0.0), "yaw": 0.35},
        "derecha":               {"loc": ( 0.80, -0.95, 0.0), "yaw": -0.35},
        "junto_a_puerta":        {"loc": (-2.10, -2.20, 0.0), "yaw": math.pi - 0.30},
    },
    "interior_casa_brian_sala_cocina": {
        "sofa_izq":              {"loc": (-2.35,  1.72, 0.24), "yaw": 0.0, "seated": True},
        "sofa_der":              {"loc": (-1.45,  1.72, 0.24), "yaw": 0.0, "seated": True},
        "mesa_silla_izq":        {"loc": ( 0.35,  1.60, 0.22), "yaw": math.pi * 0.5, "seated": True},
        "superficie_mesa":       {"loc": ( 1.40,  1.60, 0.85), "yaw": 0.0, "es_superficie": True},
        "centro":                {"loc": (-0.40, -0.55, 0.0), "yaw": 0.0},
        "izquierda":             {"loc": (-1.75, -0.45, 0.0), "yaw": 0.35},
        "derecha":               {"loc": ( 0.95, -0.45, 0.0), "yaw": -0.35},
        "fondo":                 {"loc": (-0.40,  0.80, 0.0), "yaw": 0.0},
        "junto_a_puerta":        {"loc": (-2.55, -2.10, 0.0), "yaw": 0.45},
    },
    "interior_salon_clases": {
        "escritorio_maestra":    {"loc": (-1.90,  2.95, 0.0), "yaw": 0.0},
        "pupitre_brian":         {"loc": (-2.20, -0.42, 0.20), "yaw": math.pi, "seated": True},
        "pupitre_kevin":         {"loc": ( 0.00, -0.42, 0.20), "yaw": math.pi, "seated": True},
        "centro":                {"loc": ( 0.00,  1.45, 0.0), "yaw": 0.0},
        "izquierda":             {"loc": (-1.50,  1.45, 0.0), "yaw": 0.28},
        "derecha":               {"loc": ( 1.50,  1.45, 0.0), "yaw": -0.28},
    },

    # --- ESCENARIOS V4 CLAVE (RELATIVOS AL ORIGIN DEL ESCENARIO) ---
    "inauguracion_obra": {
        "atril":                 {"loc": ( 0.00,  1.78, 0.60), "yaw": 0.0},
        "liston":                {"loc": ( 0.00, -0.08, 0.00), "yaw": 0.0},
        "bache":                 {"loc": ( 0.00, -1.65, 0.00), "yaw": 0.0},
        "junto_bache":           {"loc": (-1.55, -1.55, 0.00), "yaw": 0.45},
        "frente_izq":            {"loc": (-1.75, -0.85, 0.00), "yaw": 2.45},
        "frente_der":            {"loc": ( 1.75, -0.85, 0.00), "yaw": -2.45},
        "izquierda":             {"loc": (-1.80, -0.75, 0.00), "yaw": 0.40},
        "derecha":               {"loc": ( 1.80, -0.75, 0.00), "yaw": -0.40},
        "centro":                {"loc": ( 0.00, -0.75, 0.00), "yaw": 0.0},
        "fondo":                 {"loc": ( 0.00,  2.40, 0.60), "yaw": 0.0},
    },
    "templete_politico": {
        "atril":                 {"loc": ( 0.00,  1.78, 0.60), "yaw": 0.0},
        "frente_izq":            {"loc": (-1.75, -0.85, 0.00), "yaw": 2.45},
        "frente_der":            {"loc": ( 1.75, -0.85, 0.00), "yaw": -2.45},
        "izquierda":             {"loc": (-1.85,  1.80, 0.60), "yaw": 0.25},
        "derecha":               {"loc": ( 1.85,  1.80, 0.60), "yaw": -0.25},
        "centro":                {"loc": ( 0.00,  1.78, 0.60), "yaw": 0.0},
    },
    "evento_campana": {
        "atril":                 {"loc": ( 0.00,  1.78, 0.60), "yaw": 0.0},
        "frente_izq":            {"loc": (-1.75, -0.85, 0.00), "yaw": 2.45},
        "frente_der":            {"loc": ( 1.75, -0.85, 0.00), "yaw": -2.45},
        "centro":                {"loc": ( 0.00, -0.75, 0.00), "yaw": 0.0},
    },
    "mansion_lujo": {
        "centro":                {"loc": ( 0.00,  0.00, 0.00), "yaw": 0.0},
        "izquierda":             {"loc": (-1.65,  0.10, 0.00), "yaw": 0.32},
        "derecha":               {"loc": ( 1.65,  0.10, 0.00), "yaw": -0.32},
        "fondo":                 {"loc": ( 0.00,  1.45, 0.00), "yaw": 0.0},
        "primer_plano":          {"loc": ( 0.00, -0.95, 0.00), "yaw": 0.0},
        "sentado_silla":         {"loc": ( 0.00,  2.25, 0.26), "yaw": 0.0, "seated": True},
    },
    "mente_sala_control": {
        "centro":                {"loc": ( 0.00,  0.15, 0.00), "yaw": 0.0},
        "izquierda":             {"loc": (-1.45,  0.25, 0.00), "yaw": 0.30},
        "derecha":               {"loc": ( 1.45,  0.25, 0.00), "yaw": -0.30},
        "fondo":                 {"loc": ( 0.00,  2.55, 0.00), "yaw": 0.0},
    },
}

# Anclajes genericos seguros para cualquier cuarto modular (evitan el escritorio por defecto en y=+1.6!)
GENERIC_ROOM_ANCHORS: dict[str, dict[str, Any]] = {
    "centro":                {"loc": ( 0.00, -0.45, 0.00), "yaw": 0.0},
    "izquierda":             {"loc": (-1.45, -0.35, 0.00), "yaw": 0.32},
    "derecha":               {"loc": ( 1.45, -0.35, 0.00), "yaw": -0.32},
    "frente_izq":            {"loc": (-1.35, -0.95, 0.00), "yaw": 0.28},
    "frente_der":            {"loc": ( 1.35, -0.95, 0.00), "yaw": -0.28},
    "atras_izq":             {"loc": (-1.65,  0.45, 0.00), "yaw": 0.20},
    "atras_der":             {"loc": ( 1.65,  0.45, 0.00), "yaw": -0.20},
    "fondo":                 {"loc": ( 0.00,  0.45, 0.00), "yaw": 0.0},
    "primer_plano":          {"loc": ( 0.00, -1.35, 0.00), "yaw": 0.0},
    "junto_a_puerta":        {"loc": (-2.15, -1.65, 0.00), "yaw": 0.55},
    "puerta_umbral":         {"loc": (-2.15, -2.05, 0.00), "yaw": math.pi - 0.35},
    "frente_mostrador":      {"loc": ( 0.00,  0.25, 0.00), "yaw": math.pi},
    "detras_mostrador":      {"loc": ( 0.00,  2.45, 0.00), "yaw": 0.0},
    "superficie_mostrador":  {"loc": ( 0.00,  1.50, 0.90), "yaw": 0.0, "es_superficie": True},
    "sentado_silla":         {"loc": ( 0.00,  2.40, 0.24), "yaw": 0.0, "seated": True},
    "junto_ventana":         {"loc": ( 2.40,  0.20, 0.00), "yaw": -0.85},
    "frente_casa":           {"loc": ( 0.00, -0.85, 0.00), "yaw": 0.0},
    "banqueta_norte_centro": {"loc": ( 0.00, -0.45, 0.00), "yaw": 0.0},
    "banqueta_norte_izq":    {"loc": (-1.45, -0.45, 0.00), "yaw": 0.32},
    "banqueta_norte_der":    {"loc": ( 1.45, -0.45, 0.00), "yaw": -0.32},
    "banqueta_sur_centro":   {"loc": ( 0.00, -1.55, 0.00), "yaw": math.pi},
    "calle_centro":          {"loc": ( 0.00, -1.20, 0.00), "yaw": 0.0},
    "junto_bache":           {"loc": (-1.20, -1.10, 0.00), "yaw": 0.30},
    "atril":                 {"loc": ( 0.00,  0.45, 0.00), "yaw": 0.0},
}


def get_escenario_origin(escenario_id: str) -> tuple[float, float, float]:
    """Devuelve el origen canonico en mundo donde se construye cada escenario."""
    if escenario_id in ("inauguracion_obra", "templete_politico", "evento_campana"):
        return (-18.0, 2.2, 0.02)
    return (0.0, 0.0, 0.0)


def resolver_posicion_semantica(
    escenario_id: str,
    pos_spec: Any,
    origin: tuple[float, float, float] | None = None,
    resolved_chars: dict[str, dict[str, Any]] | None = None,
    pos_ref: str | None = None,
    extra_anchors: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Convierte una posicion semantica o coordenada explicita en:
      {"loc": [x, y, z], "yaw": float, "seated": bool, "fuente": str}
    """
    ox, oy, oz = origin if origin is not None else get_escenario_origin(escenario_id)

    # 1. Coordenadas explicitas forzadas por el guionista
    if isinstance(pos_spec, (list, tuple)) and len(pos_spec) >= 2:
        x = float(pos_spec[0])
        y = float(pos_spec[1])
        z = float(pos_spec[2]) if len(pos_spec) >= 3 else oz
        return {"loc": [x, y, z], "yaw": 0.0, "seated": False, "fuente": "coordenada_explicita"}

    key = str(pos_spec or "centro").strip()

    # 2. Posiciones relativas a otro personaje ('detras_personaje', 'junto_personaje')
    if key in ("detras_personaje", "junto_personaje") or key.startswith(("detras_personaje:", "junto_personaje:")):
        ref_id = pos_ref
        if ":" in key:
            base_k, ref_id = key.split(":", 1)
        else:
            base_k = key
        rc = resolved_chars or {}
        if ref_id and ref_id in rc:
            rloc = rc[ref_id]["loc"]
            ryaw = rc[ref_id]["yaw"]
        elif rc:
            first = next(iter(rc.values()))
            rloc, ryaw = first["loc"], first["yaw"]
        else:
            rloc, ryaw = [ox, oy, oz], 0.0
        if base_k == "detras_personaje":
            # +Y en marco local del personaje es detras de su espalda
            bx = rloc[0] - math.sin(ryaw) * 1.15
            by = rloc[1] + math.cos(ryaw) * 1.15
            return {"loc": [round(bx, 3), round(by, 3), rloc[2]], "yaw": ryaw, "seated": False, "fuente": f"relativo:{key}"}
        # junto_personaje -> 1.20 m a su lado derecho
        jx = rloc[0] + math.cos(ryaw) * 1.20
        jy = rloc[1] + math.sin(ryaw) * 1.20
        return {"loc": [round(jx, 3), round(jy, 3), rloc[2]], "yaw": ryaw, "seated": False, "fuente": f"relativo:{key}"}

    # 3. Buscar en anclajes especificos del escenario
    scen_map = ESCENARIO_ANCHORS.get(escenario_id, {})
    is_colonia_zone = escenario_id.startswith("COLONIA_")
    if key in scen_map:
        cfg = scen_map[key]
        lx, ly, lz = cfg["loc"]
        loc = [lx, ly, lz] if is_colonia_zone else [ox + lx, oy + ly, oz + lz]
        return {
            "loc": [round(v, 3) for v in loc],
            "yaw": float(cfg.get("yaw", 0.0)),
            "seated": bool(cfg.get("seated", False)),
            "fuente": f"anclaje:{escenario_id}.{key}",
        }

    # 4. Buscar en anclajes devueltos dinamicamente por escenarios_v4.load_escenario()
    if extra_anchors and key in extra_anchors and isinstance(extra_anchors[key], (list, tuple)) and len(extra_anchors[key]) >= 3:
        v = extra_anchors[key]
        return {"loc": [round(float(v[0]), 3), round(float(v[1]), 3), round(float(v[2]), 3)], "yaw": 0.0, "seated": False, "fuente": f"dinamico:{key}"}

    # 5. Anclaje generico seguro relativo al origen del escenario
    if key in GENERIC_ROOM_ANCHORS:
        cfg = GENERIC_ROOM_ANCHORS[key]
        lx, ly, lz = cfg["loc"]
        return {
            "loc": [round(ox + lx, 3), round(oy + ly, 3), round(oz + lz, 3)],
            "yaw": float(cfg.get("yaw", 0.0)),
            "seated": bool(cfg.get("seated", False)),
            "fuente": f"generico:{key}",
        }

    raise ValueError(
        f"No se pudo resolver la posicion semantica '{key}' en el escenario '{escenario_id}'. "
        f"Anclajes disponibles: {sorted(set(scen_map.keys()) | set(GENERIC_ROOM_ANCHORS.keys()))[:16]}"
    )


def yaw_hacia_objetivo(origen_xy: tuple[float, float], objetivo_xy: tuple[float, float], clamp_frontal: bool = False) -> float:
    """
    Calcula yaw en nuestra convencion (frente = -Y cuando yaw=0; +X = yaw=+pi/2; +Y = yaw=pi).
    Si `clamp_frontal=True`, mantiene un angulo 3/4 legible hacia camara cuando conversan en linea.
    """
    dx = objetivo_xy[0] - origen_xy[0]
    dy = objetivo_xy[1] - origen_xy[1]
    if math.hypot(dx, dy) < 0.05:
        return 0.0
    yaw = math.atan2(dx, -dy)
    if clamp_frontal:
        # Limitar giro extremo si estan en banqueta mirando de lado para que se les vea bien el rostro
        if abs(yaw) > 1.25 and dy > -0.35:
            yaw = math.copysign(0.85, yaw)
    return round(yaw, 4)


def resolver_posiciones_toma(
    shot: dict[str, Any],
    origin: tuple[float, float, float] | None = None,
    extra_anchors: dict[str, Any] | None = None,
    min_sep_m: float = 0.78,
    auto_separar: bool = False,
) -> dict[str, dict[str, Any]]:
    """
    Resuelve todas las posiciones y orientaciones iniciales de los personajes de una toma.
    Ajusta automaticamente la orientacion natural hacia `mirada` y comprueba separacion minima.
    """
    esc = shot["escenario"]
    orig = origin if origin is not None else get_escenario_origin(esc)
    resolved: dict[str, dict[str, Any]] = {}

    # Primera pasada: resolver posiciones base
    for ch in shot.get("personajes", []):
        cid = ch["id"]
        pos_info = resolver_posicion_semantica(
            esc, ch.get("pos", "centro"),
            origin=orig,
            resolved_chars=resolved,
            pos_ref=ch.get("pos_ref"),
            extra_anchors=extra_anchors,
        )
        if ch.get("yaw") is not None:
            pos_info["yaw"] = float(ch["yaw"])
            pos_info["yaw_explicito"] = True
        else:
            pos_info["yaw_explicito"] = False
        if ch.get("sentado"):
            pos_info["seated"] = True
        resolved[cid] = pos_info

    # Segunda pasada: ajustar yaw natural hacia `mirada` cuando no fue forzado explicitamente
    for ch in shot.get("personajes", []):
        cid = ch["id"]
        info = resolved[cid]
        if info.get("yaw_explicito"):
            continue
        mir = ch.get("mirada")
        if isinstance(mir, str) and mir in resolved and mir != cid:
            # En mostradores de interior, conservar el 3/4 calibrado para no dar la espalda completa a camara
            if info["fuente"].endswith(("cliente_mostrador_1", "cliente_mostrador_2", "frente_mostrador")):
                continue
            clamp = esc.startswith("COLONIA_")
            info["yaw"] = yaw_hacia_objetivo(
                (info["loc"][0], info["loc"][1]),
                (resolved[mir]["loc"][0], resolved[mir]["loc"][1]),
                clamp_frontal=clamp,
            )
        elif mir == "camara":
            # Mirar frontalmente hacia el lado abierto de camara (-Y)
            info["yaw"] = 0.0

    # Tercera pasada: comprobar separacion entre personajes
    ids = list(resolved.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = resolved[ids[i]], resolved[ids[j]]
            dx = b["loc"][0] - a["loc"][0]
            dy = b["loc"][1] - a["loc"][1]
            dz = abs(b["loc"][2] - a["loc"][2])
            dist = math.hypot(dx, dy)
            if dist < min_sep_m and dz < 1.1:
                if auto_separar:
                    ux, uy = (dx / dist, dy / dist) if dist > 1e-4 else (1.0, 0.0)
                    push = (min_sep_m - dist) * 0.55
                    a["loc"][0] = round(a["loc"][0] - ux * push, 3)
                    a["loc"][1] = round(a["loc"][1] - uy * push, 3)
                    b["loc"][0] = round(b["loc"][0] + ux * push, 3)
                    b["loc"][1] = round(b["loc"][1] + uy * push, 3)
                else:
                    raise ValueError(
                        f"Personajes '{ids[i]}' y '{ids[j]}' demasiado cercanos ({dist:.2f} m < {min_sep_m:.2f} m) "
                        f"en escenario '{esc}'."
                    )

    return resolved
