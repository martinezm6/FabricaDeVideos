"""
PRUEBA O — VIDA AUTONOMA DEL BARRIO SIN BRIAN NI KEVIN (v4.0)
Genera: validacion_O_barrio_vivo.mp4 (1080x1920 @ 30 fps, ~30 s)

Recorrido cinematografico por Colonia San Judas del Sur en 4 horarios distintos:
  1. MANANA (Av. Principal): vecinos barriendo (GAG_11), puesto de comida, Dona Cubetas (GAG_09),
     microbus y taxi circulando con ruedas girando, clientes y comerciantes.
  2. MEDIODIA (Callejon + Placita + Ladera): perros caminando (Solovino + Prieto), gato (El Micho),
     vecino intentando estacionarse eternamente (GAG_01), ninos jugando, obra abandonada (GAG_06).
  3. TARDE (Azotea + Calle principal): actividad en azotea con tinaco/lavadero, puestos ambulantes,
     patrulla ficticia del Oficial Ramirez patrullando lento.
  4. ATARDECER (Interior comercial La Guadalupana): Dona Lety atendiendo a vecinos y clientes
     incidentales con iluminacion calida atardecer_cdmx.
"""

import math
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import colonia_cdmx_v3 as col3
import lookdev_mx
import compositor_mx
import ambiente_modular as amb
import interiores_modulares as imod
import estudio_showcase as est
import escenarios_v4 as esc4
import transporte_v4 as tr4
import generador_incidentales as ginc
import gags_fondo as gf
import rig_vivo
import rig_animal
import biblioteca_actuacion as act
import escena_produccion as esc
import fx_narrativos as fxn
import transiciones_narrativas as trn

TMP = PROJ / "_tmp_val_O"


def _setup_colonia(hora="manana"):
    col3.build_colonia_v3()
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 18
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.filter_size = 1.85
    try:
        scene.eevee.use_gtao = True
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    lookdev_mx.setup_mexican_lookdev(scene)
    compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    amb.aplicar_horario(scene, hora)
    return scene


def _cam(name, loc, tgt, lens=28.0):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cd.lens = lens; cd.clip_start = 0.25; cd.clip_end = 400.0
    cam.location = loc
    cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


