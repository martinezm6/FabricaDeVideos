"""
Director Automatico de Fotografia y Recuperacion Visual de Camaras V5.0 para "El Brian".

Integra todos los presets de `camaras_preset.py` (10 base + 7 framing vertical) y
`camaras_especiales.py` (40 camaras especiales), mas el modo inteligente `AUTO`.

Respeta:
  - Formato vertical 9:16 (1080x1920) y margenes seguros (>250 px arriba, >400 px abajo).
  - Altura real incluyendo copas completas de gorras y accesorios (`char_height`).
  - Eje de accion de 180 grados en conversaciones.
  - Validacion preventiva multi-frame (`validar_camaras.py`) durante todo el movimiento.
  - Recuperacion automatica ordenada (hasta `max_attempts` intentos) ante problemas
    recuperables, deteniendo la toma con error claro si el encuadre es irrecuperable.
"""

from __future__ import annotations

import math
from typing import Any

from motor_v5.entorno import ensure_paths_on_syspath
from motor_v5.registro_recursos import ACCIONES_CUARTA_PARED

ensure_paths_on_syspath()

# Presets cerrados o de reaccion que enfocan de forma natural a un solo sujeto protagonista
# cuando el guion no especifica `camara.objetivo`.
_SINGLE_SUBJECT_PRESETS = {
    "reaccion",
    "reaccion_cercana",
    "primer_plano",
    "mirada_camara",
    "cuarta_pared",
    "camara_entrevista",
    "plano_detalle_ojos",
    "plano_detalle_manos",
}


def _angle_diff_rad(a: float, b: float) -> float:
    """Diferencia angular minima en radianes dentro de [-pi, pi]."""
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def _resolve_focus_ids(
    shot: dict[str, Any],
    preset_id: str,
    cam_cfg: dict[str, Any],
    ctx: dict[str, Any],
    auto_focus: list[str] | None = None,
) -> tuple[list[str] | None, str]:
    """
    Determina de forma reutilizable que sujeto(s) enfoca la camara:
      1. `camara.objetivo` explicito del JSON.
      2. Enfoque sugerido por `_select_auto_camera` cuando `camara.tipo == 'AUTO'`.
      3. En presets cerrados/reaccion (`_SINGLE_SUBJECT_PRESETS`) con multiples personajes,
         selecciona deterministamente al sujeto protagonista de la reaccion (sin hardcodear tomas):
           - En `cuarta_pared` / `mirada_camara`: quien realiza accion de 4ta pared o mira a camara.
           - En el resto: personaje con accion explicita mas temprana, desempatando por FX 3D,
             dialogo activo y orden de declaracion en `personajes`.
      4. En planos medios/abiertos/grupales: `None` (encuadra a todos los sujetos de la toma).
    """
    if cam_cfg.get("objetivo"):
        return [str(cam_cfg["objetivo"])], "explicito_json"
    if auto_focus:
        return list(auto_focus), "auto_camara"
    if preset_id not in _SINGLE_SUBJECT_PRESETS:
        return None, "todos_los_sujetos"

    scene_ids = [
        ch["id"]
        for ch in shot.get("personajes", [])
        if ch["id"] in ctx["rigs"] or ch["id"] in ctx["animals"]
    ]
    if not scene_ids:
        return None, "todos_los_sujetos"
    if len(scene_ids) == 1:
        return [scene_ids[0]], "unico_personaje"

    if preset_id in ("cuarta_pared", "mirada_camara"):
        fw_actors = {a["personaje"] for a in shot.get("acciones", []) if a.get("accion") in ACCIONES_CUARTA_PARED}
        for cid in scene_ids:
            if cid in fw_actors:
                return [cid], "auto_sujeto_cuarta_pared"
        for ch in shot.get("personajes", []):
            if ch["id"] in scene_ids and ch.get("mirada") == "camara":
                return [ch["id"]], "auto_sujeto_cuarta_pared"

    fx_chars = {fx.get("personaje") for fx in shot.get("fx_comedia", []) if fx.get("personaje") in scene_ids}
    dlg_chars = {d.get("personaje") for d in shot.get("dialogos", []) if d.get("personaje") in scene_ids}
    earliest_act: dict[str, float] = {}
    for acc in shot.get("acciones", []):
        pid = acc.get("personaje")
        if pid in scene_ids:
            t0 = float(acc.get("inicio_s", 0.0))
            if pid not in earliest_act or t0 < earliest_act[pid]:
                earliest_act[pid] = t0

    def _priority_key(idx_cid: tuple[int, str]) -> tuple[int, float, int, int, int]:
        idx, cid = idx_cid
        has_act = 0 if cid in earliest_act else 1
        act_t0 = earliest_act.get(cid, 1e9)
        has_fx = 0 if cid in fx_chars else 1
        has_dlg = 0 if cid in dlg_chars else 1
        return (has_act, act_t0, has_fx, has_dlg, idx)

    chosen = min(enumerate(scene_ids), key=_priority_key)[1]
    return [chosen], "auto_sujeto_reaccion"


