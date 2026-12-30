"""
Presets reutilizables de lenguaje de cámara vertical 9:16 (1080x1920 @ 30fps) para "El Brian".
Mantiene siempre lentes 22–42 mm, clip_start=0.25, DOF suave y composición segura
(>250 px libres arriba y >400 px libres abajo para subtítulos karaoke #FFD633).

Incluye:
  - 10 presets base (`PRESETS`) compatibles con todos los episodios anteriores.
  - Variantes de composición vertical inteligente (`make_framing_camera`) para personajes
    individuales y grupos de diferentes estaturas (niño+adulto, mostrador, conversación, reacción).
  - Integración directa con el validador preventivo `validar_camaras.py`.
"""

import math
import bpy
import mathutils

PRESETS = {
    "plano_abierto":   {"dist": 6.8, "dz": 0.40, "dx": 0.0,  "lens": 22.0, "fstop": 6.4},
    "plano_medio":     {"dist": 4.2, "dz": 0.15, "dx": 0.0,  "lens": 28.0, "fstop": 5.2},
    "primer_plano":    {"dist": 2.4, "dz": 0.08, "dx": 0.0,  "lens": 40.0, "fstop": 4.2},
    "sobre_hombro":    {"dist": 3.4, "dz": 0.12, "dx": 0.95, "lens": 32.0, "fstop": 4.8},
    "reaccion":        {"dist": 2.7, "dz": 0.10, "dx": -0.35,"lens": 38.0, "fstop": 4.5},
    "dos_personajes":  {"dist": 4.8, "dz": 0.18, "dx": 0.0,  "lens": 26.0, "fstop": 5.6},
    "altura_brian":    {"dist": 3.6, "dz": -0.15,"dx": 0.0,  "lens": 28.0, "fstop": 5.2},
    "altura_adulto":   {"dist": 3.8, "dz": 0.28, "dx": 0.0,  "lens": 28.0, "fstop": 5.2},
    "establecimiento": {"dist": 14.0,"dz": 3.80, "dx": -3.5, "lens": 22.0, "fstop": 8.0},
    "mirada_camara":   {"dist": 2.6, "dz": 0.05, "dx": 0.0,  "lens": 38.0, "fstop": 4.4},
}

# Variantes especializadas para encuadre vertical 9:16 por tipo de escena y diferencia de estaturas
FRAMING_VARIANTS = {
    "conversacion_dos":     {"dist": 4.1, "lens": 30.0, "fstop": 5.0, "z_ratio": 0.68, "cam_dz": 0.08},
    "nino_adulto":          {"dist": 4.4, "lens": 28.0, "fstop": 5.2, "z_ratio": 0.66, "cam_dz": 0.02},
    "mostrador_dos":        {"dist": 3.9, "lens": 28.0, "fstop": 5.0, "z_ratio": 0.68, "cam_dz": 0.10},
    "reaccion_cercana":     {"dist": 2.5, "lens": 38.0, "fstop": 4.4, "z_ratio": 0.74, "cam_dz": 0.04},
    "cuarta_pared":         {"dist": 2.6, "lens": 36.0, "fstop": 4.4, "z_ratio": 0.72, "cam_dz": 0.04},
    "seguimiento_caminata": {"dist": 5.2, "lens": 26.0, "fstop": 5.8, "z_ratio": 0.56, "cam_dz": 0.16},
    "grupo_tres_mas":       {"dist": 6.4, "lens": 24.0, "fstop": 6.4, "z_ratio": 0.58, "cam_dz": 0.24},
}