def _render_clip(scene, tag, nf):
    fdir = TMP / tag
    fdir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = nf
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(fdir / "frame_")
    bpy.ops.render.render(animation=True)
    out = TMP / f"{tag}_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30", "-i", str(fdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for png in fdir.glob("*.png"):
        png.unlink(missing_ok=True)
    fdir.rmdir()
    return out


def run_prueba_o():
    TMP.mkdir(parents=True, exist_ok=True)
    clips = []

    # ---- ESCENA 1: MANANA EN AV. PRINCIPAL (microbus, taxi, Dona Cubetas, barriendo, comida) ----
    c1 = TMP / "O01_manana_avenida.mp4"
    if not c1.exists():
        scene = _setup_colonia(hora="manana")
        cub = est.build_character("DonaCubetas", loc=(-10.0, 4.65, 0.16), do_rig=True)
        gf.spawn_gag_visual("GAG_09_DONA_CUBETAS", loc=(-11.5, 3.35, 0.0), nivel=2)
        esc4.load_escenario("puesto_tamales", origin=(-2.0, 4.4, 0.16))
        crowd = ginc.generar_multitud(
            ["trabajador", "comerciante", "cliente", "vecino"],
            [(-15.0, 4.65, 0.16), (-2.0, 4.65, 0.16), (-0.4, 4.65, 0.16), (-6.0, 4.65, 0.16)],
            seed=901,
        )
        micro = tr4.build_vehiculo("microbus", "Micro_O1", loc=(-26.0, 1.4, 0.0), rot_z=-math.pi * 0.5)
        taxi  = tr4.build_vehiculo("taxi",     "Taxi_O1",  loc=(12.0, -1.6, 0.0), rot_z=math.pi * 0.5)
        tr4.activar_luces(micro, True); tr4.activar_luces(taxi, True)
        esc.auditar_materiales_y_grafitis(scene)

        cam = _cam("Cam_O01", (-18.0, -2.5, 3.2), (-6.0, 4.0, 1.4), lens=26.0)
        scene.camera = cam
        nf = 180
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            u = (f - 1) / (nf - 1)
            # Paneo cinematografico suave a lo largo de la avenida
            cam.location = (-18.0 + u * 8.0, -2.6, 3.1)
            cam.rotation_euler = (mathutils.Vector((-6.0 + u * 6.0, 4.2, 1.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

            micro["root"].location = (-24.0 + u * 30.0, 1.4, 0.0)
            micro["root"].keyframe_insert("location", frame=f)
            tr4.rotar_ruedas(micro, u * 30.0, frame=f)
            taxi["root"].location = (12.0 - u * 26.0, -1.6, 0.0)
            taxi["root"].keyframe_insert("location", frame=f)
            tr4.rotar_ruedas(taxi, u * 26.0, frame=f)

            act.apply_acting(cub, f, (-10.0, 4.65, 0.16), 0.0, emocion="senalar_acusatorio", breath_t=t, perfil="DonaCubetas")
            for idx, it in enumerate(crowd):
                if idx == 3:
                    rig_vivo.pose_char(it["rig"], f, (-6.0 + u * 4.5, 4.65, 0.16), math.pi * 0.5, walk_phase=t * 6.5, walk_amp=0.9, breath_t=t)
                else:
                    act.apply_acting(it["rig"], f, it["loc"], 0.0, emocion="saludar_vecino" if idx == 1 else "reposo", breath_t=t + idx * 0.3)
        raw = _render_clip(scene, "O01", nf)
        fxn.estampar_etiqueta_narrativa(raw, c1, "07:30 AM — AV. PRINCIPAL DESPIERTA", "Microbus, tamales, vecinos barriendo y Dona Cubetas", color_hex="#FACC15")
        raw.unlink(missing_ok=True)
    clips.append(c1)

    # ---- ESCENA 2: MEDIODIA (Perros, gato, estacionamiento eterno GAG_01, ninos, obra abandonada) ----
    c2 = TMP / "O02_mediodia_barrio.mp4"
    if not c2.exists():
        scene = _setup_colonia(hora="mediodia")
        solo = est.build_single_animal("ElSolovino", loc=(-22.0, 4.6, 0.16), do_rig=True)
        micho = est.build_single_animal("ElMicho", loc=(-16.0, 4.8, 0.16), do_rig=True)
        gf.spawn_gag_visual("GAG_06_OBRA_ABANDONADA", loc=(-12.5, 1.8, 0.0))
        auto_est = tr4.build_vehiculo("auto_familiar_antiguo", "Auto_Gag01", loc=(-19.5, 2.3, 0.0), rot_z=-math.pi * 0.5)
        kids = ginc.generar_multitud(["estudiante", "estudiante", "vecino"], [(-14.2, 4.65, 0.16), (-12.8, 4.65, 0.16), (-20.8, 4.65, 0.16)], seed=902, with_prop=False)
        esc.auditar_materiales_y_grafitis(scene)

        cam = _cam("Cam_O02", (-22.0, -3.4, 2.8), (-15.0, 4.2, 1.1), lens=26.0)
        scene.camera = cam
        nf = 180
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            u = (f - 1) / (nf - 1)
            cam.location = (-21.0 + u * 7.5, -3.2, 2.7)
            cam.rotation_euler = (mathutils.Vector((-15.0 + u * 2.0, 4.0, 1.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

            gf.animar_estacionamiento_eterno(auto_est, f, base_loc=(-19.5, 2.3, 0.0), base_yaw=-math.pi * 0.5)
            rig_animal.pose_animal(solo, f, (-22.0 + u * 7.0, 4.55, 0.16), math.pi * 0.5, action="caminar", phase=t * 7.0)
            rig_animal.pose_animal(micho, f, (-16.0, 4.85, 0.16), 0.0, action="sentarse", phase=t * 2.0)
            for idx, it in enumerate(kids):
                act.apply_acting(it["rig"], f, it["loc"], 0.25 if idx == 0 else -0.25, emocion="celebrar" if idx < 2 else "confusion", breath_t=t + idx * 0.4)
        raw = _render_clip(scene, "O02", nf)
        fxn.estampar_etiqueta_narrativa(raw, c2, "12:40 PM — VIDA AUTONOMA DEL BARRIO", "Solovino, El Micho, obra abandonada y el vecino que nunca se estaciona", color_hex="#38BDF8")
        raw.unlink(missing_ok=True)
    clips.append(c2)

    # ---- ESCENA 3: TARDE (Azotea + Calle con Oficial Ramirez patrullando + puestos) ----
    c3 = TMP / "O03_tarde_azotea_patrulla.mp4"
    if not c3.exists():
        scene = _setup_colonia(hora="tarde")
        # Actividad en azotea de casa norte (z ≈ 5.6 m) + patrulla ficticia en avenida!
        esc4.load_escenario("azotea", origin=(-14.0, 8.2, 5.4))
        vec_az, _ = ginc.generar_incidental("vecino", idx=11, loc=(-14.0, 7.6, 5.5), seed=903, with_prop=False)
        pat = tr4.build_vehiculo("patrulla_ficticia", "Patrulla_O3", loc=(-26.0, -1.5, 0.0), rot_z=-math.pi * 0.5)
        tr4.activar_luces(pat, True, siren_em=5.0)
        ofi = est.build_character("OficialRamirez", loc=(-12.0, 4.65, 0.16), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)

        cam = _cam("Cam_O03", (-14.0, -6.5, 6.2), (-14.0, 6.0, 3.4), lens=26.0)
        scene.camera = cam
        nf = 180
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            u = (f - 1) / (nf - 1)
            cam.location = (-14.0, -6.5 + u * 1.5, 6.2 - u * 2.8)
            cam.rotation_euler = (mathutils.Vector((-14.0, 4.5, 4.8 - u * 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

            pat["root"].location = (-24.0 + u * 16.0, -1.5, 0.0)
            pat["root"].keyframe_insert("location", frame=f)
            tr4.rotar_ruedas(pat, u * 16.0, frame=f)
            act.apply_acting(vec_az, f, (-14.0, 7.6, 5.5), 0.0, emocion="saludar_vecino", breath_t=t)
            act.apply_acting(ofi, f, (-12.0, 4.65, 0.16), 0.0, emocion="esperar_respuesta", breath_t=t, perfil="OficialRamirez")
        raw = _render_clip(scene, "O03", nf)
        fxn.estampar_etiqueta_narrativa(raw, c3, "04:15 PM — AZOTEAS Y PATRULLAJE LENTO", "Colonia viva en multiples niveles con ladera y Cablebus", color_hex="#F97316")
        raw.unlink(missing_ok=True)
    clips.append(c3)

    # ---- ESCENA 4: ATARDECER EN INTERIOR COMERCIAL (La Guadalupana con Dona Lety y clientes) ----
    c4 = TMP / "O04_atardecer_tienda.mp4"
    if not c4.exists():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
        scene.render.resolution_x = 1080; scene.render.resolution_y = 1920; scene.render.fps = 30
        scene.eevee.taa_render_samples = 18
        world = bpy.data.worlds.new("W_O4"); scene.world = world; world.use_nodes = True
        world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.14, 0.11, 0.10, 1.0)
        world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.5
        imod.build_interior("interior_la_guadalupana", origin=(0, 0, 0))
        compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx")
        lety_a = esc.get_furniture_anchor("interior_la_guadalupana", "detras_mostrador")
        cli1_a = esc.get_furniture_anchor("interior_la_guadalupana", "cliente_mostrador_1")
        lety_loc = (0.0, max(1.65, lety_a["loc"][1]), 0.0)
        cli1_loc = (cli1_a["loc"][0], min(-0.55, cli1_a["loc"][1]), 0.0)
        cli2_loc = (0.85, -0.82, 0.0)
        lety = est.build_character("DonaLety", loc=lety_loc, do_rig=True)
        cli1, _ = ginc.generar_incidental("cliente", idx=1, loc=cli1_loc, seed=904)
        cli2, _ = ginc.generar_incidental("vecino",  idx=2, loc=cli2_loc, seed=905)
        esc.auditar_materiales_y_grafitis(scene)
        esc.validar_colision_personajes_mobiliario(scene, [lety, cli1, cli2], strict=True)
        clights = esc.setup_char_lighting()

        cam = _cam("Cam_O04", (0.2, -3.5, 1.75), (0.0, 1.4, 1.45), lens=30.0)
        scene.camera = cam
        esc.aim_char_lighting(clights, (0.0, 1.2, 0.0), cam.location, mode="interior")
        nf = 150
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            act.apply_acting(lety, f, lety_loc, 0.0, emocion="saludar_vecino", breath_t=t, perfil="DonaLety", look_target=cli1["root"])
            act.apply_acting(cli1, f, cli1_loc, math.pi - 0.18, emocion="entregar_objeto", breath_t=t, look_target=lety["root"])
            act.apply_acting(cli2, f, cli2_loc, math.pi + 0.22, emocion="esperar_respuesta", breath_t=t + 0.4)
        raw = _render_clip(scene, "O04", nf)
        fxn.estampar_etiqueta_narrativa(raw, c4, "06:45 PM — LA GUADALUPANA AL ATARDECER", "Dona Lety atiende clientes mientras cierra el dia en San Judas", color_hex="#FFD633")
        raw.unlink(missing_ok=True)
    clips.append(c4)

    out_final = PROJ / "validacion_O_barrio_vivo.mp4"
    trn.ensamblar_secuencia_con_transiciones(clips, ["disolucion", "disolucion", "disolucion"], out_final)
    print(f"OK! PRUEBA O LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_o()