class CameraRecoveryFailedError(RuntimeError):
    """Se lanza cuando una toma no logra pasar validar_camaras tras agotar los intentos automaticos."""


def _compute_subjects_bounds(rigs_dict: dict[str, Any], animals_dict: dict[str, Any], focus_ids: list[str] | None = None):
    """Calcula centroide, estatura real maxima (incluyendo gorras) y ancho de los sujetos."""
    import estudio_showcase as est_sh

    all_objs = []
    if focus_ids:
        for fid in focus_ids:
            if fid in rigs_dict:
                all_objs.append(rigs_dict[fid]["root"])
            elif fid in animals_dict:
                all_objs.append(animals_dict[fid]["root"])
    if not all_objs:
        all_objs = [r["root"] for r in rigs_dict.values()] + [a["root"] for a in animals_dict.values()]
    if not all_objs:
        return {"roots": [], "cx": 0.0, "cy": 0.0, "min_z": 0.0, "max_top": 2.4, "span": 1.0, "avg_h": 2.4}

    xs = [o.location.x for o in all_objs]
    ys = [o.location.y for o in all_objs]
    zs = [o.location.z for o in all_objs]
    tops = [o.location.z + est_sh.char_height(o) for o in all_objs]
    return {
        "roots": all_objs,
        "cx": sum(xs) / len(xs),
        "cy": sum(ys) / len(ys),
        "min_z": min(zs),
        "max_top": max(tops),
        "span": math.hypot(max(xs) - min(xs), max(ys) - min(ys)),
        "avg_h": max(0.8, max(tops) - min(zs)),
    }


def _select_auto_camera(shot: dict[str, Any], ctx: dict[str, Any]) -> tuple[str, list[str] | None]:
    """Selecciona automaticamente el mejor encuadre cuando camara == 'AUTO'."""
    chars = shot.get("personajes", [])
    n = len(chars)
    acts = shot.get("acciones", [])
    movs = shot.get("movimientos", [])
    esc = shot["escenario"]

    if any(a["accion"] in ACCIONES_CUARTA_PARED for a in acts) and n == 1:
        return "cuarta_pared", [chars[0]["id"]]
    if movs:
        return "seguimiento_caminata", None
    if esc.startswith("interior_") and any(c.get("pos") in ("detras_mostrador", "cliente_mostrador_1", "frente_mostrador") for c in chars):
        return "mostrador_dos", None
    if n == 1:
        return "plano_medio", [chars[0]["id"]]
    if n == 2:
        return "conversacion_dos", None
    if n >= 3:
        return "grupo_tres_mas", None
    return "plano_medio", None


