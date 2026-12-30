"""
Director Automatico de Actuacion por Capas V5.0 para "El Brian".

Coordina de forma determinista (mediante semilla por toma) todas las capas de actuacion:
  Capa 1: Reposo organico discreto calibrado con PERSONALIDADES_PERSONAJES.json
  Capa 2: Locomocion (caminatas, carreras, entradas/salidas, puertas, logica de suenos)
  Capa 3: Postura principal y gestos (acciones explicitas + hablante/oyente automatico)
  Capa 4: Manipulacion de objetos y transferencias (preserva agarre sin clipping)
  Capa 5: Cabeza y miradas 3D coherentes (hablante, objeto, cuarta pared, camara)
  Capa 6: Ojos, cejas, parpadeo natural/lento y boca (reposo 'X' o fonemas externos)

Ningun personaje permanece rigido como maniqui mientras otro personaje habla.
"""

from __future__ import annotations

import math
import random
from typing import Any

from motor_v5.entorno import ensure_paths_on_syspath
from motor_v5.posicionamiento_automatico import resolver_posicion_semantica, yaw_hacia_objetivo
from motor_v5.registro_recursos import ACCIONES_CUARTA_PARED, ACCIONES_SUENO

ensure_paths_on_syspath()

_DREAM_SET = set(ACCIONES_SUENO)


