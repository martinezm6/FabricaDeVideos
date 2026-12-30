"""
Constructor Automatico de Escenas en Blender V5.0 para "El Brian".

Construye de manera independiente y determinista cada toma usando exclusivamente
los modulos aprobados del proyecto (cero recreacion de modelos, cero cambios al estilo):
  - colonia_cdmx_v3.py, interiores_modulares.py, escenarios_v4.py, mundo_interior.py
  - estudio_showcase.py, generador_incidentales.py, transporte_v4.py
  - variantes_ropa.py, vestuario_v4.py, props_v4.py, rig_vivo.py, rig_animal.py
  - ambiente_modular.py, lookdev_mx.py, compositor_mx.py, escena_produccion.py, gags_fondo.py
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from motor_v5.entorno import ensure_paths_on_syspath
from motor_v5.posicionamiento_automatico import (
    get_escenario_origin,
    resolver_posicion_semantica,
    resolver_posiciones_toma,
)
from motor_v5.registro_recursos import get_registro

ensure_paths_on_syspath()

# Props con geometria multipieza de mayor detalle en rig_vivo.make_prop_mano
_DETAILED_RIG_PROPS = {"bolsa_tortillas", "refresco", "celular", "bolsa_mandado", "juguete", "mochila"}


def _configure_render_base(scene, mode: str = "final", estilo_cfg: dict[str, Any] | None = None):
    """Configura EEVEE Next + AgX - Punchy segun el modo de produccion conservando el look oficial."""
    import bpy

    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.display_settings.display_device = "sRGB"

    if mode == "storyboard":
        rx, ry, samples, mb = 540, 960, 6, False
    elif mode == "animatic":
        rx, ry, samples, mb = 360, 640, 4, False
    elif mode == "preview":
        rx, ry, samples, mb = 540, 960, 10, False
    else:  # final
        rx, ry, samples, mb = 1080, 1920, 20, True

    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    scene.eevee.taa_render_samples = samples
    scene.render.use_motion_blur = mb
    scene.render.motion_blur_shutter = 0.45
    if hasattr(scene.render, "motion_blur_steps"):
        scene.render.motion_blur_steps = 4
    scene.render.filter_size = 1.85 if mode == "final" else 1.5
    try:
        scene.eevee.use_gtao = True
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = -0.10


def _ensure_standalone_world_and_sun(scene, is_interior: bool = False):
    """Crea cielo calido y luz principal cuando el escenario no carga colonia_cdmx_v3."""
    import bpy

    if scene.world is None:
        w = bpy.data.worlds.new("V5_World")
        scene.world = w
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        if is_interior:
            bg.inputs["Color"].default_value = (0.36, 0.34, 0.32, 1.0)
            bg.inputs["Strength"].default_value = 0.45
        else:
            bg.inputs["Color"].default_value = (0.72, 0.80, 0.90, 1.0)
            bg.inputs["Strength"].default_value = 0.72

    has_sun = any(o.type == "LIGHT" and o.data.type == "SUN" for o in bpy.data.objects)
    if not has_sun:
        ld = bpy.data.lights.new("V5_Sun", type="SUN")
        ld.energy = 1.2 if is_interior else 3.2
        ld.color = (1.0, 0.90, 0.76)
        so = bpy.data.objects.new("V5_Sun", ld)
        scene.collection.objects.link(so)
        so.rotation_euler = (0.85, 0.14, -0.48)

    if is_interior:
        # Luz ambiente interior suave para garantizar legibilidad de personajes y ojos
        has_fill = any("KeyLight" in o.name or "MIND_Key" in o.name for o in bpy.data.objects)
        if not has_fill:
            ad = bpy.data.lights.new("V5_InteriorKey", type="AREA")
            ad.energy = 180.0
            ad.color = (1.0, 0.92, 0.80)
            ad.size = 3.6
            ao = bpy.data.objects.new("V5_InteriorKey", ad)
            scene.collection.objects.link(ao)
            ao.location = (0.0, -1.2, 3.4)
            ao.rotation_euler = (0.30, 0.0, 0.0)


def _rename_incidental_rig(rig: dict[str, Any], target_id: str) -> dict[str, Any]:
    """Preserva el ID exacto solicitado en el guion (ej. 'Inc_reportero_1') en el root del rig."""
    root = rig["root"]
    old_name = root.name
    if old_name != target_id:
        root.name = target_id
    return rig


def _spawn_prop_object(prop_id: str, inst_name: str):
    """Construye un prop usando el generador mas detallado disponible."""
    import props_v4
    import rig_vivo

    if prop_id in _DETAILED_RIG_PROPS:
        return rig_vivo.make_prop_mano(tipo=prop_id, name=inst_name)
    return props_v4.build_prop(prop_id, name=inst_name)


def construir_escena_toma(
    shot: dict[str, Any],
    cont_toma: dict[str, Any],
    mode: str = "final",
    work_dir: str | Path | None = None,
) -> dict[str, Any]:
    """
    Construye una escena Blender completa e independiente para la toma `shot`.
    Devuelve contexto rico `ctx` con rigs, animales, props, vehiculos, luces, origen y anclajes.
    """
    import bpy
    import mathutils

    import ambiente_modular as am
    import colonia_cdmx_v3 as col3
    import compositor_mx as cmx
    import escena_produccion as esc_prod
    import escenarios_v4 as esc4
    import estudio_showcase as est_sh
    import gags_fondo as gf
    import generador_incidentales as ginc
    import interiores_modulares as imod
    import lookdev_mx
    import mundo_interior as mint
    import props_v4  # registra PROP_GRIPS v4 en rig_vivo
    import rig_vivo
    import satira_grafica as satg
    import transporte_v4 as tr4
    import variantes_ropa as vropa

    reg = get_registro()
    esc_id = shot["escenario"]
    esc_meta = reg.categoria("escenarios").get(esc_id, {})
    subtipo = esc_meta.get("subtipo", "escenario_v4")
    origin = get_escenario_origin(esc_id)
    extra_anchors: dict[str, Any] = {}
    esc_col = None
    esc_root = None
    is_interior = False
    is_colonia = False

    # --- 1. CONSTRUIR ESCENARIO (SOLO LO NECESARIO PARA ESTA TOMA) ---
    if subtipo == "colonia_zone":
        col3.build_colonia_v3()
        scene = bpy.context.scene
        is_colonia = True
        lookdev_mx.setup_mexican_lookdev(scene)
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    elif subtipo == "colonia_overlay":
        col3.build_colonia_v3()
        scene = bpy.context.scene
        is_colonia = True
        esc_col, esc_root, extra_anchors = esc4.load_escenario(esc_id, origin=origin)
        lookdev_mx.setup_mexican_lookdev(scene)
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    elif subtipo == "interior_modular":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        is_interior = True
        esc_root, esc_col = imod.build_interior(esc_id, origin=origin)
        _ensure_standalone_world_and_sun(scene, is_interior=True)
        lookdev_mx.setup_mexican_lookdev(scene)
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    elif subtipo == "mente_interior":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        is_interior = True
        modo_m = "vacia" if esc_id == "mente_vacia" else "sala_control"
        esc_root, esc_col, _ = mint.build_mente_interior(origin=origin, modo=modo_m)
        _ensure_standalone_world_and_sun(scene, is_interior=True)
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    elif subtipo == "estudio_neutro":
        scene, _ = est_sh.setup_neutral_studio(rx=1080, ry=1920, samples=16, with_turntable=False)
        is_interior = True
    else:
        # Escenario modular v4 aislado (mansion_lujo, estadio, laboratorio_ficticio, etc.)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        is_interior = esc_id not in ("estadio", "espacio_exterior", "desierto", "playa", "parque", "tianguis", "taqueria", "puesto_esquites", "puesto_tamales", "puesto_garnachas", "banqueta_ambulantes", "azotea")
        esc_col, esc_root, extra_anchors = esc4.load_escenario(esc_id, origin=origin)
        _ensure_standalone_world_and_sun(scene, is_interior=is_interior)
        lookdev_mx.setup_mexican_lookdev(scene)
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")

    _configure_render_base(scene, mode=mode)

    # --- 2. HORARIO Y CLIMA ---
    if subtipo != "estudio_neutro" and subtipo != "mente_interior":
        am.aplicar_horario(scene, shot.get("hora", "atardecer"))
        if is_colonia or not is_interior:
            centro_xy = (origin[0], origin[1]) if not esc_id.startswith("COLONIA_") else (
                esc_meta.get("origen_defecto", [-14.0, 0.0, 0.0])[0],
                esc_meta.get("origen_defecto", [-14.0, 0.0, 0.0])[1],
            )
            am.aplicar_clima_temporada(scene, shot.get("clima", "despejado"), centro=centro_xy)

    # --- 3. RESOLVER POSICIONES SEMANTICAS ---
    allow_overlap = "permitir_solapamiento" in shot.get("excepciones_visuales", [])
    positions = resolver_posiciones_toma(
        shot,
        origin=origin,
        extra_anchors=extra_anchors,
        min_sep_m=0.0 if allow_overlap else 0.72,
        auto_separar=False,
    )

    # Ajustar Z real al suelo en exteriores (sin aplastar tarimas ni personajes sentados!)
    bpy.context.view_layer.update()
    if is_colonia:
        for cid, pinfo in positions.items():
            if not pinfo.get("seated") and pinfo["loc"][2] < 0.35:
                gz = rig_vivo.ground_z_at(scene, pinfo["loc"][0], pinfo["loc"][1], fallback_z=pinfo["loc"][2])
                if abs(gz - pinfo["loc"][2]) < 0.45:
                    pinfo["loc"][2] = round(gz, 3)

    # --- 4. VEHICULOS INTERACTIVOS ---
    vehicles: dict[str, dict[str, Any]] = {}
    for vh in shot.get("vehiculos", []):
        vpos = resolver_posicion_semantica(esc_id, vh.get("pos", "calle_centro"), origin=origin, extra_anchors=extra_anchors)
        vdict = tr4.build_vehiculo(
            vh["tipo"], name=vh["id"], loc=tuple(vpos["loc"]),
            rot_z=vh.get("rot_z", 0.0), color_override=vh.get("color"),
        )
        if vh.get("luces"):
            tr4.activar_luces(vdict, True)
        if vh.get("puerta_abierta"):
            tr4.abrir_puerta(vdict, 1.15)
        vehicles[vh["id"]] = {"veh": vdict, "spec": vh, "base_loc": list(vpos["loc"])}

    # --- 5. PERSONAJES, ANIMALES, INCIDENTALES Y VESTUARIO ---
    rigs: dict[str, dict[str, Any]] = {}
    animals: dict[str, dict[str, Any]] = {}
    vest_map = cont_toma.get("vestuarios_efectivos", {})
    explicit_prop_holders = {p.get("portador") for p in cont_toma.get("props_efectivos_inicio", []) if p.get("portador")}
    seed_shot = int(shot.get("semilla", 100))

    for ch in shot.get("personajes", []):
        cid = ch["id"]
        ent = ch["entidad"]
        loc = tuple(positions[cid]["loc"])
        yaw = float(positions[cid]["yaw"])

        if ent == "animal":
            arig = est_sh.build_single_animal(cid, loc=loc, do_rig=True)
            arig["root"].rotation_euler = (0.0, 0.0, yaw)
            animals[cid] = arig
            continue

        if ent == "incidental":
            parsed = reg.parsear_incidental(cid)
            rol, idx_i = parsed if parsed else ("vecino", 1)
            # Evitar doble prop si el guion ya asigno explicitamente un prop a este incidental
            auto_prop = cid not in explicit_prop_holders
            rig, _spec = ginc.generar_incidental(
                rol=rol, idx=idx_i, loc=loc, seed=seed_shot, do_rig=True, with_prop=auto_prop,
            )
            rig = _rename_incidental_rig(rig, cid)
        else:
            rig = est_sh.build_single_human(cid, loc=loc, do_rig=True)

        # Escala opcional temporal
        if ch.get("escala"):
            sc = float(ch["escala"])
            rig["root"].scale = (rig["root"].scale.x * sc, rig["root"].scale.y * sc, rig["root"].scale.z * sc)

        # Aplicar vestuario efectivo (base = no tocar; cualquier otro = variantes_ropa / vestuario_v4)
        var_ropa = vest_map.get(cid, "base")
        if var_ropa and var_ropa != "base":
            vropa.aplicar_variante_ropa(rig["root"], variante=var_ropa)

        rig["root"].location = loc
        rig["root"].rotation_euler = (0.0, 0.0, yaw)

        # Si el personaje va dentro de un vehiculo
        if ch.get("vehiculo") and ch["vehiculo"] in vehicles:
            tr4.colocar_pasajero(vehicles[ch["vehiculo"]]["veh"], rig, asiento_idx=ch.get("asiento_idx", 0))
            positions[cid]["seated"] = True

        rigs[cid] = rig

    # --- 6. PROPS INICIALES (HEREDADOS POR CONTINUIDAD + EXPLICITOS) ---
    props_objs: dict[str, dict[str, Any]] = {}
    for idx_p, pr in enumerate(cont_toma.get("props_efectivos_inicio", [])):
        pid = pr["id"]
        inst_id = pr.get("instancia_id") or pid
        obj_name = f"V5Prop_{inst_id}_{idx_p}"
        pob = _spawn_prop_object(pid, obj_name)
        portador = pr.get("portador")
        slot = pr.get("slot") or reg.categoria("props").get(pid, {}).get("slot_defecto", "hand_R")

        if portador and portador in rigs:
            rig_vivo.attach_prop(rigs[portador], pob, slot=slot, tipo=pid)
            props_objs[inst_id] = {"obj": pob, "prop_id": pid, "portador": portador, "slot": slot}
        else:
            pos_p = pr.get("pos") or "superficie_mostrador"
            p_res = resolver_posicion_semantica(esc_id, pos_p, origin=origin, extra_anchors=extra_anchors)
            rot_p = tuple(pr["rot"]) if pr.get("rot") else (0.0, 0.0, 0.0)
            esc_prod.colocar_sobre_superficie(pob, tuple(p_res["loc"]), z_half_height=0.10, rot=rot_p)
            props_objs[inst_id] = {"obj": pob, "prop_id": pid, "portador": None, "slot": "ground", "loc": p_res["loc"]}

    # Asegurar que cualquier prop mencionado en transferencias_props exista en escena
    for tr in shot.get("transferencias_props", []):
        inst_id = tr["instancia_id"]
        pid = tr["prop_id"]
        if inst_id not in props_objs and pid not in props_objs:
            pob = _spawn_prop_object(pid, f"V5PropTr_{inst_id}")
            de = tr.get("de")
            if de and de in rigs:
                slot = reg.categoria("props").get(pid, {}).get("slot_defecto", "hand_R")
                rig_vivo.attach_prop(rigs[de], pob, slot=slot, tipo=pid)
                props_objs[inst_id] = {"obj": pob, "prop_id": pid, "portador": de, "slot": slot}
            else:
                sup = tr.get("superficie") or (de if de and de not in rigs else "superficie_mostrador")
                p_res = resolver_posicion_semantica(esc_id, sup, origin=origin, extra_anchors=extra_anchors)
                esc_prod.colocar_sobre_superficie(pob, tuple(p_res["loc"]), z_half_height=0.10)
                props_objs[inst_id] = {"obj": pob, "prop_id": pid, "portador": None, "slot": "ground", "loc": p_res["loc"]}

    # --- 7. GAGS DE FONDO 3D ---
    gags_objs: dict[str, Any] = {}
    for g in shot.get("gags_fondo", []):
        gid = g["id"]
        if not g.get("ejecutable_3d"):
            gf.activar_gag(gid, True)
            continue
        if g.get("pos"):
            gloc = resolver_posicion_semantica(esc_id, g["pos"], origin=origin, extra_anchors=extra_anchors)["loc"]
        elif is_colonia:
            # Colocar discretamente en segundo plano a un costado sin obstruir a los protagonistas ni a la camara
            cx = sum(p["loc"][0] for p in positions.values()) / max(1, len(positions))
            cy = sum(p["loc"][1] for p in positions.values()) / max(1, len(positions))
            gloc = [cx + 3.4, cy - 0.85, 0.02]
        else:
            gloc = [origin[0] + 2.5, origin[1] + 1.2, origin[2]]
        gags_objs[gid] = gf.spawn_gag_visual(gid, loc=tuple(gloc), nivel=g.get("nivel", 1))

    # --- 8. SATIRA GRAFICA 3D (LONAS EN ESCENA) ---
    sat_spec = shot.get("satira_grafica")
    if sat_spec and work_dir is not None:
        sat_list = sat_spec if isinstance(sat_spec, list) else [sat_spec]
        sdir = Path(work_dir) / "cache" / "satira"
        sdir.mkdir(parents=True, exist_ok=True)
        for s_idx, item in enumerate(sat_list):
            if isinstance(item, dict) and item.get("tipo") == "lona_3d":
                png_p = sdir / f"{shot['id']}_lona_{s_idx}.png"
                satg.generar_lona_obra(
                    png_p,
                    item.get("titulo", "OBRA HISTORICA"),
                    item.get("subtitulo", "SAN JUDAS DEL SUR"),
                    item.get("pie", "PARTIDO MPT"),
                    partido=item.get("partido", "MPT"),
                )
                lloc = item.get("loc") or [origin[0], origin[1] + 3.35, origin[2] + 2.55]
                satg.crear_lona_3d(
                    f"SatLona_{shot['id']}_{s_idx}", str(png_p),
                    width=float(item.get("width", 5.2)), height=float(item.get("height", 2.4)),
                    loc=tuple(lloc),
                )

    # --- 9. AUDITORIA DE MATERIALES Y LUCES DE PERSONAJE ---
    esc_prod.auditar_materiales_y_grafitis(scene)
    clights = esc_prod.setup_char_lighting()

    # Validacion preventiva de colisiones con mobiliario en interiores (ej. mostradores/mesas)
    seated_names = {cid for cid, pi in positions.items() if pi.get("seated")}
    if is_interior and rigs and not allow_overlap:
        col_issues = esc_prod.validar_colision_personajes_mobiliario(
            scene, list(rigs.values()), seated_names=seated_names, strict=False,
        )
        if col_issues:
            # Intentar ajuste minimo seguro si hay colision accidental con mueble
            for cid, rig in rigs.items():
                if cid in seated_names:
                    continue
                if any(f"'{cid}'" in msg for msg in col_issues):
                    positions[cid]["loc"][1] -= 0.35
                    rig["root"].location = tuple(positions[cid]["loc"])
            bpy.context.view_layer.update()

    return {
        "scene": scene,
        "shot": shot,
        "escenario_id": esc_id,
        "subtipo": subtipo,
        "origin": origin,
        "extra_anchors": extra_anchors,
        "esc_collection": esc_col,
        "esc_root": esc_root,
        "is_interior": is_interior,
        "is_colonia": is_colonia,
        "rigs": rigs,
        "animals": animals,
        "props": props_objs,
        "vehicles": vehicles,
        "gags": gags_objs,
        "positions": positions,
        "clights": clights,
    }
