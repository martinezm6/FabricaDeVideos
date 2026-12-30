"""
Render rápido de validación visual de:
  1. validacion_jerseys_equipos.png   -> Brian (América), Kevin (Pumas), Doña Lety (Cruz Azul),
                                         El Güero (Santos), El Mike (Chivas), La Chayo (Toluca)
  2. validacion_uniformes_y_pijama.png -> Brian (Secundaria Diurna CDMX), Chayo (Secundaria falda gris),
                                          Yuli (CONALEP), Brian (Pijama), Kevin (Pijama), Ximena (Pijama)
"""

import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import estudio_showcase as est
import variantes_ropa as vropa
import biblioteca_actuacion as act
import escena_produccion as esc


def _render_lineup(items, out_path: Path, title: str):
    scene, _ = est.setup_neutral_studio(rx=1920, ry=1080, samples=16, with_turntable=False, backdrop_scale=1.6)
    sp = 1.65
    n = len(items)
    for i, (cid, var_name, sin_gorra) in enumerate(items):
        x = (i - (n - 1) * 0.5) * sp
        rg = est.build_single_human(cid, loc=(x, 0.0, 0.0), do_rig=True)
        if var_name is not None:
            vropa.aplicar_variante_ropa(rg["root"], var_name, sin_gorra=sin_gorra)
        # Ligeramente animados (codo/postura natural) para validar que las mangas doblen sin romperse!
        emo = "orgullo" if i % 2 == 0 else "saludar_vecino"
        act.apply_acting(rg, 1, (x, 0.0, 0.0), 0.0, emocion=emo, breath_t=0.4, idle_intensity=0.35, auto_blink=False, mouth_override="X")

    esc.auditar_materiales_y_grafitis(scene)
    bpy.context.view_layer.update()

    cd = bpy.data.cameras.new("ChkCam")
    cd.lens = 38.0
    cd.clip_start = 0.2
    cam = bpy.data.objects.new("ChkCam", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (0.0, -11.5, 1.65)
    cam.rotation_euler = (mathutils.Vector((0.0, 0.0, 1.28)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"OK {title}: {out_path}")


if __name__ == "__main__":
    _render_lineup(
        [
            ("ElBrian",  "jersey", False),
            ("ElKevin",  "jersey", False),
            ("DonaLety", "jersey", False),
            ("ElGuero",  None,     False),  # base ya es Santos Laguna con mangas
            ("ElMike",   None,     False),  # base ya es Chivas con mangas
            ("LaChayo",  "jersey", False),
        ],
        PROJ / "lineup_jerseys_equipos.png",
        "Jerseys Liga MX",
    )
    _render_lineup(
        [
            ("ElBrian",  "uniforme_escolar", True),
            ("LaChayo",  "uniforme_escolar", True),
            ("LaYuli",   "uniforme_conalep", True),
            ("ElBrian",  "pijama",           True),
        ][:3] + [
            ("ElKevin",  "pijama",           True),
            ("Ximena",   "pijama",           True),
            ("ElMike",   "pijama",           True),
        ],
        PROJ / "lineup_uniformes_cdmx_pijama.png",
        "Uniformes CDMX y Pijama",
    )
