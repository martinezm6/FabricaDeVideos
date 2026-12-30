"""
PRUEBA M — SATIRA POLITICA: "LA INAUGURACION DEL BACHE" (v4.0)
Genera: validacion_M_inauguracion_bache.mp4 (1080x1920 @ 30 fps, ~34 s)

Historia completa de Seccion 22:
  1. Templete politico MPT en Av. Principal con lona dinamica, reporteros, fotografos y vecinos.
  2. Lic. Trujillo da discurso y corta el liston rojo con tijeras gigantes; funcionarios aplauden.
  3. Revelacion: solo pintaron un circulo blanco alrededor del bache + grafica manipulada 99.4%.
  4. Pasa un automovil interactivo y cae de golpe en el mismo bache!
  5. Lic. Trujillo posa feliz para la foto + portada de periodico EL CHISMOSO DEL SUR.
  6. Brian y Kevin observan; Kevin mira a camara con silencio post-remate mientras al fondo
     trabajadores cuelgan la lona "SEGUNDA ETAPA DE LA OBRA".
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
import estudio_showcase as est
import escenarios_v4 as esc4
import transporte_v4 as tr4
import generador_incidentales as ginc
import satira_grafica as satg
import props_v4
import rig_vivo
import biblioteca_actuacion as act
import validar_camaras as vcam
import escena_produccion as esc
import fx_narrativos as fxn
import hud_comedia as hud
import ritmo_comico as rtm
import transiciones_narrativas as trn

TMP = PROJ / "_tmp_val_M"


def _setup_colonia():
    col3.build_colonia_v3()
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 20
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
    return scene


def _cam(name, loc, tgt, lens=32.0):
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


def _overlay_png_on_mp4(in_mp4: Path, png_path: Path, out_mp4: Path, x=40, y=1040, w=1000):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(png_path),
        "-filter_complex", f"[1:v]scale={w}:-1[ov];[0:v][ov]overlay={x}:{y}:format=auto[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_prueba_m():
    TMP.mkdir(parents=True, exist_ok=True)
    scene = _setup_colonia()

    # Cargar escenario temporal de inauguracion de obra SOBRE Av. Principal (x=-18, y=2.2)
    origin = (-18.0, 2.2, 0.02)
    _, esc_root, anc = esc4.load_escenario("inauguracion_obra", origin=origin)

    # Generar graficos dinamicos de satira mexicana (sin logos reales)
    lona1_png = TMP / "lona_etapa1.png"
    lona2_png = TMP / "lona_etapa2.png"
    graf_png  = TMP / "grafica_trujillo.png"
    news_png  = TMP / "periodico_bache.png"
    satg.generar_lona_obra(lona1_png, "GRAN INAUGURACION HISTORICA", "REPARACION TOTAL DEL BACHE #42", "INVERSION: $4,800,000 MXN  |  PARTIDO MPT")
    satg.generar_lona_obra(lona2_png, "PROXIMAMENTE: SEGUNDA ETAPA", "AHORA SI VAMOS A TRAER ASFALTO", "OTROS $6,200,000 MXN  |  SOLO APLAUDAN")
    satg.generar_grafica_manipulada(graf_png, "APROBACION LIC. TRUJILLO (ENCUESTA PROPIA)")
    satg.generar_periodico(news_png, "INAUGURAN BACHE CON CIRCULO DE GIS", "Cae coche a los 4 segundos; anuncian Segunda Etapa")

    lona1_3d = satg.crear_lona_3d("Lona_Etapa1", str(lona1_png), width=5.6, height=2.6, loc=(-18.0, 5.55, 2.55))
    lona2_3d = satg.crear_lona_3d("Lona_Etapa2", str(lona2_png), width=4.8, height=2.2, loc=(-18.0, 5.42, 2.65))
    lona2_3d.hide_viewport = True; lona2_3d.hide_render = True

    # Reparto: Lic. Trujillo + Oficial Ramirez + Brian + Kevin + multitud sin clones
    truj = est.build_character("LicTrujillo", loc=anc["liston"], do_rig=True)
    sciss = props_v4.attach_prop_v4(truj, "tijeras_gigantes", "Tijeras_Trujillo")
    brian = est.build_character("ElBrian", loc=(-14.2, -1.2, 0.02), do_rig=True)
    kevin = est.build_character("ElKevin", loc=(-13.0, -1.2, 0.02), do_rig=True)

    crowd_pos = [
        (-20.4, 3.3, 0.62), (-15.6, 3.3, 0.62),  # funcionarios en templete
        (-21.6, 0.6, 0.02), (-20.2, 0.4, 0.02),  # reportero y fotografo
        (-15.5, 0.6, 0.02), (-16.6, 0.4, 0.02),  # vecinos
        (-20.6, 5.1, 0.16), (-15.4, 5.1, 0.16),  # trabajadores al fondo para Segunda Etapa
    ]
    crowd = ginc.generar_multitud(
        ["funcionario", "funcionario", "reportero", "fotografo", "vecino", "vecino", "trabajador", "trabajador"],
        crowd_pos, seed=555,
    )
    veh = tr4.build_vehiculo("auto_compacto", "Auto_Bache", loc=(-30.0, 0.55, 0.0), rot_z=-math.pi * 0.5)
    tr4.activar_luces(veh, True)
    esc.auditar_materiales_y_grafitis(scene)
    clights = esc.setup_char_lighting()

    liston_l = bpy.data.objects.get("liston_rojo_L")
    liston_r = bpy.data.objects.get("liston_rojo_R")

    clips = []

    # ---- T1: Corte de liston + funcionarios aplaudiendo (5.5s) ----
    c1 = TMP / "M01_liston.mp4"
    if not c1.exists():
        cam = _cam("Cam_M01", (-18.0, -4.6, 2.05), (-18.0, 2.0, 1.85), lens=28.0)
        scene.camera = cam
        vcam.validar_camara_toma(scene, cam, frames=[1, 80, 165], subject_objs=[truj["root"]], shot_name="M01_liston", strict=False)
        veh["root"].location = (-40.0, 0.55, 0.0)
        for f in range(1, 166):
            t = (f - 1) / 30.0
            cut = (f >= 95)
            if liston_l and liston_r:
                liston_l.rotation_euler = (0.0, 0.55 if cut else 0.0, 0.0)
                liston_r.rotation_euler = (0.0, -0.55 if cut else 0.0, 0.0)
                liston_l.keyframe_insert("rotation_euler", frame=f)
                liston_r.keyframe_insert("rotation_euler", frame=f)
            act.apply_acting(truj, f, (-18.0, 1.85, 0.02), 0.0, emocion=("posar_foto_politico" if cut else "discurso_politico"), breath_t=t, perfil="LicTrujillo")
            for idx, it in enumerate(crowd):
                em = "aplauso_sarcastico" if (cut and idx < 2) else "escuchar_atento"
                yaw = 0.0 if idx < 2 else (0.6 if it["loc"][0] < -18 else -0.6)
                act.apply_acting(it["rig"], f, it["loc"], yaw, emocion=em, breath_t=t + idx * 0.2)
            act.apply_acting(brian, f, (-14.2, -1.2, 0.02), -0.55, emocion="curiosidad", breath_t=t, perfil="ElBrian")
            act.apply_acting(kevin, f, (-13.0, -1.2, 0.02), -0.65, emocion="desprecio_absoluto", breath_t=t, perfil="ElKevin")
        raw = _render_clip(scene, "M01", 165)
        fxn.estampar_etiqueta_narrativa(raw, c1, "INAUGURACION HISTORICA DEL BACHE #42", "Lic. Trujillo corta el liston rojo mientras aplauden", color_hex="#FFD633")
        raw.unlink(missing_ok=True)
    clips.append(c1)

    # ---- T2: Revelacion del circulo de gis + Grafica manipulada 99.4% (5.0s) ----
    c2 = TMP / "M02_circulo.mp4"
    if not c2.exists():
        cam = _cam("Cam_M02", (-18.0, -4.2, 3.85), (-18.0, 0.55, 0.20), lens=32.0)
        scene.camera = cam
        for f in range(1, 151):
            t = (f - 1) / 30.0
            act.apply_acting(truj, f, (-18.0, 2.05, 0.02), 0.0, emocion="sonrisa_falsa", breath_t=t, perfil="LicTrujillo")
        raw = _render_clip(scene, "M02", 150)
        _overlay_png_on_mp4(raw, graf_png, c2, x=40, y=1040, w=1000)
        raw.unlink(missing_ok=True)
    clips.append(c2)

    # ---- T3: Automovil pasa y cae directo en el bache! (5.0s) ----
    c3 = TMP / "M03_coche_bache.mp4"
    if not c3.exists():
        cam = _cam("Cam_M03", (-18.0, -5.8, 1.80), (-18.0, 0.55, 0.85), lens=30.0)
        scene.camera = cam
        for f in range(1, 151):
            t = (f - 1) / 30.0
            u = (f - 1) / 149.0
            vx = -27.0 + u * 18.0
            # Caida brusca al cruzar x=-18.0 (el bache!)
            d_bache = abs(vx - (-18.0))
            dip_z = -0.32 * math.exp(-(d_bache / 0.85) ** 2)
            pitch = 0.22 * math.sin((vx + 18.0) * 1.8) * math.exp(-(d_bache / 1.4) ** 2)
            veh["root"].location = (vx, 0.55, dip_z)
            veh["root"].rotation_euler = (0.0, pitch, -math.pi * 0.5)
            veh["root"].keyframe_insert("location", frame=f)
            veh["root"].keyframe_insert("rotation_euler", frame=f)
            tr4.rotar_ruedas(veh, u * 18.0, frame=f)
            act.apply_acting(truj, f, (-18.0, 2.15, 0.02), 0.0, emocion="posar_foto_politico", breath_t=t, perfil="LicTrujillo")
        raw = _render_clip(scene, "M03", 150)
        fxn.estampar_etiqueta_narrativa(raw, c3, "PRIMER VEHICULO EN PROBAR LA OBRA", "¡CLANK! — El Lic. Trujillo sigue posando para la foto", color_hex="#EF4444")
        raw.unlink(missing_ok=True)
    clips.append(c3)

    # ---- T4: Portada de periodico EL CHISMOSO DEL SUR + foto politica (4.5s) ----
    c4 = TMP / "M04_periodico.mp4"
    if not c4.exists():
        veh["root"].location = (-40.0, 0.55, 0.0)
        cam = _cam("Cam_M04", (-18.0, -1.2, 1.95), (-18.0, 2.1, 1.85), lens=40.0)
        scene.camera = cam
        for f in range(1, 136):
            t = (f - 1) / 30.0
            act.apply_acting(truj, f, (-18.0, 2.1, 0.02), 0.0, emocion="posar_foto_politico", breath_t=t, perfil="LicTrujillo", look_target=cam)
        raw = _render_clip(scene, "M04", 135)
        _overlay_png_on_mp4(raw, news_png, c4, x=40, y=1020, w=1000)
        raw.unlink(missing_ok=True)
    clips.append(c4)

    # ---- T5: Remate — Brian y Kevin ven la lona 'SEGUNDA ETAPA'; Kevin mira a camara + silencio (6.5s) ----
    c5 = TMP / "M05_remate_kevin.mp4"
    if not c5.exists():
        lona2_3d.hide_viewport = False; lona2_3d.hide_render = False
        lona1_3d.hide_viewport = True;  lona1_3d.hide_render = True
        cam = _cam("Cam_M05", (-16.6, -4.6, 1.55), (-17.2, 1.8, 1.65), lens=32.0)
        scene.camera = cam
        esc.aim_char_lighting(clights, (-16.8, -0.8, 0.02), cam.location, mode="exterior")
        for f in range(1, 151):
            t = (f - 1) / 30.0
            # Trabajadores sosteniendo / acomodando la lona de Segunda Etapa al fondo!
            for idx in (6, 7):
                act.apply_acting(crowd[idx]["rig"], f, crowd[idx]["loc"], 0.0, emocion="reparar_con_cinta", breath_t=t)
            act.apply_acting(brian, f, (-17.4, -1.0, 0.02), 0.15, emocion="confusion", breath_t=t, perfil="ElBrian")
            if f < 55:
                act.apply_acting(kevin, f, (-16.1, -1.0, 0.02), -0.15, emocion="desprecio_absoluto", breath_t=t, perfil="ElKevin", look_target=lona2_3d)
            else:
                act.apply_acting(kevin, f, (-16.1, -1.0, 0.02), 0.0, emocion="camara_post_estupidez", breath_t=t, perfil="ElKevin", look_target=cam, blink_override=(98 <= f <= 106))
        raw = _render_clip(scene, "M05", 150)
        raw_hold = TMP / "M05_hold.mp4"
        rtm.sostener_ultimo_frame(raw, raw_hold, extra_s=1.2)
        fxn.estampar_etiqueta_narrativa(raw_hold, c5, "PROXIMAMENTE: SEGUNDA ETAPA", "Kevin mira a camara. Silencio incomodo.", color_hex="#FFD633")
        raw.unlink(missing_ok=True); raw_hold.unlink(missing_ok=True)
    clips.append(c5)

    out_final = PROJ / "validacion_M_inauguracion_bache.mp4"
    trn.ensamblar_secuencia_con_transiciones(
        clips,
        ["corte_directo", "corte_abrupto_comico", "barrido_rapido_camara", "corte_directo"],
        out_final,
    )
    print(f"OK! PRUEBA M LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_m()
