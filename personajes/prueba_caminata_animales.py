"""
Prueba rápida (3 s, 1080x1920 @ 30fps) del rig cuadrúpedo rig_animal.py:
Muestra a Tyson (pitbull), La Princesa (chihuahua), El Solovino (perro callejero),
El Micho (gato) y la Rata de Barrio caminando en diagonal con las 4 patas articuladas
(sin rebotar).
Salida: personajes/prueba_caminata_animales.mp4
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
TMP = HERE / "_tmp_animales_walk"
OUT_MP4 = HERE / "prueba_caminata_animales.mp4"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_nuevos_5
import build_perros_y_gatos
import build_extras_bichos
import rig_animal


def make_mat(name, col, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    return m


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 16
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.76, 0.80, 0.86, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    bpy.context.object.data.materials.append(make_mat("Banqueta", (0.62, 0.60, 0.56, 1.0), 0.90))
    bpy.ops.object.light_add(type="SUN", location=(5, -6, 8))
    bpy.context.object.data.energy = 2.6
    bpy.context.object.rotation_euler = (0.95, 0.12, -0.45)

    # Crear los 5 tipos de animales en carriles paralelos
    tyson = build_nuevos_5.make_pitbull("Tyson_Pitbull", (0, 0, 0))
    princesa = build_nuevos_5.make_chihuahua("Princesa_Chihuahua", (0, 0, 0))
    pm = build_perros_y_gatos.make_mat
    m_ey, m_ns = pm("Ey", (0.05, 0.05, 0.06, 1)), pm("Ns", (0.08, 0.07, 0.07, 1))
    build_perros_y_gatos.make_perro("Perro_Solovino", (0, 0, 0), (0.34, 0.72, 0.32), 0.38,
                                    pm("PS_F", (0.68, 0.50, 0.26, 1)), pm("PS_A", (0.86, 0.76, 0.58, 1)), m_ns, m_ey)
    build_perros_y_gatos.make_gato("ElMicho", (0, 0, 0), pm("MC_B", (0.76, 0.46, 0.16, 1)),
                                   pm("MC_P", (0.42, 0.22, 0.08, 1)), pm("MC_W", (0.94, 0.92, 0.88, 1)), m_ey, m_ns)
    rata = build_extras_bichos.make_rata(loc=(0, 0, 0))

    rigs = [
        ("Tyson",    rig_animal.rig_animal(tyson),                             -1.15, 1.30,  7.0, 0.48, 0.014, 0.32),
        ("Solovino", rig_animal.rig_animal(bpy.data.objects["Perro_Solovino"]), 0.00, 1.45,  8.5, 0.50, 0.013, 0.42),
        ("ElMicho",  rig_animal.rig_animal(bpy.data.objects["ElMicho"]),        0.95, 1.15,  7.2, 0.42, 0.009, 0.34),
        ("Princesa", rig_animal.rig_animal(princesa),                           1.80, 1.65, 12.5, 0.58, 0.009, 0.45),
        ("Rata",     rig_animal.rig_animal(rata),                               2.55, 2.05, 17.5, 0.62, 0.006, 0.45),
    ]

    TOTAL = 90  # 3.0 segundos @ 30 fps
    scene.frame_start = 1
    scene.frame_end = TOTAL
    for f in range(1, TOTAL + 1):
        t = (f - 1) / 30.0
        for _, rg, ly, spd, freq, stride, bob, wag in rigs:
            x = -2.2 + spd * t
            rig_animal.apply_animal_walk(
                rg, f, (x, ly, 0.0), yaw=math.pi * 0.5,
                walk_phase=t * freq, walking=True,
                stride=stride, body_bob=bob, tail_wag=wag,
            )

    bpy.ops.object.camera_add(location=(0.2, -5.8, 1.65))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((0.2, 0.6, 0.42)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28

    if TMP.exists():
        shutil.rmtree(TMP, ignore_errors=True)
    TMP.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(TMP / "frame_")
    bpy.ops.render.render(animation=True)

    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(TMP / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        str(OUT_MP4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"OK! Prueba de caminata animal guardada en: {OUT_MP4}")


if __name__ == "__main__":
    main()