def make_preset_camera(name, preset, target_loc, facing_yaw=0.0, fstop_override=None, lens_override=None,
                       validate=False, subject_objs=None, strict_validate=True):
    """
    Crea y posiciona una cámara vertical 9:16 mirando al punto target_loc desde el frente del personaje.
    facing_yaw=0 significa que el personaje mira a -Y (cámara se coloca en -Y mirando a +Y).
    facing_yaw=math.pi significa que el personaje mira a +Y (cámara se coloca en +Y mirando a -Y).
    Si validate=True, ejecuta validar_camaras.validar_camara_toma() de forma preventiva.
    """
    cfg = PRESETS.get(preset, PRESETS["plano_medio"])
    tx, ty, tz = target_loc
    dist = cfg["dist"]
    fx = math.sin(facing_yaw)
    fy = -math.cos(facing_yaw)
    rx = math.cos(facing_yaw)
    ry = math.sin(facing_yaw)

    cam_loc = mathutils.Vector((
        tx + fx * dist + rx * cfg["dx"],
        ty + fy * dist + ry * cfg["dx"],
        max(0.45, tz + cfg["dz"]),
    ))
    tgt = mathutils.Vector((tx, ty, tz))

    cdata = bpy.data.cameras.new(name)
    cdata.clip_start = 0.25
    cdata.clip_end = 450.0
    cdata.lens = lens_override if lens_override is not None else cfg["lens"]
    cdata.dof.use_dof = True
    cdata.dof.focus_distance = (tgt - cam_loc).length
    cdata.dof.aperture_fstop = fstop_override if fstop_override is not None else cfg["fstop"]

    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    cobj.location = cam_loc
    cobj.rotation_euler = (tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
    if validate:
        import validar_camaras as vcam
        vcam.validar_camara_toma(
            bpy.context.scene, cobj,
            frames=[bpy.context.scene.frame_current],
            subject_objs=subject_objs,
            shot_name=name,
            strict=strict_validate,
        )
    return cobj


def make_framing_camera(
    name: str,
    rigs: list,
    variante: str = "conversacion_dos",
    facing_yaw: float = 0.0,
    look_room: float = 0.0,
    dist_override: float | None = None,
    lens_override: float | None = None,
    fstop_override: float | None = None,
    validate: bool = False,
    strict_validate: bool = True,
):
    """
    Crea una cámara vertical 9:16 calibrada automáticamente a las posiciones y estaturas reales
    de 1 o varios personajes (soporta diferencias de estatura niño/adulto y aire de mirada `look_room`).
    """
    cfg = FRAMING_VARIANTS.get(variante, FRAMING_VARIANTS["conversacion_dos"])
    roots = [r["root"] if isinstance(r, dict) else r for r in rigs]
    xs = [o.location.x for o in roots]
    ys = [o.location.y for o in roots]
    zs = [o.location.z for o in roots]
    # Altura aproximada real de cada personaje (modelo base ~2.55 m * scale.z)
    tops = [o.location.z + 2.55 * (abs(o.scale.z) or 1.0) for o in roots]

    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    min_z = min(zs)
    max_top = max(tops)
    avg_h = max_top - min_z
    # Punto de mira ligeramente por debajo de la cabeza para reservar >250px arriba y >400px abajo
    tz = min_z + avg_h * cfg["z_ratio"]

    # Separación horizontal de grupo amplía ligeramente la distancia para no recortar brazos/gestos
    span = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    dist = dist_override if dist_override is not None else (cfg["dist"] + max(0.0, span - 1.6) * 0.72)

    fx = math.sin(facing_yaw)
    fy = -math.cos(facing_yaw)
    rx = math.cos(facing_yaw)
    ry = math.sin(facing_yaw)

    # look_room desplaza suavemente el target hacia la dirección de la mirada del personaje
    tgt = mathutils.Vector((cx + rx * look_room, cy + ry * look_room, tz))
    cam_loc = mathutils.Vector((
        tgt.x + fx * dist,
        tgt.y + fy * dist,
        max(0.50, tz + cfg["cam_dz"]),
    ))

    cdata = bpy.data.cameras.new(name)
    cdata.clip_start = 0.25
    cdata.clip_end = 450.0
    cdata.lens = lens_override if lens_override is not None else cfg["lens"]
    cdata.dof.use_dof = True
    cdata.dof.focus_distance = (tgt - cam_loc).length
    cdata.dof.aperture_fstop = fstop_override if fstop_override is not None else cfg["fstop"]

    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    cobj.location = cam_loc
    cobj.rotation_euler = (tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()

    if validate:
        import validar_camaras as vcam
        vcam.validar_camara_toma(
            bpy.context.scene, cobj,
            frames=[bpy.context.scene.frame_current],
            subject_objs=roots,
            shot_name=name,
            strict=strict_validate,
        )
    return cobj
