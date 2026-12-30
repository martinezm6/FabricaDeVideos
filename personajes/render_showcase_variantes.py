"""
FASE 2 (Sección 23): Renderiza `showcase_variantes_ropa.mp4` (1920x1080 @ 30 fps, sin audio).
Muestra las variantes temporales de vestimenta y restauración exacta del diseño base + cabello bajo gorra
en Brian (todas las variantes), Ximena y Don Ricardo. Reanudable por bloque en `_tmp_show_var/`.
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

import estudio_showcase as est
import biblioteca_actuacion as act
import cabeza_accesorios as cab
import variantes_ropa as vropa
import escena_produccion as esc
import produccion_larga as prodl
import validar_camaras as vcam


def _overlay_label_mp4(in_mp4: Path, out_mp4: Path, title: str, subtitle: str):
    """Agrega identificación limpia en esquina inferior izquierda usando FFmpeg drawtext."""
    t_esc = title.replace(":", "\\:").replace("'", "")
    s_esc = subtitle.replace(":", "\\:").replace("'", "")
    vf = (
        "drawbox=x=44:y=926:w=740:h=108:color=black@0.68:t=fill,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{t_esc}':x=68:y=942:fontsize=34:fontcolor=#FFD633,"
        f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{s_esc}':x=68:y=986:fontsize=24:fontcolor=white"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(in_mp4),
        "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_showcase_variantes():
    tmp_dir = HERE / "_tmp_show_var"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # Secuencia oficial de variantes v2 (mangas, uniformes CDMX, jerseys por equipo Liga MX, pijama sin mochilas/bolsas y restauración!)
    segments = [
        ("01_brian_base",      "ElBrian",    None,               False, "El Brian — Vestimenta Base",          "Playera manga corta, shorts mezclilla, gorra y mariconera"),
        ("02_brian_sec_cdmx",  "ElBrian",    "uniforme_escolar", True,  "El Brian — Secundaria Diurna CDMX",   "Suéter verde botella cuello V, camisa blanca y pantalón gris"),
        ("03_brian_conalep",   "ElBrian",    "uniforme_conalep", True,  "El Brian — Uniforme CONALEP",         "Verde petróleo con franja blanca y pantalón gris oscuro"),
        ("04_brian_america",   "ElBrian",    "jersey",           False, "El Brian — Jersey Club América",      "Amarillo crema con V azul marino/roja y mangas a juego"),
        ("05_kevin_pumas",     "ElKevin",    "jersey",           False, "El Kevin — Jersey Pumas UNAM",        "Blanco universitario con emblema Puma dorado/azul"),
        ("06_lety_cruzazul",   "DonaLety",   "jersey",           False, "Doña Lety — Jersey Cruz Azul",        "Azul rey con vivos rojos y escudo Cruz Azul"),
        ("07_chayo_toluca",    "LaChayo",    "jersey",           False, "La Chayo — Jersey Toluca",            "Rojo escarlata con cuello y franjas blancas"),
        ("08_brian_pijama",    "ElBrian",    "pijama",           True,  "El Brian — Pijama (Sin Accesorios)",  "Manga larga + pantalón largo, sin mariconera, cadena ni gorra"),
        ("09_kevin_pijama",    "ElKevin",    "pijama",           True,  "El Kevin — Pijama (Sin Mochila)",     "Mochila y gorra ocultas automáticamente en pijama"),
        ("10_ximena_escolar",  "Ximena",     "uniforme_escolar", False, "Ximena — Uniforme Escolar CDMX",      "Suéter verde botella, falda gris, calcetas blancas y mochila"),
        ("11_ximena_pijama",   "Ximena",     "pijama",           False, "Ximena — Pijama (Sin Mochila)",       "Mochila oculta en pijama, pasadores amarillos conservados"),
        ("12_brian_restaurado","ElBrian",    "RESTAURAR",        False, "El Brian — Restauración Base",        "restaurar_ropa_base() -> mangas, gorra y mariconera intactas"),
    ]

    clips = []
    n_frames = 60  # 2.0 s por variante (giro suave + pose natural) = 24 s total

    for sid, cid, var_name, sin_gorra, title, sub in segments:
        out_mp4 = tmp_dir / f"{sid}.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 15000:
            print(f"  [RESUME] {out_mp4.name}")
            clips.append(out_mp4)
            continue

        scene, turntable = est.setup_neutral_studio(rx=1920, ry=1080, samples=12, with_turntable=True)
        rig = est.build_single_human(cid, loc=(0, 0, 0), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)

        # Aplicar variante temporal o restaurar base (primero aplica y restaura para probar restauración real!)
        if var_name == "RESTAURAR":
            vropa.aplicar_variante_ropa(rig["root"], "pijama", sin_gorra=True)
            vropa.restaurar_ropa_base(rig["root"])
        elif var_name is not None:
            vropa.aplicar_variante_ropa(rig["root"], var_name, sin_gorra=sin_gorra)

        bpy.context.view_layer.update()
        h = est.char_height(rig["root"])
        mid_z = h * 0.50
        dist = max(3.6, h * 2.15)

        cd = bpy.data.cameras.new("VarCam")
        cd.lens = 42.0
        cd.clip_start = 0.2
        cam = bpy.data.objects.new("VarCam", cd)
        bpy.context.collection.objects.link(cam)
        cam.location = (0.0, -dist, mid_z + 0.14)
        cam.rotation_euler = (mathutils.Vector((0.0, 0.0, mid_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam

        # Emparentar personaje a plataforma giratoria para giro limpio de 360° sin deslizamiento
        rig["root"].parent = turntable
        scene.frame_start = 1
        scene.frame_end = n_frames
        emo = "orgullo" if cid == "ElBrian" else "saludar_vecino"
        for f in range(1, n_frames + 1):
            t = (f - 1) / 30.0
            u = (f - 1) / max(1, n_frames - 1)
            turntable.rotation_euler = (0.0, 0.0, u * 2.0 * math.pi)
            turntable.keyframe_insert(data_path="rotation_euler", frame=f)
            act.apply_acting(
                rig, f, (0.0, 0.0, 0.0), 0.0,
                emocion=emo, breath_t=t, idle_intensity=0.45, auto_blink=True, mouth_override="X",
            )

        vcam.validar_camara_toma(scene, cam, frames=[1, 30, n_frames], subject_objs=[rig], shot_name=sid, strict=True)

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
        _overlay_label_mp4(raw_mp4, out_mp4, title, sub)
        raw_mp4.unlink(missing_ok=True)
        shutil.rmtree(sdir, ignore_errors=True)
        clips.append(out_mp4)

    out_final = PROJ / "showcase_variantes_ropa.mp4"
    prodl.stitch_episode(clips, out_final)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"OK! Video variantes listo: {out_final}")


if __name__ == "__main__":
    run_showcase_variantes()