def _smoothstep(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def _lerp_angle(a: float, b: float, u: float) -> float:
    diff = (b - a + math.pi) % (2.0 * math.pi) - math.pi
    return a + diff * _smoothstep(u)


def _pick_auto_speaker_action(char_id: str, dialogo: dict[str, Any], pers: dict[str, Any]) -> str:
    """Selecciona una actuacion natural de hablante segun personalidad y modo del dialogo."""
    modo = dialogo.get("modo", "normal")
    emo = dialogo.get("emocion", "neutral")
    if modo == "grito" or emo in ("enojo", "indignacion"):
        return "reclamar"
    if modo == "sarcasmo":
        return "sonrisa_superioridad"
    if modo == "nervioso":
        return "mentir_nervioso"
    if modo == "presumido":
        return "presumir"
    if modo == "susurro":
        return "intentar_disimular"
    if char_id == "ElBrian":
        return "explicar_idea"
    if char_id == "ElKevin":
        return "dudar_explicacion"
    if char_id == "DonaLety":
        return "esperar_respuesta"
    if char_id == "Ximena":
        return "revisar_libreta"
    if char_id == "LicTrujillo":
        return "discurso_politico"
    if char_id == "LaChayo":
        return "organizar_cooperacion"
    if char_id == "LaValeria":
        return "orgullo"
    return "explicar_idea"


def _pick_auto_listener_sequence(char_id: str, pers: dict[str, Any]) -> list[tuple[float, str]]:
    """Construye una secuencia intencionada de reaccion de oyente derivada de la personalidad."""
    if char_id == "ElKevin":
        return [(0.0, "escuchar"), (0.9, "levantar_ceja"), (1.8, "cruzar_brazos"), (2.8, "incredulidad")]
    if char_id == "DonaLety":
        return [(0.0, "escuchar"), (0.7, "cruzar_brazos"), (1.8, "sospecha")]
    if char_id == "Ximena":
        return [(0.0, "revisar_libreta"), (1.4, "mirar_sobre_lentes"), (2.6, "decepcion_intelectual")]
    if char_id == "LaChayo":
        return [(0.0, "escuchar"), (1.0, "cruzar_brazos"), (2.2, "duda")]
    if char_id == "ElBrian":
        return [(0.0, "escuchar"), (1.0, "curiosidad"), (2.2, "esperar_respuesta")]
    sarc = float(pers.get("valores_cuantificables", {}).get("sarcasmo", 50)) if pers else 50.0
    if sarc >= 70:
        return [(0.0, "escuchar"), (1.1, "levantar_ceja"), (2.3, "incredulidad")]
    return [(0.0, "escuchar"), (1.3, "regresar_mirada"), (2.6, "escuchar")]


def _mouth_from_external_phonemes(dialogo: dict[str, Any] | None, t: float) -> str:
    """Interfaz para fonemas externos (Rhubarb). Si no existen fonemas, mantiene boca en reposo 'X'."""
    if not dialogo:
        return "X"
    fons = dialogo.get("fonemas") or dialogo.get("fonemas_externos")
    if not fons:
        return "X"
    t_rel = t - float(dialogo.get("inicio_s", dialogo.get("tiempo_local_inicio_s", 0.0)))
    for ph in fons:
        if float(ph.get("t_inicio_s", 0.0)) <= t_rel <= float(ph.get("t_fin_s", 0.0)):
            return str(ph.get("forma", "X"))
    return "X"


def _resolve_gaze_target_obj(mirada: Any, ctx: dict[str, Any], cam_obj):
    if mirada is None:
        return None
    if mirada == "camara":
        return cam_obj
    if isinstance(mirada, str):
        if mirada in ctx["rigs"]:
            return ctx["rigs"][mirada]
        if mirada in ctx["animals"]:
            return ctx["animals"][mirada]["root"]
        if mirada in ctx["props"]:
            return ctx["props"][mirada]["obj"]
        if mirada in ctx["vehicles"]:
            return ctx["vehicles"][mirada]["veh"]["root"]
    if isinstance(mirada, (list, tuple)) and len(mirada) >= 3:
        return tuple(float(v) for v in mirada[:3])
    return None


def animar_toma_completa(
    ctx: dict[str, Any],
    shot_tl: dict[str, Any],
    cam_obj,
) -> dict[str, Any]:
    """
    Ejecuta la animacion completa frame-a-frame de todos los personajes, animales, props y vehiculos
    de una toma respetando las 6 capas de prioridad, los handles de transicion y la semilla determinista.
    """
    import bpy
    import biblioteca_actuacion as act
    import cuarta_pared as cp4
    import escena_produccion as esc_prod
    import estilos_narrativos as estn
    import personalidades as pers_mod
    import rig_animal
    import rig_vivo
    import transporte_v4 as tr4

    scene = ctx["scene"]
    shot = ctx["shot"]
    fps = int(scene.render.fps or 30)
    dur_s = float(shot["duracion_segundos"])
    h_in = int(shot_tl.get("handle_in_frames", 0))
    render_frames = int(shot_tl.get("frames_render", int(round(dur_s * fps))))

    rng = random.Random(int(shot.get("semilla", 100)))
    rigs = ctx["rigs"]
    animals = ctx["animals"]
    positions = ctx["positions"]
    props_objs = ctx["props"]
    esc_id = ctx["escenario_id"]
    origin = ctx["origin"]
    extra_anchors = ctx["extra_anchors"]

    # Precargar personalidades y modificadores por personaje
    pers_info: dict[str, dict[str, Any]] = {}
    pers_mods: dict[str, dict[str, Any]] = {}
    char_delays: dict[str, float] = {}
    for cid in rigs:
        p = pers_mod.get_personalidad(cid)
        m = pers_mod.get_acting_modifiers(cid)
        pers_info[cid] = p
        pers_mods[cid] = m
        char_delays[cid] = float(m.get("delay_reaccion_s", 0.25)) + rng.uniform(0.0, 0.25)

    # Resolver coordenadas reales de todos los movimientos (trayectorias)
    resolved_movs: dict[str, list[dict[str, Any]]] = {cid: [] for cid in list(rigs.keys()) + list(animals.keys())}
    for mv in shot.get("movimientos", []):
        pid = mv["personaje"]
        if pid not in resolved_movs:
            continue
        p_from = (
            resolver_posicion_semantica(esc_id, mv["de"], origin=origin, extra_anchors=extra_anchors)["loc"]
            if mv.get("de") is not None
            else list(positions[pid]["loc"])
        )
        p_to = resolver_posicion_semantica(esc_id, mv["a"], origin=origin, extra_anchors=extra_anchors)["loc"]
        resolved_movs[pid].append({**mv, "p_from": p_from, "p_to": p_to})

    # Organizar acciones por personaje ordenadas por inicio y prioridad
    acts_by_char: dict[str, list[dict[str, Any]]] = {cid: [] for cid in list(rigs.keys()) + list(animals.keys())}
    for acc in shot.get("acciones", []):
        if acc["personaje"] in acts_by_char:
            acts_by_char[acc["personaje"]].append(acc)
    for lst in acts_by_char.values():
        lst.sort(key=lambda x: (x["inicio_s"], -x.get("prioridad", 10)))

    # Organizar transferencias de props con frame local exacto (incluyendo offset de handle_in)
    transfers = sorted(shot.get("transferencias_props", []), key=lambda x: x["tiempo_s"])
    transfer_done: set[int] = set()

    # Organizar cambios de mirada explicitos
    miradas_by_char: dict[str, list[dict[str, Any]]] = {cid: [] for cid in rigs}
    for cm in shot.get("cambios_mirada", []):
        p = cm.get("personaje")
        if p in miradas_by_char:
            miradas_by_char[p].append(cm)
    for lst in miradas_by_char.values():
        lst.sort(key=lambda x: float(x.get("tiempo_s", 0.0)))

    # Mapa de mirada base de cada personaje en la toma
    base_mirada = {ch["id"]: ch.get("mirada") for ch in shot.get("personajes", [])}
    dialogos = shot.get("dialogos", [])
    ritmo = shot.get("ritmo_comico")

    # Estado dinamico de props sostenidos por cada personaje (para Capa 4: preservar agarre!)
    held_props: dict[str, dict[str, str]] = {cid: {} for cid in rigs}
    for inst_id, pinfo in props_objs.items():
        if pinfo.get("portador") in held_props and pinfo.get("slot") in ("hand_R", "hand_L"):
            held_props[pinfo["portador"]][pinfo["slot"]] = pinfo["prop_id"]

    # Trackear poses anteriores por personaje para transiciones suaves
    last_emo: dict[str, str] = {cid: "reposo" for cid in rigs}
    emo_change_t: dict[str, float] = {cid: -99.0 for cid in rigs}
    prev_emo: dict[str, str] = {cid: "reposo" for cid in rigs}
    cur_loc: dict[str, list[float]] = {cid: list(positions[cid]["loc"]) for cid in positions}
    cur_yaw: dict[str, float] = {cid: float(positions[cid]["yaw"]) for cid in positions}
    walk_dist_acc: dict[str, float] = {cid: 0.0 for cid in positions}

    # Precalcular posicion de camara para rotaciones suaves de 4ta pared
    cam_xy = (cam_obj.location.x, cam_obj.location.y) if cam_obj else (0.0, -5.0)
    stats_act = {"frames_animados": render_frames, "transferencias_ejecutadas": 0, "oyentes_automaticos": set(), "cuarta_pared_frames": 0}

    # --- BUCLE MAESTRO DE FRAMES (1 .. render_frames) ---
    for f in range(1, render_frames + 1):
        # Tiempo nominal dentro de la toma [0, dur_s], con handles suaves en extremos
        t_raw = (f - 1 - h_in) / float(fps)
        t = max(0.0, min(dur_s, t_raw))

        # 0. Ejecutar transferencias de props al alcanzar su tiempo_s!
        for tr_i, tr in enumerate(transfers):
            if tr_i in transfer_done:
                continue
            if t >= float(tr["tiempo_s"]) - 1e-4:
                transfer_done.add(tr_i)
                inst_id = tr["instancia_id"]
                pinfo = props_objs.get(inst_id) or props_objs.get(tr["prop_id"])
                if pinfo:
                    pob = pinfo["obj"]
                    pid_prop = pinfo["prop_id"]
                    old_holder = pinfo.get("portador")
                    old_slot = pinfo.get("slot")
                    if old_holder and old_holder in rigs:
                        rig_vivo.detach_prop(rigs[old_holder], pob, slot=old_slot)
                        if old_slot in held_props.get(old_holder, {}):
                            del held_props[old_holder][old_slot]
                    dest = tr.get("a")
                    if dest and dest in rigs:
                        new_slot = tr.get("slot") or rig_vivo.PROP_GRIPS.get(pid_prop, {}).get("slot", "hand_R")
                        rig_vivo.attach_prop(rigs[dest], pob, slot=new_slot, tipo=pid_prop)
                        pinfo["portador"] = dest
                        pinfo["slot"] = new_slot
                        if new_slot in ("hand_R", "hand_L"):
                            held_props[dest][new_slot] = pid_prop
                    else:
                        sup = tr.get("superficie") or dest or "superficie_mostrador"
                        s_res = resolver_posicion_semantica(esc_id, sup, origin=origin, extra_anchors=extra_anchors)
                        esc_prod.colocar_sobre_superficie(pob, tuple(s_res["loc"]), z_half_height=0.10)
                        pinfo["portador"] = None
                        pinfo["slot"] = "ground"
                        pinfo["loc"] = s_res["loc"]
                    # Keyframe visibilidad/transformacion para que Blender evalue limpio en el frame exacto
                    pob.keyframe_insert(data_path="location", frame=f)
                    pob.keyframe_insert(data_path="rotation_euler", frame=f)
                    stats_act["transferencias_ejecutadas"] += 1

        # Identificar quien esta hablando en este instante `t` (referencia temporal de dialogo)
        active_dlgs = [d for d in dialogos if float(d["inicio_s"]) <= t <= float(d["fin_s"])]
        active_speaker_id = active_dlgs[0]["personaje"] if active_dlgs else None
        active_dlg_by_char = {d["personaje"]: d for d in active_dlgs}

        # Animar vehiculos en movimiento
        for vid, vwrap in ctx["vehicles"].items():
            mv_v = vwrap["spec"].get("movimiento")
            if isinstance(mv_v, dict):
                ti = float(mv_v.get("inicio_s", 0.0))
                tf = float(mv_v.get("fin_s", dur_s))
                u = max(0.0, min(1.0, (t - ti) / max(0.05, tf - ti)))
                p0 = vwrap["base_loc"]
                p1 = resolver_posicion_semantica(esc_id, mv_v.get("a", p0), origin=origin, extra_anchors=extra_anchors)["loc"]
                vx = p0[0] + (p1[0] - p0[0]) * u
                vy = p0[1] + (p1[1] - p0[1]) * u
                vz = p0[2] + (p1[2] - p0[2]) * u
                vwrap["veh"]["root"].location = (vx, vy, vz)
                vwrap["veh"]["root"].keyframe_insert("location", frame=f)
                tr4.rotar_ruedas(vwrap["veh"], math.hypot(vx - p0[0], vy - p0[1]), frame=f)

        # --- ANIMAR CADA PERSONAJE HUMANO / INCIDENTAL (CAPAS 1 A 6) ---
        for cid, rig in rigs.items():
            seated = bool(positions[cid].get("seated", False))
            mods = pers_mods[cid]
            idl_int = float(mods.get("idle_intensity", 0.52))
            perfil_nm = cid if cid in act.PERFILES_PERSONAJE else ("DonaRosaura" if cid == "Mama" else None)

            # CAPA 2: LOCOMOCION (movimiento activo)
            loc = list(cur_loc[cid])
            yaw = float(cur_yaw[cid])
            walk_amp = 0.0
            walk_phase = 0.0
            is_moving = False
            active_mov = None
            for mv in resolved_movs.get(cid, []):
                if mv["inicio_s"] <= t <= mv["fin_s"]:
                    active_mov = mv
                    break
                elif t > mv["fin_s"]:
                    # Mantener destino final tras concluir movimiento previo
                    loc = list(mv["p_to"])
                    if mv.get("yaw_final") is not None:
                        yaw = float(mv["yaw_final"])

            if active_mov is not None:
                is_moving = True
                u_m = max(0.0, min(1.0, (t - active_mov["inicio_s"]) / max(0.05, active_mov["fin_s"] - active_mov["inicio_s"])))
                us_m = _smoothstep(u_m)
                p0, p1 = active_mov["p_from"], active_mov["p_to"]
                nx = p0[0] + (p1[0] - p0[0]) * us_m
                ny = p0[1] + (p1[1] - p0[1]) * us_m
                nz = p0[2] + (p1[2] - p0[2]) * us_m
                if ctx["is_colonia"] and not seated and nz < 0.35:
                    gz = rig_vivo.ground_z_at(scene, nx, ny, fallback_z=nz)
                    if abs(gz - nz) < 0.45:
                        nz = gz
                step_d = math.hypot(nx - loc[0], ny - loc[1])
                walk_dist_acc[cid] += step_d
                loc = [nx, ny, nz]
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.08:
                    move_yaw = yaw_hacia_objetivo((p0[0], p0[1]), (p1[0], p1[1]), clamp_frontal=False)
                    if u_m > 0.85 and active_mov.get("yaw_final") is not None:
                        yaw = _lerp_angle(move_yaw, float(active_mov["yaw_final"]), (u_m - 0.85) / 0.15)
                    else:
                        yaw = move_yaw
                if active_mov["tipo"] == "deslizar":
                    walk_amp = 0.0
                elif active_mov["tipo"] == "correr":
                    walk_amp = 0.68
                    walk_phase = rig_vivo.walk_phase_for_distance(walk_dist_acc[cid], abs(rig["root"].scale.z) or 1.0, walk_amp)
                else:
                    walk_amp = 0.42
                    walk_phase = rig_vivo.walk_phase_for_distance(walk_dist_acc[cid], abs(rig["root"].scale.z) or 1.0, walk_amp)
                if active_mov.get("puerta"):
                    ang_d = 78.0 * math.sin(min(1.0, u_m * 1.4) * math.pi * 0.5) if active_mov["tipo"] in ("entrar", "salir") else 78.0
                    esc_prod.set_door_angle(active_mov["puerta"], ang_d, frame=f)

            cur_loc[cid] = loc
            cur_yaw[cid] = yaw

            # CAPA 3: POSTURA PRINCIPAL Y ACTUACION (explicita vs hablante vs oyente automatico)
            explicit_act = None
            for acc in acts_by_char.get(cid, []):
                if acc["inicio_s"] <= t <= acc["fin_s"]:
                    if explicit_act is None or acc.get("prioridad", 10) >= explicit_act.get("prioridad", 10):
                        explicit_act = acc

            # Manejar acciones especiales de logica de suenos (estilos_narrativos.py)
            if explicit_act and explicit_act["accion"] in _DREAM_SET:
                da = explicit_act["accion"]
                u_d = (t - explicit_act["inicio_s"]) / max(0.05, explicit_act["fin_s"] - explicit_act["inicio_s"])
                if da == "CORRER_SIN_AVANZAR":
                    estn.correr_sin_avanzar(rig, f, tuple(loc), yaw=yaw, t=t)
                elif da == "DESLIZARSE_SIN_CAMINAR":
                    estn.deslizar_sin_caminar(rig, f, tuple(loc), (loc[0] + 2.5, loc[1], loc[2]), u_d, yaw=yaw, breath_t=t)
                elif da == "FLOTAR_GRAVEDAD_BAJA":
                    estn.flotar_gravedad_baja(rig, f, tuple(loc), t=t, yaw=yaw)
                elif da == "SALTO_GRAVEDAD_REDUCIDA":
                    estn.salto_gravedad_reducida(rig, f, tuple(loc), (loc[0] + 2.0, loc[1], loc[2]), u_d, yaw=yaw)
                elif da == "CAMINAR_EN_EL_AIRE":
                    estn.caminar_en_el_aire(rig, f, tuple(loc), (loc[0] + 2.5, loc[1], loc[2]), u_d, yaw=yaw, t=t)
                elif da == "CALLE_INTERMINABLE":
                    estn.calle_interminable_loop(rig, f, loc[0] - 2.0, loc[0] + 2.0, loc[1], loc[2], u_d, yaw=yaw, t=t)
                continue

            # Verificar si hay efecto cuarta_pared de senalar UI activo
            cp_ui = next((c for c in shot.get("cuarta_pared", []) if c.get("tipo") in ("senalar_subtitulo", "senalar_hud") and c.get("personaje", cid) == cid), None)
            if cp_ui and explicit_act is None:
                zona = "subtitulo" if cp_ui["tipo"] == "senalar_subtitulo" else "hud"
                cp4.senalar_hacia_ui(rig, f, tuple(loc), yaw, zona=zona, t=t)
                stats_act["cuarta_pared_frames"] += 1
                continue

            # Determinar emocion objetivo de Capa 3
            intensidad = 1.0
            direccion = 0.0
            trans_style = "smooth"
            auto_listener_mode = False
            if explicit_act is not None:
                target_emo = explicit_act["accion"]
                intensidad = float(explicit_act.get("intensidad", 1.0))
                direccion = float(explicit_act.get("direccion", 0.0))
                trans_style = str(explicit_act.get("transicion_pose", "smooth"))
            elif cid in active_dlg_by_char:
                target_emo = _pick_auto_speaker_action(cid, active_dlg_by_char[cid], pers_info[cid])
                intensidad = 0.88
            elif active_speaker_id is not None and active_speaker_id != cid and not is_moving:
                auto_listener_mode = True
                target_emo = "escuchar_atento"
                stats_act["oyentes_automaticos"].add(cid)
            else:
                target_emo = "escuchar_atento" if len(rigs) > 1 else "reposo"
                intensidad = 0.72

            # Rastrear cambios de emocion para interpolacion suave entre actuaciones (Seccion 6/9)
            if target_emo != last_emo[cid]:
                prev_emo[cid] = last_emo[cid]
                last_emo[cid] = target_emo
                emo_change_t[cid] = t
            u_blend = min(1.0, (t - emo_change_t[cid]) / 0.30) if emo_change_t[cid] >= 0 else 1.0

            # CAPA 4: PRESERVAR AGARRE DE OBJETOS EN MANO + GESTO DE TRANSFERENCIA
            arm_l_ov = elbow_l_ov = arm_r_ov = elbow_r_ov = None
            near_transfer = None
            for tr in transfers:
                if abs(t - float(tr["tiempo_s"])) <= 0.42 and cid in (tr.get("de"), tr.get("a")):
                    near_transfer = tr
                    break

            if near_transfer is not None:
                # Gesto de entregar / recibir limpiamente con mano derecha
                arm_r_ov = (-0.98, -0.06, 0.0)
                elbow_r_ov = (-0.42, 0.0, 0.0)
            else:
                # Preservar agarre calibrado de la mano que sostiene un prop
                if "hand_R" in held_props.get(cid, {}):
                    gp = rig_vivo.get_grip_pose(held_props[cid]["hand_R"])
                    if "arm_r" in gp and target_emo not in ("celebrar", "saludar_vecino", "presumir_dinero"):
                        arm_r_ov = gp["arm_r"]
                        elbow_r_ov = gp.get("elbow_r")
                if "hand_L" in held_props.get(cid, {}):
                    gp = rig_vivo.get_grip_pose(held_props[cid]["hand_L"])
                    if "arm_l" in gp:
                        arm_l_ov = gp["arm_l"]
                        elbow_l_ov = gp.get("elbow_l")

            # CAPA 5: MIRADA Y ORIENTACION 3D COHERENTE (incluyendo giro natural en cuarta pared!)
            is_4th_wall = target_emo in ACCIONES_CUARTA_PARED
            mirada_spec = base_mirada.get(cid)
            if explicit_act and explicit_act.get("mirada"):
                mirada_spec = explicit_act["mirada"]
            for cm in miradas_by_char.get(cid, []):
                if t >= float(cm.get("tiempo_s", 0.0)):
                    mirada_spec = cm.get("mirada", cm.get("objetivo"))

            yaw_eff = yaw
            head_follow = 0.28
            if is_4th_wall and cam_obj is not None:
                look_tgt = cam_obj
                head_follow = 0.42
                stats_act["cuarta_pared_frames"] += 1
                # Si estaba de espaldas o 3/4 contrario, girar el cuerpo hacia camara suavemente!
                cam_yaw = yaw_hacia_objetivo((loc[0], loc[1]), cam_xy, clamp_frontal=False)
                yaw_eff = _lerp_angle(yaw, cam_yaw, u_blend)
            elif near_transfer is not None:
                p_obj = (props_objs.get(near_transfer["instancia_id"]) or props_objs.get(near_transfer["prop_id"]) or {}).get("obj")
                look_tgt = p_obj if p_obj is not None else _resolve_gaze_target_obj(mirada_spec, ctx, cam_obj)
            elif mirada_spec is not None:
                look_tgt = _resolve_gaze_target_obj(mirada_spec, ctx, cam_obj)
            elif active_speaker_id and active_speaker_id != cid and active_speaker_id in rigs:
                look_tgt = rigs[active_speaker_id]
            else:
                look_tgt = None

            # CAPA 6: PARPADEO Y BOCA (reposo 'X' salvo fonemas externos)
            mouth_ov = _mouth_from_external_phonemes(active_dlg_by_char.get(cid), t)
            blink_ov = None
            if ritmo in ("silencio_post_remate", "pausa_incomoda") and is_4th_wall:
                # Parpadeo lento comico en el ultimo tercio del remate
                t_blink = max(0.2, dur_s - 1.15)
                if t_blink <= t <= (t_blink + 0.22):
                    blink_ov = True

            # Aplicar actuacion combinada a rig_vivo via biblioteca_actuacion
            if auto_listener_mode and arm_l_ov is None and arm_r_ov is None:
                seq = _pick_auto_listener_sequence(cid, pers_info[cid])
                spk_tgt = rigs.get(active_speaker_id)
                act.apply_listener_reaction(
                    rig, f, tuple(loc), yaw_eff, t=t,
                    seated=seated, speaker_target=spk_tgt,
                    perfil=perfil_nm, delay_s=char_delays[cid],
                    sequence=seq, idle_intensity=idl_int,
                )
            elif u_blend < 0.999 and prev_emo[cid] != target_emo:
                act.apply_acting_transition(
                    rig, f, tuple(loc), yaw_eff,
                    emocion_from=prev_emo[cid], emocion_to=target_emo, u=u_blend,
                    breath_t=t, style=trans_style, perfil=perfil_nm,
                    intensidad=intensidad, direccion=direccion, seated=seated,
                    look_target=look_tgt, head_follow=head_follow,
                    idle_intensity=idl_int, auto_blink=(blink_ov is None),
                    blink_override=blink_ov, mouth_override=mouth_ov,
                    arm_l_override=arm_l_ov, arm_r_override=arm_r_ov,
                    elbow_l_override=elbow_l_ov, elbow_r_override=elbow_r_ov,
                    walk_phase=walk_phase, walk_amp=walk_amp,
                )
            else:
                act.apply_acting(
                    rig, f, tuple(loc), yaw_eff,
                    emocion=target_emo, breath_t=t, seated=seated,
                    mouth_override=mouth_ov, blink_override=blink_ov,
                    arm_l_override=arm_l_ov, arm_r_override=arm_r_ov,
                    elbow_l_override=elbow_l_ov, elbow_r_override=elbow_r_ov,
                    intensidad=intensidad, direccion=direccion, perfil=perfil_nm,
                    look_target=look_tgt, head_follow=head_follow,
                    idle_intensity=idl_int, auto_blink=(blink_ov is None),
                    walk_phase=walk_phase, walk_amp=walk_amp,
                )

        # --- ANIMAR ANIMALES CUADRUPEDOS (rig_animal.py) ---
        for aid, arig in animals.items():
            aloc = list(cur_loc[aid])
            ayaw = float(cur_yaw[aid])
            a_act = "reposo"
            for mv in resolved_movs.get(aid, []):
                if mv["inicio_s"] <= t <= mv["fin_s"]:
                    u_m = _smoothstep((t - mv["inicio_s"]) / max(0.05, mv["fin_s"] - mv["inicio_s"]))
                    p0, p1 = mv["p_from"], mv["p_to"]
                    aloc = [p0[0] + (p1[0] - p0[0]) * u_m, p0[1] + (p1[1] - p0[1]) * u_m, p0[2] + (p1[2] - p0[2]) * u_m]
                    ayaw = yaw_hacia_objetivo((p0[0], p0[1]), (p1[0], p1[1]))
                    a_act = "caminar"
                    break
            for acc in acts_by_char.get(aid, []):
                if acc["inicio_s"] <= t <= acc["fin_s"]:
                    a_act = acc["accion"]
            cur_loc[aid] = aloc
            cur_yaw[aid] = ayaw
            rig_animal.apply_animal_action(arig, f, tuple(aloc), yaw=ayaw, action=a_act, phase=t * 5.0)

        # --- MOVIMIENTO AMBIENTAL DISCRETO EN EXTERIORES (NO DISTRAE) ---
        if ctx["is_colonia"] and (f == 1 or f % 3 == 0 or f == render_frames):
            esc_prod.animar_ambiente_discreto(
                f, t,
                flags={
                    "papel_picado": True,
                    "arboles": True,
                    "pajaros": True,
                    "cablebus": True,
                    "trafico_lejano": False,
                },
            )

    stats_act["oyentes_automaticos"] = sorted(stats_act["oyentes_automaticos"])
    return stats_act
