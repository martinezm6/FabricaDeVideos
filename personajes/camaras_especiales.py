"""
Ampliación de 40 Cámaras Cinematográficas Especiales v3.0 para "El Brian" (Sección 7).

Mantiene 100% compatibilidad con `camaras_preset.py` y se integra directamente con
`validar_camaras.py` mediante excepciones narrativas explícitas y auditables
(`POV_FIRST_PERSON`, `DETAIL_CROP_OK`, `INTERIOR_ENCLOSURE_OK`, `DREAM_SURREAL_OK`).
"""

import math
import bpy
import mathutils


# Catálogo completo de los 40 presets cinematográficos especiales
SPECIAL_CAMERA_PRESETS = {
    "pov_brian":             {"type": "pov",   "eye_z": 1.98, "lens": 24.0, "exc": ["POV_FIRST_PERSON"]},
    "pov_kevin":             {"type": "pov",   "eye_z": 1.72, "lens": 24.0, "exc": ["POV_FIRST_PERSON"]},
    "pov_adulto":            {"type": "pov",   "eye_z": 2.28, "lens": 26.0, "exc": ["POV_FIRST_PERSON"]},
    "pov_solovino":          {"type": "pov",   "eye_z": 0.48, "lens": 22.0, "exc": ["POV_FIRST_PERSON"]},
    "altura_nino":           {"dist": 3.6, "dz": -0.25, "dx": 0.0,  "lens": 28.0, "fstop": 5.2},
    "ras_de_suelo":          {"dist": 4.2, "dz": -1.10, "dx": 0.0,  "lens": 24.0, "fstop": 5.6},
    "interior_refrigerador": {"dist": 1.65,"dz": -0.10, "dx": 0.0,  "lens": 20.0, "fstop": 4.5, "exc": ["INTERIOR_ENCLOSURE_OK", "DETAIL_CROP_OK"]},
    "interior_mochila":      {"dist": 1.40,"dz": -0.35, "dx": 0.0,  "lens": 20.0, "fstop": 4.5, "exc": ["INTERIOR_ENCLOSURE_OK", "DETAIL_CROP_OK"]},
    "interior_automovil":    {"dist": 2.10,"dz":  0.08, "dx": 0.35, "lens": 22.0, "fstop": 4.8, "exc": ["INTERIOR_ENCLOSURE_OK"]},
    "detras_de_puerta":      {"dist": 3.4, "dz":  0.05, "dx": -0.85,"lens": 34.0, "fstop": 4.8, "exc": ["INTERIOR_ENCLOSURE_OK"]},
    "desde_ventana":         {"dist": 5.2, "dz":  0.80, "dx": 0.55, "lens": 36.0, "fstop": 5.6, "exc": ["INTERIOR_ENCLOSURE_OK"]},
    "escondida_pared":       {"dist": 4.0, "dz":  0.00, "dx": -1.15,"lens": 35.0, "fstop": 5.0},
    "camara_seguridad":      {"dist": 7.5, "dz":  3.40, "dx": 2.20, "lens": 20.0, "fstop": 8.0},
    "camara_celular":        {"dist": 2.8, "dz": -0.05, "dx": 0.12, "lens": 26.0, "fstop": 4.8, "shake": 0.035},
    "camara_documental":     {"dist": 3.8, "dz":  0.12, "dx": 0.30, "lens": 34.0, "fstop": 4.6, "shake": 0.022},
    "camara_entrevista":     {"dist": 2.6, "dz":  0.06, "dx": 0.38, "lens": 40.0, "fstop": 4.0},
    "camara_deportiva":      {"dist": 8.8, "dz":  2.40, "dx": -1.80,"lens": 28.0, "fstop": 6.8},
    "aerea_barrio":          {"dist": 22.0,"dz": 14.50, "dx": -6.00,"lens": 24.0, "fstop": 9.0},
    "cenital":               {"dist": 0.35,"dz":  7.50, "dx": 0.0,  "lens": 26.0, "fstop": 7.0},
    "orbital":               {"dist": 4.2, "dz":  0.35, "dx": 0.0,  "lens": 30.0, "fstop": 5.0, "motion": "orbital"},
    "acercamiento_dramatico":{"dist": 4.8, "dz":  0.12, "dx": 0.0,  "lens": 34.0, "fstop": 4.4, "motion": "push_in"},
    "alejamiento_revelacion":{"dist": 2.4, "dz":  0.08, "dx": 0.0,  "lens": 28.0, "fstop": 5.0, "motion": "pull_out"},
    "zoom_comico_repentino": {"dist": 4.2, "dz":  0.08, "dx": 0.0,  "lens": 26.0, "fstop": 4.6, "motion": "snap_zoom"},
    "contrapicado_heroico":  {"dist": 3.4, "dz": -0.95, "dx": 0.0,  "lens": 24.0, "fstop": 4.8},
    "picado_vulnerabilidad": {"dist": 3.8, "dz":  1.95, "dx": 0.0,  "lens": 28.0, "fstop": 5.2},
    "plano_detalle_objeto":  {"dist": 1.35,"dz":  0.05, "dx": 0.0,  "lens": 45.0, "fstop": 3.5, "exc": ["DETAIL_CROP_OK"]},
    "plano_detalle_ojos":    {"dist": 1.15,"dz":  0.12, "dx": 0.0,  "lens": 56.0, "fstop": 3.2, "exc": ["DETAIL_CROP_OK"]},
    "plano_detalle_manos":   {"dist": 1.45,"dz": -0.25, "dx": 0.15, "lens": 44.0, "fstop": 3.6, "exc": ["DETAIL_CROP_OK"]},
    "seguimiento_lateral":   {"dist": 5.2, "dz":  0.15, "dx": 0.0,  "lens": 28.0, "fstop": 5.6, "side": True},
    "seguimiento_atras":     {"dist": 4.4, "dz":  0.55, "dx": 0.0,  "lens": 26.0, "fstop": 5.6, "behind": True},
    "persecucion":           {"dist": 3.8, "dz":  0.22, "dx": -0.45,"lens": 24.0, "fstop": 5.2, "shake": 0.055},
    "temblorosa_controlada": {"dist": 3.6, "dz":  0.10, "dx": 0.0,  "lens": 30.0, "fstop": 5.0, "shake": 0.060},
    "inclinacion_dramatica": {"dist": 3.6, "dz": -0.15, "dx": 0.0,  "lens": 26.0, "fstop": 4.8, "dutch_deg": 14.0},
    "videojuego_lateral":    {"dist": 8.6, "dz":  0.40, "dx": 0.0,  "lens": 36.0, "fstop": 8.0, "side": True},
    "isometrica":            {"dist": 11.5,"dz":  6.80, "dx": 6.80, "lens": 38.0, "fstop": 8.0},
    "plano_contraplano":     {"dist": 3.0, "dz":  0.08, "dx": 0.72, "lens": 35.0, "fstop": 4.4},
    "transferencia_enfoque": {"dist": 3.8, "dz":  0.10, "dx": 0.40, "lens": 38.0, "fstop": 2.4, "motion": "rack_focus"},
    "plano_secuencia_barrio":{"dist": 5.0, "dz":  0.25, "dx": 0.40, "lens": 24.0, "fstop": 6.0},
    "silencio_incomodo":     {"dist": 4.6, "dz":  0.06, "dx": 0.0,  "lens": 32.0, "fstop": 5.6},
    "revelacion_oculto":     {"dist": 4.8, "dz":  0.12, "dx": -1.40,"lens": 30.0, "fstop": 5.0, "motion": "reveal_slide"},
}


