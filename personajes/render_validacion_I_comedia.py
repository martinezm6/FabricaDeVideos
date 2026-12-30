"""
PRUEBA I — Recursos de Comedia, HUD, Mundo Interior y Copias Mentales (`validacion_I_recursos_comedia.mp4`, Sección 14).

Vertical 1080x1920 @ 30 fps, ~54 segundos, 8 situaciones cómicas independientes cubriendo:
  1. Barras de estadísticas (Paciencia de Mamá -15%, Probabilidad de Regaño 185%, Credibilidad 4%) + Gota de sudor.
  2. Misión + Dinero ($2.50 MXN) + Inventario + Logro Desbloqueado ("NI UN PESO FIADO") en La Guadalupana.
  3. Zoom cómico repentino + Sombra dramática en rostro + Pupilas reducidas + Congelamiento de imagen.
  4. Rebobinado (<< REW) + Cámara lenta + Repetición deportiva con Mike y El Güero.
  5. Expectativa vs Realidad (Pantalla Dividida: Fantasía Épica vs calle con dos piedras).
  6. Recuerdo contradictorio + Mentira visualizada ("Versión de Brian" vs "Lo que realmente pasó").
  7. Reacción encadenada (Brian -> Kevin -> Chayo) + Mirada a cámara (4ta pared) + Triple interrogación (???).
  8. Pensamiento interno + Sala de Control Mental + 4 Copias Mentales de Brian + Llamada entrante ("MAMÁ").
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import colonia_cdmx_v3 as col
import estudio_showcase as est
import interiores_modulares as imod
import compositor_mx as cmx
import camaras_preset as cp
import camaras_especiales as ce
import biblioteca_actuacion as act
import escena_produccion as esc
import fx_comedia as fxc
import fx_narrativos as fxn
import hud_comedia as hud
import mundo_interior as mind
import universos_temporales as ut
import estilos_narrativos as estn
import transiciones_narrativas as trn
import produccion_larga as prodl


TMP = PROJ / "_tmp_val_I"


def _render_raw(scene, sid: str, n_frames: int) -> Path:
    sdir = TMP / sid
    sdir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = n_frames
    scene.render.filepath = str(sdir / "frame_")
    bpy.ops.render.render(animation=True)
    raw = TMP / f"{sid}_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(sdir / "frame_%04d.png"),
        "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(sdir, ignore_errors=True)
    return raw


def _setup_interior_scene(tipo: str):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 14
    scene.render.use_motion_blur = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = -0.12
    world = bpy.data.worlds.new("IntW")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.16, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 0.45
    if tipo == "mente":
        mind.build_mente_interior(origin=(0, 0, 0), modo="sala_control", alerta_roja=True, bsod=True, inteligencia_pct=12.0)
    else:
        imod.build_interior(tipo, origin=(0, 0, 0))
    cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    return scene


def run_prueba_i():
    TMP.mkdir(exist_ok=True)
    clips = []

    # ---- 1. Barras de estadísticas (negativas + >100%) + Gota de sudor en casa de Brian ----
    c1 = TMP / "I01_stats.mp4"
    if not c1.exists():
        scene = _setup_interior_scene("interior_casa_brian_sala_cocina")
        rb = est.build_single_human("ElBrian", (-0.8, 0.4, 0.0), do_rig=True)
        rm = est.build_single_human("Mama", (0.9, 0.5, 0.0), do_rig=True)
        fxc.add_gota_sudor("I01_Sudor", loc=(0.35, -0.25, 0.42), parent=rb["head"])
        esc.auditar_materiales_y_grafitis(scene)
        cam = cp.make_preset_camera("Cam_I01", "dos_personajes", (0.05, 0.45, 1.42), 0.0)
        cam.location = (0.05, -2.6, 1.62)
        cam.rotation_euler = (mathutils.Vector((0.05, 0.45, 1.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam
        nf = 165
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            act.apply_acting(rb, f, (-0.8, 0.4, 0.0), 0.45, emocion="mentir_nervioso", breath_t=t, look_target=rm["root"], perfil="ElBrian")
            act.apply_acting(rm, f, (0.9, 0.5, 0.0), -0.50, emocion="descubrir_mentira", breath_t=t, look_target=rb["root"], perfil="DonaRosaura")
        raw = _render_raw(scene, "I01_stats", nf)
        hud.apply_hud_to_clip(raw, c1, {
            "stats": [
                {"nombre": "Paciencia de Mamá", "valor": -15, "max": 100},
                {"nombre": "Probabilidad de Regaño", "valor": 185, "max": 100},
                {"nombre": "Credibilidad de Mentira", "valor": 4, "max": 100},
            ],
        })
        raw.unlink(missing_ok=True)
    clips.append(c1)

    # ---- 2. Misión + Dinero + Inventario + Logro Desbloqueado en La Guadalupana ----
    c2 = TMP / "I02_mision_logro.mp4"
    if not c2.exists():
        scene = _setup_interior_scene("interior_la_guadalupana")
        rb = est.build_single_human("ElBrian", (-0.55, -0.45, 0.0), do_rig=True)
        rl = est.build_single_human("DonaLety", (0.35, 1.52, 0.0), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)
        cam = cp.make_preset_camera("Cam_I02", "dos_personajes", (-0.1, 0.55, 1.48), 0.0)
        cam.location = (-0.2, -2.6, 1.72)
        cam.rotation_euler = (mathutils.Vector((-0.1, 0.65, 1.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam
        nf = 165
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            act.apply_acting(rb, f, (-0.55, -0.45, 0.0), math.pi - 0.3, emocion="suplicar", breath_t=t, look_target=rl["root"], perfil="ElBrian")
            act.apply_acting(rl, f, (0.35, 1.52, 0.0), 0.25, emocion="brazos_cruzados", breath_t=t, look_target=rb["root"], perfil="DonaLety")
        raw = _render_raw(scene, "I02_mision_logro", nf)
        hud.apply_hud_to_clip(raw, c2, {
            "mission": {
                "titulo": "Conseguir una Coca Fiada",
                "objetivos": [["Entrar seguro a La Guadalupana", "ok"], ["Convencer a Doña Lety", "fail"]],
                "tiempo": "00:12", "dificultad": "IMPOSIBLE", "recompensa": "1 Coca fría", "estado": "FALLIDA",
            },
            "inventory": {"dinero": 2.50, "items": ["Gorra roja", "1 Tazo", "Bolillo"], "y_pos": 1215},
            "achievement": {"titulo": "NI UN PESO FIADO", "descripcion": "Doña Lety te leyó la mente en 0.3 s", "y_pos": 1360},
        })
        raw.unlink(missing_ok=True)
    clips.append(c2)

    # ---- 3. Zoom cómico repentino + Sombra dramática en rostro + Pupilas reducidas + Congelamiento ----
    c3 = TMP / "I03_zoom_freeze.mp4"
    if not c3.exists():
        scene = _setup_interior_scene("interior_la_guadalupana")
        rb = est.build_single_human("ElBrian", (0.0, -0.58, 0.0), do_rig=True)
        fxc.add_sombra_rostro(rb, "I03_Sombra")
        fxc.set_ojos_reaccion(rb, "pupilas_reducidas")
        fxc.add_lineas_preocupacion("I03_Gloom", loc=(0, -0.35, 0.45), parent=rb["head"])
        esc.auditar_materiales_y_grafitis(scene)
        nf = 110
        cam = ce.make_special_camera("Cam_I03", "zoom_comico_repentino", (0.0, -0.58, 1.85), 0.0, 1, nf)
        scene.camera = cam
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            act.apply_acting(rb, f, (0.0, -0.58, 0.0), 0.0, emocion="ser_descubierto", breath_t=t, look_target=cam, perfil="ElBrian")
            fxc.apply_temblor_comico(rb, (0.0, -0.58, 0.0), f, intensidad=0.03)
        raw = _render_raw(scene, "I03_zoom_freeze", nf)
        frz = TMP / "I03_frz.mp4"
        fxn.congelamiento_imagen(raw, frz, freeze_at_s=3.2, freeze_dur_s=1.8, label="EN ESE MOMENTO SUPO QUE LA REGÓ")
        prodl.stitch_episode([raw, frz], c3)
        raw.unlink(missing_ok=True); frz.unlink(missing_ok=True)
    clips.append(c3)

    # ---- ESCENAS EN LA COLONIA (4, 5, 6, 7) ----
    need_col = any(not (TMP / f"{k}.mp4").exists() for k in ("I04_rew_replay", "I05_expectativa_realidad", "I06_mentira_recuerdo", "I07_reaccion_encadenada"))
    if need_col:
        col.build_colonia_v3()
        scene = bpy.context.scene
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
        rb = est.build_single_human("ElBrian", (-14.0, 4.65, 0.16), do_rig=True)
        rk = est.build_single_human("ElKevin", (-12.5, 4.65, 0.16), do_rig=True)
        rc = est.build_single_human("LaChayo", (-11.0, 4.65, 0.16), do_rig=True)
        rmk = est.build_single_human("ElMike", (18.0, 21.0, 0.16), do_rig=True)
        rgu = est.build_single_human("ElGuero", (20.0, 21.0, 0.16), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)

        # 4. Rebobinado + Cámara Lenta + Repetición Deportiva (Mike & El Güero en avenida abierta frente a la cancha!)
        c4 = TMP / "I04_rew_replay.mp4"
        if not c4.exists():
            with ut.RealidadTemporal("I04_SPORT", scene=scene, seed=401):
                estn.aparecer_o_desaparecer_objeto(rb, 1, False)
                estn.aparecer_o_desaparecer_objeto(rk, 1, False)
                estn.aparecer_o_desaparecer_objeto(rc, 1, False)
                cam = cp.make_preset_camera("Cam_I04", "dos_personajes", (-13.0, 4.65, 1.55), facing_yaw=0.0, validate=True, subject_objs=[rmk["root"], rgu["root"]], strict_validate=False)
                scene.camera = cam
                for f in range(1, 91):
                    t = (f - 1) / 30.0
                    act.apply_acting(rmk, f, (-14.0, 4.65, 0.16), 0.35, emocion="celebrar_prematuro", breath_t=t, perfil="ElMike")
                    act.apply_acting(rgu, f, (-12.0, 4.65, 0.16), -0.35, emocion="reclamar", breath_t=t, perfil="ElGuero")
                raw = _render_raw(scene, "I04_base", 90)
                rew = TMP / "I04_rew.mp4"
                rep = TMP / "I04_rep.mp4"
                fxn.rebobinado(raw, rew, speed=2.0)
                fxn.repeticion_instantanea(raw, rep, slow_factor=0.55, label="REPETICIÓN DEPORTIVA")
                prodl.stitch_episode([raw, rew, rep], c4)
                for p in (raw, rew, rep):
                    p.unlink(missing_ok=True)
        clips.append(c4)

        # 5. Expectativa vs Realidad (Pantalla Dividida: Fantasía Épica vs calle normal)
        c5 = TMP / "I05_expectativa_realidad.mp4"
        if not c5.exists():
            top_mp4 = TMP / "I05_top.mp4"
            bot_mp4 = TMP / "I05_bot.mp4"
            with ut.RealidadTemporal("I05_EPIC", scene=scene, seed=501):
                estn.aparecer_o_desaparecer_objeto(rk["root"], 1, False)
                estn.aparecer_o_desaparecer_objeto(rc["root"], 1, False)
                cam = ce.make_special_camera("Cam_I05T", "contrapicado_heroico", (-14.0, 4.65, 1.55), 0.0, 1, 120)
                scene.camera = cam
                estn.aplicar_estilo_narrativo(scene, "FANTASIA_EPICA", subject_loc=(-14.0, 4.65, 0.16))
                for f in range(1, 121):
                    act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.0, emocion="posar_heroico", breath_t=(f - 1) / 30.0, perfil="ElBrian")
                top_mp4 = _render_raw(scene, "I05_top", 120)
            with ut.RealidadTemporal("I05_REAL", scene=scene, seed=502):
                cam = cp.make_preset_camera("Cam_I05B", "plano_medio", (-14.0, 4.65, 1.45), 0.0)
                scene.camera = cam
                for f in range(1, 121):
                    act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.0, emocion="equivocarse", breath_t=(f - 1) / 30.0, perfil="ElBrian")
                bot_mp4 = _render_raw(scene, "I05_bot", 120)
            fxn.pantalla_dividida(top_mp4, bot_mp4, c5, label_top="EXPECTATIVA (FINAL MUNDIALISTA)", label_bot="REALIDAD (DOS PIEDRAS EN LA CALLE)")
            top_mp4.unlink(missing_ok=True); bot_mp4.unlink(missing_ok=True)
        clips.append(c5)

        # 6. Recuerdo contradictorio / Mentira visualizada ("Versión de Brian" -> "Lo que realmente pasó")
        c6 = TMP / "I06_mentira_recuerdo.mp4"
        if not c6.exists():
            m_a = TMP / "I06_a.mp4"
            m_b = TMP / "I06_b.mp4"
            with ut.RealidadTemporal("I06_VER_BRIAN", scene=scene, seed=601):
                estn.aplicar_estilo_narrativo(scene, "RECUERDO_INFANCIA", subject_loc=(-14.0, 4.65, 0.16))
                cam = cp.make_preset_camera("Cam_I06A", "plano_medio", (-14.0, 4.65, 1.45), 0.0)
                scene.camera = cam
                for f in range(1, 91):
                    act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.0, emocion="mentir_confiado", breath_t=(f - 1) / 30.0, perfil="ElBrian")
                raw_a = _render_raw(scene, "I06_a", 90)
                fxn.estampar_etiqueta_narrativa(raw_a, m_a, "VERSIÓN DE BRIAN", "'Yo ni corrí, la perrita me tuvo miedo...'")
                raw_a.unlink(missing_ok=True)
            with ut.RealidadTemporal("I06_REAL_PASO", scene=scene, seed=602):
                estn.aplicar_estilo_narrativo(scene, "RECUERDO_RECIENTE", subject_loc=(-14.0, 4.65, 0.16))
                cam = cp.make_preset_camera("Cam_I06B", "plano_medio", (-14.0, 4.65, 1.45), 0.0)
                scene.camera = cam
                for f in range(1, 91):
                    estn.correr_sin_avanzar(rb, f, (-14.0, 4.65, 0.16), yaw=-math.pi * 0.5, t=(f - 1) / 30.0)
                raw_b = _render_raw(scene, "I06_b", 90)
                fxn.estampar_etiqueta_narrativa(raw_b, m_b, "LO QUE REALMENTE PASÓ", "Salió volando a la primera ladrada", color_hex="#EF4444")
                raw_b.unlink(missing_ok=True)
            trn.unir_con_transicion(m_a, m_b, c6, tipo="cambio_version_historia")
            m_a.unlink(missing_ok=True); m_b.unlink(missing_ok=True)
        clips.append(c6)

        # 7. Reacción encadenada (Brian -> Kevin -> Chayo) + Mirada a cámara + Triple interrogación
        c7 = TMP / "I07_reaccion_encadenada.mp4"
        if not c7.exists():
            with ut.RealidadTemporal("I07_CHAIN", scene=scene, seed=701):
                fxc.add_triple_interrogacion("I07_QQQ", loc=(-12.5, 4.65, 3.05))
                cam = cp.make_framing_camera("Cam_I07", [rb, rk, rc], variante="grupo_tres_mas", facing_yaw=0.0)
                scene.camera = cam
                nf = 165
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    if f <= 105:
                        act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.25, emocion="explicacion_absurda", breath_t=t, perfil="ElBrian")
                    else:
                        act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.0, emocion="mirar_camara_ayuda", breath_t=t, look_target=cam, perfil="ElBrian")
                    act.apply_listener_reaction(rk, f, (-12.5, 4.65, 0.16), -0.15, t, speaker_target=rb["root"], sequence=[(0.0, "escuchar_atento"), (1.2, "dudar_explicacion"), (2.6, "verguenza_ajena")], perfil="ElKevin")
                    act.apply_listener_reaction(rc, f, (-11.0, 4.65, 0.16), -0.35, t, speaker_target=rb["root"], sequence=[(0.0, "escuchar_atento"), (2.0, "descubrir_mentira"), (3.5, "mirar_camara_mentira")], perfil="LaChayo")
                raw = _render_raw(scene, "I07_chain", nf)
                fxn.estampar_etiqueta_narrativa(raw, c7, "REACCIÓN ENCADENADA + 4TA PARED", "Cada personaje reacciona con su propio perfil y ritmo")
                raw.unlink(missing_ok=True)
        clips.append(c7)
    else:
        clips += [TMP / f"{k}.mp4" for k in ("I04_rew_replay", "I05_expectativa_realidad", "I06_mentira_recuerdo", "I07_reaccion_encadenada")]

    # ---- 8. Pensamiento Interno + Sala de Control Mental + 4 Copias Mentales de Brian + Llamada "MAMÁ" ----
    c8 = TMP / "I08_mente_copias.mp4"
    if not c8.exists():
        scene = _setup_interior_scene("mente")
        with ut.RealidadTemporal("I08_MIND", scene=scene, seed=801) as r_mind:
            copias = mind.spawn_copias_mentales(r_mind, "ElBrian", origin=(0.0, 0.0, 0.0))
            esc.auditar_materiales_y_grafitis(scene)
            cam = cp.make_preset_camera("Cam_I08", "plano_abierto", (0.0, 0.4, 1.45), 0.0)
            cam.location = (0.0, -5.2, 2.05)
            cam.rotation_euler = (mathutils.Vector((0.0, 0.8, 1.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.camera = cam
            nf = 165
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                for idx, cp_it in enumerate(copias):
                    act.apply_acting(cp_it["rig"], f, cp_it["loc"], (idx - 1.5) * 0.25, emocion=cp_it["emocion"], breath_t=t + idx * 0.4, perfil="ElBrian")
            raw = _render_raw(scene, "I08_mind", nf)
            hud.apply_hud_to_clip(raw, c8, {
                "phone": {"remitente": "MAMÁ (CELULAR)", "mensaje": "Brian, ¿dónde dejaste las tortillas?", "es_llamada": True, "y_pos": 275},
                "stats": [{"nombre": "Inteligencia", "valor": 12, "max": 100}, {"nombre": "Capacidad de Improvisación", "valor": -8, "max": 100}],
                "stats_y": 1320,
            })
            raw.unlink(missing_ok=True)
    clips.append(c8)

    # Ensamblar las 8 viñetas cómicas con transiciones especiales variadas!
    transitions = [
        "barrido_lateral",
        "pagina_comic",
        "cambio_canal",
        "videojuego",
        "entrada_flashback",
        "barrido_rapido_camara",
        "entrada_pensamiento",
    ]
    out_final = PROJ / "validacion_I_recursos_comedia.mp4"
    trn.ensamblar_secuencia_con_transiciones(clips, transitions, out_final)
    print(f"OK! PRUEBA I LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_i()