def _default_facing_yaw_for_shot(
    ctx: dict[str, Any],
    cam_cfg: dict[str, Any],
    preset_id: str = "plano_medio",
    focus_ids: list[str] | None = None,
) -> tuple[float, str]:
    """
    Determina la direccion azimutal `facing_yaw` (en radianes) desde la cual la camara mira al sujeto,
    respetando la convencion del proyecto (`yaw=0` -> frente hacia `-Y`, camara en `-Y` mirando a `+Y`;
    `yaw=pi` -> frente hacia `+Y`, camara en `+Y` mirando a `-Y`) y la regla de 180 grados:
      1. Si el guion especifica `camara.angulo_yaw` (radianes), se aplica directamente (`explicito_json`).
      2. Si no se especifica (`angulo_yaw` es `None`), calcula la orientacion base del escenario
         (`interior_la_guadalupana` +0.28, `interior_tortilleria` -0.25, banqueta sur pi, resto 0.0).
      3. Si el sujeto enfocado (o todos los sujetos activos del encuadre) queda orientado de espaldas
         o muy girado respecto a la camara base del escenario (p. ej. alumno en pupitre con `yaw=pi`
         en plano `reaccion`), alinea `facing_yaw` hacia el frente real del sujeto (`auto_orientacion_sujeto`)
         de forma general y reutilizable sin excepciones por nombre de toma.
    """
    if cam_cfg.get("angulo_yaw") is not None:
        return float(cam_cfg["angulo_yaw"]), "explicito_json"

    esc = ctx["escenario_id"]
    env_yaw = 0.0
    if ctx["is_interior"]:
        if esc == "interior_la_guadalupana":
            # Lado derecho abierto (+X) evita el marco de la puerta ubicado en x=[-2.68..-1.42]
            env_yaw = 0.28
        elif esc == "interior_tortilleria":
            env_yaw = -0.25
        else:
            env_yaw = 0.0
    elif ctx["is_colonia"]:
        ys = [p["loc"][1] for p in ctx["positions"].values()]
        avg_y = sum(ys) / len(ys) if ys else 0.0
        if avg_y < -2.2 and esc in ("COLONIA_CALLE_BRIAN", "COLONIA_GUADALUPANA"):
            env_yaw = math.pi

    positions = ctx.get("positions", {})
    target_ids = [cid for cid in (focus_ids or list(positions.keys())) if cid in positions]

    if len(target_ids) == 1:
        char_yaw = float(positions[target_ids[0]]["yaw"])
        delta = abs(_angle_diff_rad(char_yaw, env_yaw))
        threshold = math.radians(60.0) if preset_id in _SINGLE_SUBJECT_PRESETS else math.radians(95.0)
        if delta > threshold:
            return char_yaw, "auto_orientacion_sujeto"
    elif len(target_ids) > 1:
        yaws = [float(positions[cid]["yaw"]) for cid in target_ids]
        if all(abs(_angle_diff_rad(y, env_yaw)) > math.radians(110.0) for y in yaws):
            mean_yaw = math.atan2(sum(math.sin(y) for y in yaws), sum(math.cos(y) for y in yaws))
            return mean_yaw, "auto_orientacion_grupo"

    return env_yaw, "escenario_defecto"


def _sync_interior_cutaway_walls(ctx: dict[str, Any], cam_obj) -> bool:
    """
    Gestiona de forma general la pared frontal cutaway (`<root>_wFront`) en interiores modulares:
      - Cuando la camara esta fuera o mira hacia `+Y` (encuadre cutaway estandar), mantiene `wFront` oculta.
      - Cuando la camara esta dentro del cuarto mirando hacia `-Y` (p. ej. contraplano o reaccion con
        `facing_yaw ~ pi`), muestra `wFront` para ofrecer un muro real de fondo en lugar del vacio exterior.
    Retorna `True` si `wFront` quedo visible para la camara actual.
    """
    import bpy
    import mathutils

    esc_root = ctx.get("esc_root")
    if not ctx.get("is_interior") or esc_root is None or cam_obj is None:
        return False

    w_front = bpy.data.objects.get(f"{esc_root.name}_wFront")
    if w_front is None:
        return False

    bpy.context.view_layer.update()
    cam_pos = cam_obj.matrix_world.translation
    cam_fwd = (cam_obj.matrix_world.to_quaternion() @ mathutils.Vector((0.0, 0.0, -1.0))).normalized()
    w_front_y = w_front.matrix_world.translation.y
    show_front = bool((cam_pos.y > w_front_y + 0.45) and (cam_fwd.y < -0.25))
    w_front.hide_viewport = not show_front
    w_front.hide_render = not show_front
    bpy.context.view_layer.update()
    return show_front