def make_special_camera(
    name: str,
    preset: str,
    target_loc,
    facing_yaw: float = 0.0,
    frame_start: int = 1,
    frame_end: int = 90,
    validate: bool = False,
    subject_objs=None,
    strict_validate: bool = True,
    extra_exceptions: list[str] | None = None,
):
    """
    Crea y anima (si corresponde) una de las 40 cámaras cinematográficas especiales.
    Se integra con `validar_camaras.py` pasando únicamente las excepciones narrativas explícitas del preset.
    """
    if preset not in SPECIAL_CAMERA_PRESETS:
        raise ValueError(f"Cámara especial desconocida: '{preset}'. Opciones ({len(SPECIAL_CAMERA_PRESETS)}): {list(SPECIAL_CAMERA_PRESETS)}")

    cfg = SPECIAL_CAMERA_PRESETS[preset]
    tx, ty, tz = target_loc
    fx = math.sin(facing_yaw)
    fy = -math.cos(facing_yaw)
    rx = math.cos(facing_yaw)
    ry = math.sin(facing_yaw)

    cdata = bpy.data.cameras.new(name)
    cdata.clip_start = 0.18
    cdata.clip_end = 450.0
    cdata.lens = cfg["lens"]
    cdata.dof.use_dof = True
    cdata.dof.aperture_fstop = cfg.get("fstop", 5.2)

    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)

    if cfg.get("type") == "pov":
        # Cámara en primera persona colocada delante de los ojos mirando hacia donde mira el personaje
        cam_loc = mathutils.Vector((tx + fx * 0.48, ty + fy * 0.48, tz + cfg["eye_z"] - 1.45))
        tgt = cam_loc + mathutils.Vector((fx * 4.5, fy * 4.5, -0.10))
    else:
        dist = cfg["dist"]
        if cfg.get("side"):
            cam_loc = mathutils.Vector((tx + rx * dist, ty + ry * dist, max(0.35, tz + cfg["dz"])))
        elif cfg.get("behind"):
            cam_loc = mathutils.Vector((tx - fx * dist, ty - fy * dist, max(0.35, tz + cfg["dz"])))
        else:
            cam_loc = mathutils.Vector((tx + fx * dist + rx * cfg.get("dx", 0.0), ty + fy * dist + ry * cfg.get("dx", 0.0), max(0.28, tz + cfg["dz"])))
        tgt = mathutils.Vector((tx, ty, tz))

    cobj.location = cam_loc
    rot = (tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
    if cfg.get("dutch_deg"):
        rot.rotate_axis("Z", math.radians(cfg["dutch_deg"]))
    cobj.rotation_euler = rot
    cdata.dof.focus_distance = max(0.5, (tgt - cam_loc).length)

    # Movimientos animados propios del preset (orbital, push_in, pull_out, snap_zoom, shake, rack_focus, reveal_slide)
    motion = cfg.get("motion")
    shake = cfg.get("shake", 0.0)
    if motion or shake > 0.0:
        span = max(1, frame_end - frame_start)
        for f in range(frame_start, frame_end + 1):
            u = (f - frame_start) / span
            us = u * u * (3.0 - 2.0 * u)
            loc_f = cam_loc.copy()
            lens_f = cfg["lens"]
            fdist_f = (tgt - cam_loc).length

            if motion == "orbital":
                ang = facing_yaw + (u - 0.5) * 1.45
                loc_f = mathutils.Vector((tx + math.sin(ang) * cfg["dist"], ty - math.cos(ang) * cfg["dist"], max(0.35, tz + cfg["dz"])))
            elif motion == "push_in":
                loc_f = cam_loc.lerp(tgt + (cam_loc - tgt).normalized() * 1.65, us)
            elif motion == "pull_out":
                loc_f = cam_loc.lerp(tgt + (cam_loc - tgt).normalized() * 7.2, us)
            elif motion == "snap_zoom":
                u_snap = max(0.0, min(1.0, (u - 0.45) / 0.14))
                lens_f = cfg["lens"] + 26.0 * (u_snap * u_snap * (3.0 - 2.0 * u_snap))
            elif motion == "rack_focus":
                fdist_f = 2.1 + 3.2 * us
            elif motion == "reveal_slide":
                loc_f = cam_loc + mathutils.Vector((rx * 2.4 * us, ry * 2.4 * us, 0.0))

            if shake > 0.0:
                t = f / 30.0
                loc_f += mathutils.Vector((
                    shake * math.sin(t * 7.3) + shake * 0.4 * math.cos(t * 13.1),
                    shake * 0.5 * math.cos(t * 5.7),
                    shake * 0.8 * math.sin(t * 9.2),
                ))

            cobj.location = loc_f
            rot_f = (tgt - loc_f).to_track_quat("-Z", "Y").to_euler()
            if cfg.get("dutch_deg"):
                rot_f.rotate_axis("Z", math.radians(cfg["dutch_deg"]))
            cobj.rotation_euler = rot_f
            cdata.lens = lens_f
            cdata.dof.focus_distance = max(0.4, fdist_f)
            cobj.keyframe_insert(data_path="location", frame=f)
            cobj.keyframe_insert(data_path="rotation_euler", frame=f)
            cdata.keyframe_insert(data_path="lens", frame=f)
            cdata.dof.keyframe_insert(data_path="focus_distance", frame=f)

    if validate:
        import validar_camaras as vcam
        excs = list(cfg.get("exc", [])) + list(extra_exceptions or [])
        vcam.validar_camara_toma(
            bpy.context.scene, cobj,
            frames=[frame_start, (frame_start + frame_end) // 2, frame_end] if frame_end > frame_start else [frame_start],
            subject_objs=subject_objs,
            shot_name=name,
            strict=strict_validate,
            narrative_exceptions=excs,
        )
    return cobj
