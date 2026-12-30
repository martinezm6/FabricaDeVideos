"""
PRUEBA G — Comparación de los 21 Estilos Narrativos (`validacion_G_estilos_narrativos.mp4`, Sección 12).

Vertical 1080x1920 @ 30 fps, ~94.5 s (21 estilos x 4.5 s = 135 frames c/u).
Usa a El Brian y El Kevin en la misma calle reconocible de Colonia San Judas del Sur,
con movimiento real de personajes, miradas, gestos y ambiente en CADA estilo.
Reanudable por bloque en `_tmp_val_G/`.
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
import compositor_mx as cmx
import camaras_preset as cp
import camaras_especiales as ce
import biblioteca_actuacion as act
import escena_produccion as esc
import universos_temporales as ut
import estilos_narrativos as estn
import produccion_larga as prodl
import validar_camaras as vcam


ESTILOS_ORDEN_21 = [
    ("01_realidad",             "REALIDAD",              "1. REALIDAD ORIGINAL (CDMX)"),
    ("02_sueno_leve",           "SUENO_LEVE",            "2. SUEÑO LEVE"),
    ("03_sueno_retro",          "SUENO_RETRO",           "3. SUEÑO RETRO (LOW-POLY PS1/N64)"),
    ("04_sueno_retro_extremo",  "SUENO_RETRO_EXTREMO",   "4. SUEÑO RETRO EXTREMO (1996)"),
    ("05_pesadilla",            "PESADILLA",             "5. PESADILLA (TERROR CÓMICO)"),
    ("06_recuerdo_reciente",    "RECUERDO_RECIENTE",     "6. RECUERDO RECIENTE"),
    ("07_recuerdo_infancia",    "RECUERDO_INFANCIA",     "7. RECUERDO DE INFANCIA"),
    ("08_recuerdo_antiguo",     "RECUERDO_ANTIGUO",      "8. RECUERDO ANTIGUO (4:3)"),
    ("09_imaginacion_cuaderno", "IMAGINACION_CUADERNO",  "9. IMAGINACIÓN DE CUADERNO"),
    ("10_fantasia_epica",       "FANTASIA_EPICA",        "10. FANTASÍA ÉPICA DE GRANDEZA"),
    ("11_comic",                "COMIC",                 "11. ESTILO CÓMIC"),
    ("12_videojuego_retro",     "VIDEOJUEGO_RETRO",      "12. VIDEOJUEGO RETRO"),
    ("13_detective_noir",       "DETECTIVE_NOIR",        "13. DETECTIVE NOIR"),
    ("14_telenovela",           "TELENOVELA",            "14. TELENOVELA DRAMÁTICA"),
    ("15_documental",           "DOCUMENTAL",            "15. FALSO DOCUMENTAL"),
    ("16_camara_seguridad",     "CAMARA_SEGURIDAD",      "16. CÁMARA DE SEGURIDAD (CCTV)"),
    ("17_celular",              "CELULAR",               "17. GRABACIÓN DE CELULAR"),
    ("18_video_casero",         "VIDEO_CASERO",          "18. VIDEO CASERO (VHS)"),
    ("19_noticiero",            "NOTICIERO",             "19. NOTICIERO (ÚLTIMA HORA)"),
    ("20_transmision_deportiva","TRANSMISION_DEPORTIVA", "20. TRANSMISIÓN DEPORTIVA"),
    ("21_regreso_realidad",     "REALIDAD",              "21. REGRESO A LA REALIDAD ORIGINAL"),
]


def run_prueba_g(only_range=None):
    tmp_dir = PROJ / "_tmp_val_G"
    tmp_dir.mkdir(exist_ok=True)

    # Construir escena base UNA SOLA VEZ y aislar cada estilo dentro de RealidadTemporal!
    col.build_colonia_v3()
    loc_b = (-14.1, 4.65, 0.16)
    loc_k = (-12.5, 4.65, 0.16)
    rb = est.build_single_human("ElBrian", loc_b, do_rig=True)
    rk = est.build_single_human("ElKevin", loc_k, do_rig=True)
    esc.auditar_materiales_y_grafitis(bpy.context.scene)
    cmx.setup_compositor_mx(bpy.context.scene, mood="atardecer_cdmx")
    char_lights = esc.setup_char_lighting()

    scene = bpy.context.scene
    n_frames = 135  # 4.5 s por estilo x 21 = 94.5 s total!
    scene.frame_start = 1
    scene.frame_end = n_frames

    # Animar a Brian y Kevin con actuación real, reacciones y movimiento ambiental constante
    for f in range(1, n_frames + 1):
        t = (f - 1) / 30.0
        u = (f - 1) / max(1, n_frames - 1)
        env = act.gesture_envelope(u, anticipation=0.14, hold_end=0.78)
        act.apply_acting_transition(
            rb, f, loc_b, 0.24,
            emocion_from="explicar_idea", emocion_to="presumir", u=env,
            breath_t=t, perfil="ElBrian", look_target=rk["root"], head_follow=0.14,
            idle_intensity=0.65, auto_blink=True, mouth_override="X",
        )
        act.apply_listener_reaction(
            rk, f, loc_k, -0.32, t,
            speaker_target=rb["root"],
            sequence=[(0.0, "escuchar_atento"), (1.4, "dudar_explicacion"), (2.8, "incredulidad")],
            perfil="ElKevin", idle_intensity=0.55,
        )
        esc.animar_ambiente_discreto(f, t, flags={"papel_picado": True, "arboles": True, "pajaros": True, "cablebus": True, "trafico_lejano": False})

    clips = []
    subset = ESTILOS_ORDEN_21[only_range[0]:only_range[1]] if only_range else ESTILOS_ORDEN_21

    for sid, estilo, label in subset:
        out_mp4 = tmp_dir / f"{sid}.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 25000:
            print(f"  [RESUME] {out_mp4.name}")
            clips.append(out_mp4)
            continue

        with ut.RealidadTemporal(f"VAL_G_{sid}", scene=scene, seed=2026) as r_tmp:
            # Cámara base coherente entre estilos (con variaciones cinematográficas propias de CCTV, épico, telenovela, documental)
            tgt = (-13.3, 4.65, 1.48)
            if estilo == "CAMARA_SEGURIDAD":
                cam = ce.make_special_camera(f"Cam_{sid}", "camara_seguridad", tgt, 0.0, 1, n_frames)
                cam.location = (-11.2, -1.8, 4.4)
                cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
            elif estilo == "FANTASIA_EPICA":
                cam = ce.make_special_camera(f"Cam_{sid}", "contrapicado_heroico", tgt, 0.0, 1, n_frames)
            elif estilo == "TELENOVELA":
                cam = ce.make_special_camera(f"Cam_{sid}", "acercamiento_dramatico", (-14.1, 4.65, 1.72), 0.0, 1, n_frames)
            elif estilo == "DOCUMENTAL":
                cam = ce.make_special_camera(f"Cam_{sid}", "camara_documental", tgt, 0.0, 1, n_frames)
            elif estilo == "CELULAR":
                cam = ce.make_special_camera(f"Cam_{sid}", "camara_celular", tgt, 0.0, 1, n_frames)
            elif estilo == "VIDEOJUEGO_RETRO":
                cam = ce.make_special_camera(f"Cam_{sid}", "isometrica", tgt, 0.0, 1, n_frames)
                cam.location = (-9.0, -2.5, 5.2)
                cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
            else:
                cam = cp.make_preset_camera(f"Cam_{sid}", "dos_personajes", tgt, facing_yaw=0.0)
            scene.camera = cam
            esc.aim_char_lighting(char_lights, tgt, cam.location, mode="exterior")

            # Efectos específicos de pesadilla (estirar fachadas) o sueño extremo
            if estilo == "PESADILLA":
                r_tmp.alterar_edificio("AVN_", scale_z=1.75)

            estn.aplicar_estilo_narrativo(scene, estilo=estilo, intensidad=1.0, subject_loc=tgt)
            vcam.validar_camara_toma(
                scene, cam, frames=[1, n_frames // 2, n_frames],
                subject_objs=[rb["root"], rk["root"]],
                shot_name=sid, strict=False,
                narrative_exceptions=["DREAM_SURREAL_OK"] if estilo in ("PESADILLA", "SUENO_RETRO_EXTREMO") else None,
            )

            sdir = tmp_dir / sid
            sdir.mkdir(exist_ok=True)
            scene.render.filepath = str(sdir / "frame_")
            bpy.ops.render.render(animation=True)

            raw_mp4 = tmp_dir / f"{sid}_raw.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-framerate", "30",
                "-i", str(sdir / "frame_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw_mp4),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            estn.postprocesar_clip_estilo(raw_mp4, out_mp4, estilo=estilo, banner_label=label)
            raw_mp4.unlink(missing_ok=True)
            shutil.rmtree(sdir, ignore_errors=True)
            print(f"OK Estilo G: {out_mp4.name}")
            clips.append(out_mp4)

        prodl.cleanup_blender_orphans()

    if only_range is None:
        all_clips = [tmp_dir / f"{sid}.mp4" for sid, _, _ in ESTILOS_ORDEN_21]
        out_final = PROJ / "validacion_G_estilos_narrativos.mp4"
        prodl.stitch_episode(all_clips, out_final)
        print(f"OK! PRUEBA G LISTA: {out_final}")


if __name__ == "__main__":
    rng = None
    if "--range" in sys.argv:
        i0, i1 = sys.argv[sys.argv.index("--range") + 1].split(":")
        rng = (int(i0), int(i1))
    run_prueba_g(only_range=rng)