def _build_camera_object(
    name: str,
    preset_id: str,
    cam_cfg: dict[str, Any],
    ctx: dict[str, Any],
    bounds: dict[str, Any],
    facing_yaw: float,
    frame_start: int,
    frame_end: int,
    z_ratio: float = 0.66,
    dist_mult: float = 1.0,
    dz_add: float = 0.0,
    lens_override: float | None = None,
):
    import bpy
    import mathutils
    import camaras_preset as cp
    import camaras_especiales as ce

    # Caso especial: ubicacion forzada explicita por el guionista (ej. pruebas o planos fijos)
    if cam_cfg.get("ubicacion_forzada"):
        cdata = bpy.data.cameras.new(name)
        cdata.clip_start = 0.25
        cdata.clip_end = 450.0
        cdata.lens = float(lens_override or cam_cfg.get("lente") or 28.0)
        cdata.dof.use_dof = True
        cdata.dof.aperture_fstop = float(cam_cfg.get("fstop") or 5.2)
        cobj = bpy.data.objects.new(name, cdata)
        bpy.context.collection.objects.link(cobj)
        cloc = mathutils.Vector(cam_cfg["ubicacion_forzada"])
        tgt = mathutils.Vector(
            cam_cfg["objetivo_forzado"]
            if cam_cfg.get("objetivo_forzado")
            else (bounds["cx"], bounds["cy"], bounds["min_z"] + bounds["avg_h"] * z_ratio)
        )
        cobj.location = cloc
        cobj.rotation_euler = (tgt - cloc).to_track_quat("-Z", "Y").to_euler()
        cdata.dof.focus_distance = max(0.4, (tgt - cloc).length)
        return cobj, []

    tz = bounds["min_z"] + bounds["avg_h"] * z_ratio + float(cam_cfg.get("altura_offset", 0.0))
    tgt_loc = (bounds["cx"], bounds["cy"], tz)
    lens_use = lens_override if lens_override is not None else cam_cfg.get("lente")
    fstop_use = cam_cfg.get("fstop")
    extra_exc: list[str] = []

    if preset_id in cp.FRAMING_VARIANTS:
        base_d = cp.FRAMING_VARIANTS[preset_id]["dist"] + max(0.0, bounds["span"] - 1.2) * 1.15
        if cam_cfg.get("distancia"):
            base_d = float(cam_cfg["distancia"])
        # En interiores compactos mantener la camara dentro del espacio cutaway abierto (evita marcos frontales)
        if ctx["is_interior"]:
            base_d = min(base_d, 3.65 if ctx["escenario_id"] == "interior_la_guadalupana" else 4.10)
        cobj = cp.make_framing_camera(
            name, bounds["roots"], variante=preset_id,
            facing_yaw=facing_yaw, look_room=float(cam_cfg.get("look_room", 0.0)),
            dist_override=base_d * dist_mult, lens_override=lens_use, fstop_override=fstop_use,
            validate=False,
        )
        cobj.location.z = max(0.45, cobj.location.z + dz_add)
        tgt_v = mathutils.Vector((bounds["cx"], bounds["cy"], tz))
        cobj.rotation_euler = (tgt_v - cobj.location).to_track_quat("-Z", "Y").to_euler()
    elif preset_id in cp.PRESETS:
        cfg_p = cp.PRESETS[preset_id]
        cobj = cp.make_preset_camera(
            name, preset_id, target_loc=tgt_loc, facing_yaw=facing_yaw,
            fstop_override=fstop_use, lens_override=lens_use, validate=False,
        )
        # Ajustar distancia automaticamente si hay varios personajes o dist_mult != 1
        span_extra = max(0.0, bounds["span"] - 1.2) * 1.05
        desired_d = (float(cam_cfg["distancia"]) if cam_cfg.get("distancia") else (cfg_p["dist"] + span_extra)) * dist_mult
        if ctx["is_interior"]:
            desired_d = min(desired_d, 3.70 if ctx["escenario_id"] == "interior_la_guadalupana" else 4.10)
        tgt_v = mathutils.Vector(tgt_loc)
        dir_v = (cobj.location - tgt_v)
        if dir_v.length > 0.05:
            dir_v.normalize()
            cobj.location = tgt_v + dir_v * desired_d
        cobj.location.z = max(0.45, cobj.location.z + dz_add)
        cobj.rotation_euler = (tgt_v - cobj.location).to_track_quat("-Z", "Y").to_euler()
        cobj.data.dof.focus_distance = max(0.4, (tgt_v - cobj.location).length)
    elif preset_id in ce.SPECIAL_CAMERA_PRESETS:
        extra_exc = list(ce.SPECIAL_CAMERA_PRESETS[preset_id].get("exc", []))
        cobj = ce.make_special_camera(
            name, preset_id, target_loc=tgt_loc, facing_yaw=facing_yaw,
            frame_start=frame_start, frame_end=frame_end, validate=False,
        )
        if abs(dist_mult - 1.0) > 0.02 or abs(dz_add) > 0.01 or lens_use is not None:
            tgt_v = mathutils.Vector(tgt_loc)
            dir_v = (cobj.location - tgt_v)
            if dir_v.length > 0.05:
                cobj.location = tgt_v + dir_v.normalized() * (dir_v.length * dist_mult)
            cobj.location.z = max(0.32, cobj.location.z + dz_add)
            cobj.rotation_euler = (tgt_v - cobj.location).to_track_quat("-Z", "Y").to_euler()
            if lens_use is not None:
                cobj.data.lens = float(lens_use)
    else:
        cobj = cp.make_preset_camera(name, "plano_medio", target_loc=tgt_loc, facing_yaw=facing_yaw, validate=False)

    return cobj, extra_exc


