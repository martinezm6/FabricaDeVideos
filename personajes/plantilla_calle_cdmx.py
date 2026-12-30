"""
Plantilla realista de calle CDMX (9:16 preview):
  - 2 carriles completos (7.4 m de arroyo vehicular con línea punteada)
  - Banquetas ANGOSTAS (1.65 m de ancho con guarnición de 16 cm)
  - Un carro estacionado SUBIDO A LA BANQUETA de un lado (inclinado real, estorbando)
  - Poblada con los nuevos assets de mexicanidad (puesto de tacos, triciclo de tamales,
    altar callejero, apartador de cubeta, tope amarillo, coladera, pájaros en cables, etc.)
Salida: personajes/preview_calle_cdmx_realista.png
"""

import math
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_trafico_cdmx as traf
import build_ambiente_cdmx as amb
import build_mexicanidad_extra as mxe


def _mat(name, color, roughness=0.88):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def _box(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.eevee.taa_render_samples = 24
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.58, 0.72, 0.90, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85
    bpy.ops.object.light_add(type="SUN", location=(9, -12, 16))
    bpy.context.object.data.energy = 3.0
    bpy.context.object.data.color = (1.0, 0.90, 0.74)
    bpy.context.object.rotation_euler = (0.95, 0.14, -0.48)

    m_asph = _mat("Asph", (0.20, 0.20, 0.22, 1.0), 0.94)
    m_line = _mat("LineW", (0.90, 0.88, 0.82, 1.0), 0.85)
    m_side = _mat("Side", (0.64, 0.62, 0.58, 1.0), 0.90)
    m_curb = _mat("CurbY", (0.90, 0.74, 0.14, 1.0), 0.86)
    m_w1 = _mat("Wall1", (0.86, 0.56, 0.42, 1.0), 0.88)
    m_w2 = _mat("Wall2", (0.90, 0.78, 0.48, 1.0), 0.88)
    m_w3 = _mat("Wall3", (0.48, 0.68, 0.78, 1.0), 0.88)
    m_w4 = _mat("Wall4", (0.84, 0.44, 0.56, 1.0), 0.88)
    m_cab = _mat("CabK", (0.05, 0.05, 0.06, 1.0), 0.6)
    m_pole = _mat("PoleC", (0.58, 0.57, 0.54, 1.0), 0.90)

    # Arroyo vehicular: 2 CARRILES COMPLETOS (x de -3.7 a +3.7 = 7.4 m de ancho!)
    _box("calle_2carriles", (7.4, 42.0, 0.20), (0.0, 10.0, -0.10), m_asph)
    for dy in range(-4, 28, 4):
        _box(f"linea_{dy}", (0.14, 2.0, 0.02), (0.0, dy, 0.01), m_line)

    # Banquetas ANGOSTAS (1.65 m de ancho, 16 cm de altura) a ambos lados
    _box("banq_izq", (1.65, 42.0, 0.16), (-4.525, 10.0, 0.08), m_side)
    _box("guarn_izq", (0.16, 42.0, 0.17), (-3.78, 10.0, 0.085), m_curb)
    _box("banq_der", (1.65, 42.0, 0.16), (4.525, 10.0, 0.08), m_side)
    _box("guarn_der", (0.16, 42.0, 0.17), (3.78, 10.0, 0.085), m_curb)

    # Casas pegadas a la banqueta angosta
    for i, (cx, wy, h, mat) in enumerate([
        (-7.35, 2.0, 5.4, m_w1), (-7.35, 9.5, 6.2, m_w2), (-7.35, 17.5, 5.0, m_w3),
        (7.35, 2.5, 5.8, m_w3),  (7.35, 10.5, 5.2, m_w4), (7.35, 18.0, 6.0, m_w1),
    ]):
        _box(f"casa_{i}", (4.0, 7.2, h), (cx, wy, h * 0.5), mat)

    # Azoteas con tinacos, antena Dish, antena TV y tanque estacionario
    mxe.make_antena_dish("Dish1", (-6.2, 2.4, 5.4), rot_z=0.5)
    mxe.make_tanque_estacionario("Tanq1", (6.3, 10.5, 5.2), rot_z=0.2)
    mxe.make_antena_tv("AntTV1", (6.5, 2.8, 5.8))

    # CARRO ESTACIONADO SUBIDO A LA BANQUETA IZQUIERDA (inclinado real, estorbando!)
    chevy = traf.make_vehiculo("chevy_pop", "ChevyBanqueta", loc=(-3.42, 4.4, 0.075), rot_z=0.0, seed=12)
    chevy.rotation_euler = (0.0, -0.095, 0.0)  # ruedas izq arriba de la banqueta, der en el arroyo!
    mxe.make_rampa_cochera("Rampa1", (-3.85, 2.1, 0.0), rot_z=-math.pi * 0.5)

    # Tráfico circulando por el carril derecho y moto rebasando
    traf.make_vehiculo("versa", "VersaTraf", loc=(1.85, 10.8, 0.0), rot_z=math.pi, seed=44)
    traf.make_vehiculo("bocho", "BochoFondo", loc=(-1.75, 16.5, 0.0), rot_z=0.0, seed=7)
    traf.make_vehiculo("moto_italika", "MotoPaso", loc=(0.45, 5.8, 0.0), rot_z=math.pi, seed=9)

    # Tope amarillo, coladera, parche y apartador
    mxe.make_tope_amarillo("Tope1", (0.0, 12.8, 0.0), length=7.1)
    mxe.make_coladera_cdmx("Col1", (3.25, 3.2, 0.0))
    mxe.make_parche_asfalto("Parche1", (-0.8, 7.6, 0.0))
    mxe.make_apartador_cubeta("Cubeta1", (3.15, 7.4, 0.0))

    # Puesto de tacos, triciclo de tamales, altar callejero y silla en las banquetas angostas
    mxe.make_puesto_tacos("Tacos1", (4.55, 8.2, 0.16), rot_z=-math.pi * 0.5)
    mxe.make_triciclo_tamales("Tamales1", (-4.4, 9.6, 0.16), rot_z=0.2)
    mxe.make_altar_callejero("Altar1", (-4.85, 13.8, 0.16), rot_z=math.pi * 0.5)
    mxe.make_silla_plastico_blanca("Silla1", (4.65, 2.8, 0.16), rot_z=-1.2)
    mxe.make_medidor_cfe("Med1", (-5.15, 1.2, 0.16), rot_z=math.pi * 0.5)

    # Postes, cables cruzando la calle, pájaros posados y papel picado
    _box("poste_L", (0.20, 0.20, 6.2), (-3.95, 7.0, 3.1), m_pole)
    _box("poste_R", (0.20, 0.20, 6.2), (3.95, 7.0, 3.1), m_pole)
    _box("cable_cruz", (8.1, 0.035, 0.035), (0.0, 7.0, 5.45), m_cab)
    amb.poblar_pajaros_cables(y=7.0, z=5.45, x_min=-3.2, x_max=3.2, count=8, seed=21)
    amb.make_papel_picado("PapelCalle", loc=(0.0, 12.2, 4.9), span=8.2, seed=9)
    mxe.make_cablebus_cabina("CablebusFondo", loc=(1.2, 24.0, 8.5), rot_z=0.4)

    bpy.ops.object.camera_add(location=(0.3, -4.6, 1.95))
    cam = bpy.context.object
    scene.camera = cam
    cam.rotation_euler = (mathutils.Vector((-0.2, 9.5, 1.85)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 24

    out_img = HERE / "preview_calle_cdmx_realista.png"
    scene.render.filepath = str(out_img)
    bpy.ops.render.render(write_still=True)
    print(f"OK! Vista de calle realista CDMX guardada en: {out_img}")


if __name__ == "__main__":
    main()