def crear_y_validar_camara_toma(
    ctx: dict[str, Any],
    shot_tl: dict[str, Any],
    max_attempts: int = 7,
    allow_auto_recovery: bool = True,
) -> tuple[Any, dict[str, Any]]:
    """
    Crea la camara de la toma, valida todo el movimiento con `validar_camaras.py` y
    aplica recuperacion automatica ordenada si detecta un problema recuperable.
    Si `ubicacion_forzada` falla o se agotan intentos, lanza `CameraRecoveryFailedError`.
    """
    import bpy
    import escena_produccion as esc_prod
    import validar_camaras as vcam

    scene = ctx["scene"]
    shot = ctx["shot"]
    cam_cfg = shot["camara"]
    render_frames = int(shot_tl.get("frames_render", 30))

    preset_raw = cam_cfg["tipo"]
    auto_focus: list[str] | None = None
    if preset_raw == "AUTO":
        preset_id, auto_focus = _select_auto_camera(shot, ctx)
    else:
        preset_id = preset_raw
    focus_ids, focus_source = _resolve_focus_ids(shot, preset_id, cam_cfg, ctx, auto_focus=auto_focus)

    # Muestrear 5 frames a lo largo de TODO el movimiento de la toma
    if render_frames <= 3:
        check_frames = list(range(1, render_frames + 1))
    else:
        check_frames = sorted({
            1,
            max(1, render_frames // 4),
            max(1, render_frames // 2),
            max(1, (render_frames * 3) // 4),
            render_frames,
        })

    # Si hay camara forzada explicitamente sin auto-recuperacion, respetar exactamente para pruebas de error
    forced = bool(cam_cfg.get("ubicacion_forzada"))
    base_yaw, yaw_source = _default_facing_yaw_for_shot(ctx, cam_cfg, preset_id=preset_id, focus_ids=focus_ids)
    narrative_excs = list(cam_cfg.get("excepciones", [])) + list(shot.get("excepciones_visuales", []))

    # Estrategias ordenadas de 7 pasos de recuperacion automatica (Seccion 11):
    # - `framing_steps`: cuando el sujeto queda recortado o fuera del encuadre.
    # - `occlusion_steps`: cuando la camara cae dentro de un solido o hay un edificio/pared bloqueando la vista.
    step0 = {"paso": 0, "desc": "encuadre_inicial", "z_ratio": 0.64, "dist_mult": 1.00, "dz_add": 0.00, "lens": None, "yaw_delta": 0.00, "nudge": 0.0}
    framing_steps = [
        {"paso": 1, "desc": "recalcular_objetivo_gorras",  "z_ratio": 0.60, "dist_mult": 1.05, "dz_add": 0.05,  "lens": None, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 2, "desc": "ajustar_altura",              "z_ratio": 0.60, "dist_mult": 1.08, "dz_add": 0.30,  "lens": None, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 3, "desc": "ajustar_distancia",           "z_ratio": 0.58, "dist_mult": 1.28, "dz_add": 0.12,  "lens": None, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 4, "desc": "ajustar_focal_22mm",          "z_ratio": 0.58, "dist_mult": 1.22, "dz_add": 0.10,  "lens": 22.0, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 5, "desc": "ajustar_margen_vertical",     "z_ratio": 0.52, "dist_mult": 1.38, "dz_add": 0.18,  "lens": 22.0, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 6, "desc": "reposicionar_secundarios",    "z_ratio": 0.55, "dist_mult": 1.30, "dz_add": 0.15,  "lens": 22.0, "yaw_delta": 0.18,  "nudge": 0.22},
        {"paso": 7, "desc": "angulo_alternativo_180",      "z_ratio": 0.55, "dist_mult": 1.35, "dz_add": 0.20,  "lens": 22.0, "yaw_delta": -0.32, "nudge": 0.0},
    ]
    occlusion_steps = [
        {"paso": 1, "desc": "acercar_camara_angular_22mm", "z_ratio": 0.60, "dist_mult": 0.64, "dz_add": 0.10,  "lens": 22.0, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 2, "desc": "acercar_mas_22mm_elevado",    "z_ratio": 0.58, "dist_mult": 0.52, "dz_add": 0.28,  "lens": 22.0, "yaw_delta": 0.00,  "nudge": 0.0},
        {"paso": 3, "desc": "angulo_lateral_izq_libre",    "z_ratio": 0.60, "dist_mult": 0.72, "dz_add": 0.18,  "lens": 22.0, "yaw_delta": 0.65,  "nudge": 0.0},
        {"paso": 4, "desc": "angulo_lateral_der_libre",    "z_ratio": 0.60, "dist_mult": 0.72, "dz_add": 0.18,  "lens": 22.0, "yaw_delta": -0.65, "nudge": 0.0},
        {"paso": 5, "desc": "angulo_cuadrante_este",       "z_ratio": 0.58, "dist_mult": 0.78, "dz_add": 0.25,  "lens": 22.0, "yaw_delta": 1.25,  "nudge": 0.0},
        {"paso": 6, "desc": "angulo_cuadrante_oeste",      "z_ratio": 0.58, "dist_mult": 0.78, "dz_add": 0.25,  "lens": 22.0, "yaw_delta": -1.25, "nudge": 0.0},
        {"paso": 7, "desc": "angulo_frontal_elevado_22mm", "z_ratio": 0.56, "dist_mult": 0.58, "dz_add": 0.65,  "lens": 22.0, "yaw_delta": 0.35,  "nudge": 0.0},
    ]

    # Posicionar escena en frame inicial para medir bounds reales
    scene.frame_set(1)
    bpy.context.view_layer.update()
    bounds = _compute_subjects_bounds(ctx["rigs"], ctx["animals"], focus_ids=focus_ids)

    history = []
    cam_obj = None
    last_report = None
    final_facing_yaw = base_yaw
    wfront_visible = False

    def _run_attempt(st: dict[str, Any]) -> Any:
        nonlocal cam_obj, bounds, final_facing_yaw, wfront_visible
        if cam_obj is not None:
            old_data = cam_obj.data
            bpy.data.objects.remove(cam_obj, do_unlink=True)
            if old_data and old_data.users == 0:
                bpy.data.cameras.remove(old_data)

        if st["nudge"] > 0.0 and len(ctx["rigs"]) > 1:
            sec_ids = list(ctx["rigs"].keys())[1:]
            for idx_s, sid in enumerate(sec_ids):
                sign = 1.0 if idx_s % 2 == 0 else -1.0
                ctx["positions"][sid]["loc"][0] += sign * st["nudge"]
                ctx["rigs"][sid]["root"].location.x += sign * st["nudge"]
            bpy.context.view_layer.update()
            bounds = _compute_subjects_bounds(ctx["rigs"], ctx["animals"], focus_ids=focus_ids)

        attempt_yaw = base_yaw + st["yaw_delta"]
        cam_name = f"Cam_{shot['id']}_a{st['paso']}"
        cam_obj, preset_excs = _build_camera_object(
            cam_name, preset_id, cam_cfg, ctx, bounds,
            facing_yaw=attempt_yaw,
            frame_start=1, frame_end=render_frames,
            z_ratio=st["z_ratio"], dist_mult=st["dist_mult"],
            dz_add=st["dz_add"], lens_override=st["lens"],
        )
        scene.camera = cam_obj
        bpy.context.view_layer.update()
        wfront_visible = _sync_interior_cutaway_walls(ctx, cam_obj)
        final_facing_yaw = attempt_yaw

        all_excs = sorted(set(narrative_excs + preset_excs))
        rep = vcam.validar_camara_toma(
            scene, cam_obj,
            frames=check_frames,
            subject_objs=bounds["roots"],
            shot_name=f"{shot['id']}_a{st['paso']}",
            strict=False,
            narrative_exceptions=all_excs,
        )
        history.append({
            "paso": st["paso"],
            "estrategia": st["desc"],
            "ok": rep.ok,
            "errores": rep.errors,
            "advertencias": rep.warnings,
            "cam_loc": [round(c, 3) for c in cam_obj.location],
            "lens": round(float(cam_obj.data.lens), 2),
            "facing_yaw": round(attempt_yaw, 4),
            "wfront_visible": wfront_visible,
        })
        return rep

    last_report = _run_attempt(step0)
    if not last_report.ok and not forced and allow_auto_recovery and max_attempts > 0:
        err_codes0 = {e.get("code") for e in last_report.errors}
        occluded = bool(err_codes0 & {"CAMERA_INSIDE_SOLID", "SUBJECT_LINE_OF_SIGHT_BLOCKED", "CLOSE_TEXTURE_PLANE"})
        plan = occlusion_steps if occluded else framing_steps
        for st in plan[:max_attempts]:
            last_report = _run_attempt(st)
            if last_report.ok:
                break

    # Orientar luces cinematograficas discretas hacia los personajes respecto a la camara validada
    if cam_obj is not None and ctx.get("clights"):
        lmode = "interior" if ctx["is_interior"] else ("closeup" if preset_id in ("primer_plano", "mirada_camara", "cuarta_pared", "reaccion_cercana") else "exterior")
        esc_prod.aim_char_lighting(
            ctx["clights"],
            (bounds["cx"], bounds["cy"], bounds["min_z"]),
            cam_obj.location,
            mode=lmode,
        )

    cam_meta = {
        "toma_id": shot["id"],
        "camara_solicitada": preset_raw,
        "camara_resuelta": preset_id,
        "objetivo_solicitado": cam_cfg.get("objetivo"),
        "objetivo_resuelto": focus_ids,
        "fuente_objetivo": focus_source,
        "angulo_yaw_solicitado": cam_cfg.get("angulo_yaw"),
        "unidad_angulo_yaw": "radianes",
        "facing_yaw_base": round(base_yaw, 4),
        "facing_yaw_resuelto": round(final_facing_yaw, 4),
        "fuente_facing_yaw": yaw_source,
        "wfront_visible": wfront_visible,
        "ok": bool(last_report and last_report.ok),
        "intentos": len(history),
        "recuperacion_aplicada": len(history) > 1 and bool(last_report and last_report.ok),
        "cam_loc": [round(c, 3) for c in cam_obj.location] if cam_obj else None,
        "lens": round(float(cam_obj.data.lens), 2) if cam_obj else None,
        "historial": history,
    }

    if not cam_meta["ok"]:
        raise CameraRecoveryFailedError(
            f"Toma '{shot['id']}' fallo validacion de camara tras {len(history)} intento(s): "
            + (last_report.summary() if last_report else "sin reporte")
        )

    return cam_obj, cam_meta
