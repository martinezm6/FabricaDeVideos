"""
Escenario reutilizable de calle de barrio CDMX (estilo low-poly + LookDev PBR vivo).
Incluye:
  - Cielo azul CDMX con nubes low-poly + cerros al fondo
  - Calle de asfalto con lineas viales, banqueta con guarnicion amarilla y charco reflejante
  - Casas coloridas de 2 pisos con ventanas, rejas, rotulo de tiendita y tinacos negros Rotoplas
  - Poste de luz con transformador, cables cruzados, tenis colgados y papel picado de colores
  - Vida en el fondo: Taxi CDMX rosa/blanco, paloma, perro callejero dormido, huacales y tambor
Renderiza vista previa rapida (--still): personajes/preview_calle_cdmx.png
"""

import math
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_fauna_barrio
import build_vehiculos_barrio
import lookdev_mx
import rig_vivo


def hide_recursive(obj):
    obj.hide_render = True
    obj.hide_viewport = True
    for c in list(obj.children):
        hide_recursive(c)


def build_cdmx_street():
    """Construye la calle completa de barrio CDMX detras de la banqueta principal (y=0)."""
    m_sw = build_lineup.make_mat("MX_SW_Conc", (0.68, 0.64, 0.58, 1.0), 0.90)
    m_asph = build_lineup.make_mat("MX_SW_Asph", (0.18, 0.19, 0.21, 1.0), 0.92)
    m_line = build_lineup.make_mat("MX_LineW", (0.94, 0.93, 0.88, 1.0), 0.80)
    m_curb = build_lineup.make_mat("MX_CB", (0.94, 0.76, 0.12, 1.0), 0.86)
    m_mango = build_lineup.make_mat("MX_WL_Mango", (0.95, 0.66, 0.18, 1.0), 0.88)
    m_rosa = build_lineup.make_mat("MX_WL_Rosa", (0.90, 0.20, 0.46, 1.0), 0.88)
    m_menta = build_lineup.make_mat("MX_WL_Menta", (0.24, 0.72, 0.58, 1.0), 0.88)
    m_anil = build_lineup.make_mat("MX_TR_Anil", (0.12, 0.36, 0.74, 1.0), 0.84)
    m_win = build_lineup.make_mat("MX_Win", (0.12, 0.20, 0.30, 1.0), 0.18)
    m_blk = build_lineup.make_mat("MX_Blk", (0.09, 0.09, 0.10, 1.0), 0.75)
    m_gray = build_lineup.make_mat("MX_Gray", (0.50, 0.52, 0.54, 1.0), 0.82)
    m_crate = build_lineup.make_mat("MX_Crate", (0.84, 0.14, 0.16, 1.0), 0.65)
    m_drum = build_lineup.make_mat("MX_Drum", (0.12, 0.44, 0.54, 1.0), 0.68)
    m_hill = build_lineup.make_mat("MX_Hill", (0.34, 0.48, 0.42, 1.0), 0.95)
    m_cloud = build_lineup.make_mat("MX_Cloud", (0.98, 0.98, 0.99, 1.0), 0.95)
    m_sign = build_lineup.make_mat("MX_Sign", (0.96, 0.92, 0.80, 1.0), 0.75)
    m_shoe = build_lineup.make_mat("MX_HangShoe", (0.94, 0.94, 0.92, 1.0), 0.75)

    # Piso: banqueta frontal (y=-2..2), calle de asfalto (y=2..9), banqueta enfrente (y=9..14)
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.name.lower().startswith("plane"):
            bpy.data.objects.remove(obj, do_unlink=True)

    build_lineup.add_bbox("banqueta_frente", (30.0, 4.0, 0.18), (0.0, 0.0, -0.09), m_sw, bevel_w=0.02)
    build_lineup.add_bbox("guarnicion_frente", (30.0, 0.28, 0.22), (0.0, 2.0, -0.05), m_curb, bevel_w=0.02)
    build_lineup.add_bbox("calle_asfalto", (36.0, 7.6, 0.10), (0.0, 5.8, -0.15), m_asph, bevel_w=0.0)
    # Lineas blancas punteadas de la calle
    for lx in (-6.0, -3.0, 0.0, 3.0, 6.0):
        build_lineup.add_bbox(f"linea_{lx}", (1.3, 0.14, 0.02), (lx, 5.8, -0.095), m_line, bevel_w=0.0)
    build_lineup.add_bbox("banqueta_atras", (30.0, 4.0, 0.18), (0.0, 11.4, -0.09), m_sw, bevel_w=0.02)
    build_lineup.add_bbox("guarnicion_atras", (30.0, 0.28, 0.22), (0.0, 9.5, -0.05), m_curb, bevel_w=0.02)

    # Casas CDMX detalladas de 2 pisos cruzando la calle (y=12.6):
    # cornisas, pretiles, balcones con herreria, ventanas con marco y reja, toldo, cortina metalica,
    # puertas, macetas de barro, varillas en azotea y tinacos Rotoplas sobre base.
    m_frame = build_lineup.make_mat("MX_Frame", (0.94, 0.93, 0.90, 1.0), 0.72)
    m_iron = build_lineup.make_mat("MX_Iron", (0.10, 0.11, 0.12, 1.0), 0.45, metallic=0.75)
    m_shutter = build_lineup.make_mat("MX_Shut", (0.68, 0.72, 0.76, 1.0), 0.55, metallic=0.45)
    m_door = build_lineup.make_mat("MX_Door", (0.36, 0.20, 0.12, 1.0), 0.75)
    m_awn_r = build_lineup.make_mat("MX_AwnR", (0.86, 0.14, 0.16, 1.0), 0.75)
    m_awn_g = build_lineup.make_mat("MX_AwnG", (0.10, 0.54, 0.28, 1.0), 0.75)
    m_pot = build_lineup.make_mat("MX_Pot", (0.72, 0.32, 0.18, 1.0), 0.85)
    m_plant = build_lineup.make_mat("MX_Plant", (0.16, 0.52, 0.22, 1.0), 0.80)

    houses = [
        ("casa_izq", (-4.8, 12.6, 2.6), (4.6, 3.0, 5.2), m_mango, m_awn_g, True),
        ("casa_centro", (0.2, 12.8, 2.9), (5.0, 3.0, 5.8), m_rosa, m_awn_r, False),
        ("casa_der", (5.2, 12.6, 2.4), (4.6, 3.0, 4.8), m_menta, m_awn_r, True),
    ]
    for hn, hloc, hsize, hmat, awn_mat, has_rebar in houses:
        hx, hy, hz = hloc
        hw, hd, hh = hsize
        fy = hy - hd * 0.5  # cara frontal de la casa

        # Cuerpo principal + zoclo + cornisa divisoria de piso + pretil en azotea
        build_lineup.add_bbox(hn, hsize, hloc, hmat, bevel_w=0.05)
        build_lineup.add_bbox(f"{hn}_zoclo", (hw + 0.06, hd + 0.06, 0.88), (hx, hy, 0.44), m_anil, bevel_w=0.02)
        build_lineup.add_bbox(f"{hn}_corn1", (hw + 0.22, hd + 0.24, 0.16), (hx, hy, 2.88), m_frame, bevel_w=0.02)
        build_lineup.add_bbox(f"{hn}_pretil", (hw + 0.18, hd + 0.18, 0.34), (hx, hy, hh + 0.15), m_frame, bevel_w=0.02)

        # Planta baja: cortina metalica / local + toldo rayado + puerta lateral
        build_lineup.add_bbox(f"{hn}_shut", (2.1, 0.10, 2.25), (hx - 0.75, fy - 0.03, 1.15), m_shutter, bevel_w=0.02)
        for sz in (0.45, 0.85, 1.25, 1.65, 2.05):
            build_lineup.add_bbox(f"{hn}_shl_{sz}", (2.06, 0.12, 0.03), (hx - 0.75, fy - 0.05, sz), m_gray, bevel_w=0.0)
        # Toldo inclinado con franjas
        for ai in range(5):
            ax = (hx - 1.55) + ai * 0.40
            build_lineup.add_bbox(f"{hn}_awn_{ai}", (0.40, 0.85, 0.08), (ax, fy - 0.42, 2.48),
                                  awn_mat if ai % 2 == 0 else m_frame, rot=(0.35, 0, 0), bevel_w=0.01)
        # Puerta de entrada con marco y escalon
        build_lineup.add_bbox(f"{hn}_dfr", (1.08, 0.12, 2.20), (hx + 1.25, fy - 0.02, 1.10), m_frame, bevel_w=0.02)
        build_lineup.add_bbox(f"{hn}_door", (0.92, 0.10, 2.08), (hx + 1.25, fy - 0.04, 1.06), m_door, bevel_w=0.02)
        build_lineup.add_bbox(f"{hn}_step", (1.20, 0.36, 0.14), (hx + 1.25, fy - 0.18, 0.07), m_gray, bevel_w=0.02)

        # Segundo piso: ventanas con marco blanco, vidrio, herreria + balcon con maceta
        for wx in (-1.15, 1.15):
            build_lineup.add_bbox(f"{hn}_wf_{wx}", (1.24, 0.12, 1.32), (hx + wx, fy - 0.02, 4.00), m_frame, bevel_w=0.02)
            build_lineup.add_bbox(f"{hn}_wg_{wx}", (1.04, 0.10, 1.12), (hx + wx, fy - 0.04, 4.00), m_win, bevel_w=0.01)
            build_lineup.add_bbox(f"{hn}_ws_{wx}", (1.36, 0.24, 0.09), (hx + wx, fy - 0.08, 3.34), m_frame, bevel_w=0.015)
            # Rejas verticales de herreria
            for bx in (-0.34, 0.0, 0.34):
                build_lineup.add_bbox(f"{hn}_wb_{wx}_{bx}", (0.035, 0.04, 1.12), (hx + wx + bx, fy - 0.10, 4.00), m_iron, bevel_w=0.0)

        # Balcon central con barandal de herreria y maceta de barro con planta
        build_lineup.add_bbox(f"{hn}_bal_f", (2.2, 0.62, 0.12), (hx, fy - 0.31, 3.00), m_frame, bevel_w=0.02)
        build_lineup.add_bbox(f"{hn}_bal_t", (2.2, 0.05, 0.05), (hx, fy - 0.58, 3.72), m_iron, bevel_w=0.01)
        for rx in (-1.0, -0.5, 0.0, 0.5, 1.0):
            build_lineup.add_bbox(f"{hn}_bal_r_{rx}", (0.04, 0.04, 0.72), (hx + rx, fy - 0.58, 3.36), m_iron, bevel_w=0.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.14, depth=0.22, location=(hx + 0.65, fy - 0.34, 3.17))
        bpy.context.object.data.materials.append(m_pot)
        build_lineup.add_ico(f"{hn}_pl", 0.20, (hx + 0.65, fy - 0.34, 3.38), m_plant, subdiv=1)

        # Tinaco negro Rotoplas sobre base de tabique + varillas opcionales (obra negra clasica CDMX)
        build_lineup.add_bbox(f"{hn}_tbase", (1.15, 1.15, 0.45), (hx + 1.0, hy - 0.25, hh + 0.45), m_gray, bevel_w=0.02)
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.52, depth=1.02, location=(hx + 1.0, hy - 0.25, hh + 1.18))
        bpy.context.object.data.materials.append(m_blk)
        if has_rebar:
            for rx in (-1.9, -1.75, 1.75, 1.9):
                build_lineup.add_bbox(f"{hn}_reb_{rx}", (0.04, 0.04, 0.78), (hx + rx, fy + 0.15, hh + 0.65), m_iron, bevel_w=0.0)

    # Rotulo de tiendita en la casa central con marco rojo
    build_lineup.add_bbox("rotulo_marco", (3.85, 0.12, 0.84), (0.2, 11.26, 3.15), m_awn_r, bevel_w=0.02)
    build_lineup.add_bbox("rotulo_tienda", (3.65, 0.14, 0.68), (0.2, 11.24, 3.15), m_sign, bevel_w=0.02)

    # Cerros del Valle de Mexico al fondo + nubes low-poly en el cielo
    build_lineup.add_ico("cerro_1", 11.0, (-8.0, 36.0, 1.5), m_hill, subdiv=2)
    build_lineup.add_ico("cerro_2", 14.0, (9.0, 40.0, 2.0), m_hill, subdiv=2)
    for ci, (cx, cy, cz, cr) in enumerate(((-4.5, 22.0, 10.5, 1.5), (0.5, 24.0, 11.8, 1.8), (4.8, 22.0, 10.2, 1.4))):
        build_lineup.add_ico(f"nube_{ci}a", cr, (cx, cy, cz), m_cloud, subdiv=1)
        build_lineup.add_ico(f"nube_{ci}b", cr * 0.78, (cx + cr * 0.9, cy, cz - 0.15), m_cloud, subdiv=1)

    # Poste de luz con transformador + cables + tenis colgados + papel picado
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.11, depth=6.4, location=(-2.6, 2.3, 3.2))
    bpy.context.object.data.materials.append(m_gray)
    build_lineup.add_bbox("poste_brazo", (1.6, 0.12, 0.12), (-2.6, 2.3, 5.7), m_gray, bevel_w=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.26, depth=0.65, location=(-2.6, 2.6, 4.7))
    bpy.context.object.data.materials.append(m_gray)

    build_lineup.add_bbox("cable_1", (14.0, 0.03, 0.03), (1.0, 2.5, 4.8), m_blk, bevel_w=0.0)
    build_lineup.add_bbox("cable_2", (14.0, 0.03, 0.03), (1.0, 2.7, 5.2), m_blk, bevel_w=0.0)
    build_lineup.add_bbox("tenis_c1", (0.16, 0.26, 0.12), (0.85, 2.5, 4.55), m_shoe, rot=(0.2, 0.3, 0.0), bevel_w=0.02)
    build_lineup.add_bbox("tenis_c2", (0.16, 0.26, 0.12), (1.05, 2.5, 4.46), m_shoe, rot=(-0.2, -0.25, 0.0), bevel_w=0.02)

    # Papel picado de colores cruzando la calle
    pp_cols = [
        build_lineup.make_mat("PP_1", (0.95, 0.16, 0.44, 1.0), 0.75),
        build_lineup.make_mat("PP_2", (0.10, 0.76, 0.68, 1.0), 0.75),
        build_lineup.make_mat("PP_3", (0.96, 0.78, 0.10, 1.0), 0.75),
        build_lineup.make_mat("PP_4", (0.58, 0.22, 0.86, 1.0), 0.75),
    ]
    build_lineup.add_bbox("cuerda_pp", (12.0, 0.025, 0.025), (0.0, 3.6, 4.15), m_blk, bevel_w=0.0)
    for i in range(9):
        build_lineup.add_bbox(f"pp_{i}", (0.48, 0.02, 0.40), (-3.2 + i * 0.80, 3.6, 3.92), pp_cols[i % 4], bevel_w=0.01)

    # Props en banqueta + vida en la calle: Taxi CDMX pasando, paloma y perro dormido
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.34, depth=0.86, location=(-1.9, 1.45, 0.43))
    bpy.context.object.data.materials.append(m_drum)
    build_lineup.add_bbox("huacal_f", (0.48, 0.34, 0.28), (1.75, 1.45, 0.14), m_crate, bevel_w=0.02)

    build_vehiculos_barrio.make_taxi_cdmx((1.35, 6.2, -0.08))
    bpy.data.objects["TaxiCDMX"].rotation_euler = (0.0, 0.0, math.pi * 0.5)

    build_fauna_barrio.make_paloma((1.25, 1.45, 0.0))
    build_fauna_barrio.make_perro_dormido((-1.35, 10.6, 0.0))

    # --- 10 DETALLES EXTRA PARA PLANTILLA MAESTRA CDMX ---
    m_jac = build_lineup.make_mat("MX_Jacaranda", (0.58, 0.28, 0.86, 1.0), 0.82)
    m_trunk = build_lineup.make_mat("MX_Trunk", (0.32, 0.22, 0.14, 1.0), 0.90)
    m_brick = build_lineup.make_mat("MX_Brick", (0.68, 0.26, 0.18, 1.0), 0.90)
    m_dish = build_lineup.make_mat("MX_Dish", (0.86, 0.88, 0.90, 1.0), 0.45, metallic=0.4)
    m_sign_g = build_lineup.make_mat("MX_SignG", (0.08, 0.48, 0.24, 1.0), 0.55)
    m_poster1 = build_lineup.make_mat("MX_Pst1", (0.98, 0.82, 0.10, 1.0), 0.72)
    m_poster2 = build_lineup.make_mat("MX_Pst2", (0.96, 0.18, 0.54, 1.0), 0.72)
    m_poster3 = build_lineup.make_mat("MX_Pst3", (0.12, 0.80, 0.88, 1.0), 0.72)
    m_agua = build_lineup.make_mat("MX_Agua", (0.24, 0.68, 0.96, 1.0), 0.22)
    m_orange = build_lineup.make_mat("MX_Org", (0.95, 0.40, 0.08, 1.0), 0.55)

    # 1. Arbol de jacaranda CDMX en macetero de concreto (banqueta de enfrente, izq)
    build_lineup.add_bbox("macetero_jac", (1.25, 1.25, 0.36), (-3.8, 10.2, 0.18), m_gray, bevel_w=0.03)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.16, depth=2.8, location=(-3.8, 10.2, 1.6))
    bpy.context.object.data.materials.append(m_trunk)
    for jx, jy, jz, jr in ((-3.8, 10.2, 3.6, 1.15), (-4.4, 10.0, 3.3, 0.85), (-3.1, 10.3, 3.4, 0.90)):
        build_lineup.add_ico(f"jac_{jx}_{jz}", jr, (jx, jy, jz), m_jac, subdiv=2)

    # 2. Coladera / alcantarilla metalica en el asfalto
    build_lineup.add_bbox("coladera", (0.72, 0.52, 0.03), (-0.95, 2.75, -0.095), m_iron, bevel_w=0.01)

    # 3. Bote naranja de basura colgado en el poste + posters de sonidero/lucha libre
    build_lineup.add_bbox("bote_poste", (0.34, 0.30, 0.52), (-2.38, 2.28, 1.25), m_orange, bevel_w=0.03)
    build_lineup.add_bbox("poster_p1", (0.24, 0.24, 0.38), (-2.6, 2.28, 1.95), m_poster1, bevel_w=0.01)
    build_lineup.add_bbox("poster_p2", (0.24, 0.24, 0.32), (-2.6, 2.28, 2.38), m_poster2, bevel_w=0.01)

    # 4. Letrero verde de calle CDMX + luminaria en el poste
    build_lineup.add_bbox("letrero_calle", (0.95, 0.06, 0.26), (-2.15, 2.25, 3.35), m_sign_g, bevel_w=0.015)
    build_lineup.add_bbox("luminaria", (0.58, 0.24, 0.14), (-1.75, 2.3, 5.65), m_dish, bevel_w=0.03)

    # 5. Puesto de esquina con sombrilla rayada + olla tamalera en banqueta de enfrente (der)
    build_lineup.add_bbox("mesa_puesto", (1.25, 0.72, 0.78), (3.45, 10.3, 0.39), m_anil, bevel_w=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.24, depth=0.44, location=(3.45, 10.3, 1.00))
    bpy.context.object.data.materials.append(m_dish)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=2.6, location=(3.45, 10.3, 1.3))
    bpy.context.object.data.materials.append(m_iron)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.25, radius2=0.10, depth=0.55, location=(3.45, 10.3, 2.65))
    bpy.context.object.data.materials.append(m_awn_r)

    # 6. Antena parabolica (Sky/Dish) + tendedero de ropa en azotea central
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.45, depth=0.10, location=(-1.2, 11.6, 6.2), rotation=(1.0, 0.3, 0.0))
    bpy.context.object.data.materials.append(m_dish)
    build_lineup.add_bbox("tendedero", (2.6, 0.02, 0.02), (-0.6, 11.5, 6.45), m_blk, bevel_w=0.0)
    for ci, (cx, cm) in enumerate(((-1.4, m_poster1), (-0.8, m_poster3), (-0.2, m_poster2))):
        build_lineup.add_bbox(f"ropa_{ci}", (0.38, 0.05, 0.48), (cx, 11.5, 6.18), cm, bevel_w=0.015)

    # 7. Letrero "NO ESTACIONARSE" (disco rojo en cortina derecha) + posters en fachada
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.22, depth=0.04, location=(4.45, 11.04, 1.85), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(m_awn_r)
    build_lineup.add_bbox("poster_f1", (0.42, 0.04, 0.56), (-1.9, 11.24, 1.65), m_poster3, bevel_w=0.01)
    build_lineup.add_bbox("poster_f2", (0.42, 0.04, 0.56), (-1.4, 11.24, 1.65), m_poster1, bevel_w=0.01)

    # 8. Garrafon de agua azul + cilindro de gas LP + barda de tabique rojo al extremo
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.18, depth=0.50, location=(1.85, 10.6, 0.25))
    bpy.context.object.data.materials.append(m_agua)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.20, depth=0.76, location=(2.35, 10.6, 0.38))
    bpy.context.object.data.materials.append(m_gray)
    build_lineup.add_bbox("barda_tabique", (3.2, 0.35, 2.4), (-8.6, 12.2, 1.2), m_brick, bevel_w=0.03)


def main():
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.parent is None and o.name not in {"ElBrian", "ElMike"}:
            hide_recursive(o)

    brian = rig_vivo.rig_vivo(bpy.data.objects["ElBrian"])
    mike = rig_vivo.rig_vivo(bpy.data.objects["ElMike"])

    build_cdmx_street()

    # LookDev PBR vivo + cielo azul claro natural arriba
    scene = bpy.context.scene
    for mat in bpy.data.materials:
        n = mat.name.lower()
        if "_sk" in n:
            lookdev_mx.upgrade_material_pbr(mat, "skin")
        elif "mx_wl" in n or "mx_tr" in n:
            lookdev_mx.upgrade_material_pbr(mat, "wall")
        elif "mx_sw" in n or "mx_cb" in n:
            lookdev_mx.upgrade_material_pbr(mat, "concrete")
        elif not any(k in n for k in ("bulb", "puddle", "eye", "pu", "wh", "gd", "pp_", "cloud", "win", "tx_", "hill")):
            lookdev_mx.upgrade_material_pbr(mat, "fabric")

    lookdev_mx.setup_mexican_lookdev(scene)
    # Cielo azul claro solo para el fondo visual (sin teñir personajes) usando Light Path -> Is Camera Ray!
    nt = scene.world.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    bg_lit = next(n for n in nt.nodes if n.type == "BACKGROUND")
    bg_sky = nt.nodes.new("ShaderNodeBackground")
    bg_sky.inputs["Color"].default_value = (0.32, 0.68, 0.98, 1.0)
    bg_sky.inputs["Strength"].default_value = 1.15
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
    nt.links.new(bg_lit.outputs["Background"], mix_s.inputs[1])
    nt.links.new(bg_sky.outputs["Background"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    # Oculta el foco de pared anterior y el ovalo de charco para banqueta limpia
    for nm_hide in ("MX_StreetBulb", "MX_Puddle"):
        if nm_hide in bpy.data.objects:
            hide_recursive(bpy.data.objects[nm_hide])

    rig_vivo.apply_living_frame(
        brian, 1, (0.62, 0.0, 0.0), -0.30, breath_t=0.5,
        head_rot=(0.04, 0.04, -0.25),
        arm_l=(-1.25, -0.15, 0.0), arm_r=(-0.9, 0.1, 0.0), brow_lift=0.04, talk_open=0.5
    )
    rig_vivo.apply_living_frame(
        mike, 1, (-0.62, 0.10, 0.0), 0.35, breath_t=1.2,
        head_rot=(0.02, 0.0, 0.25), arm_l=(-0.95, 0.1, 0.0), arm_r=(-0.25, 0.0, 0.0)
    )

    cam = scene.camera or bpy.data.objects.get("Camera")
    cam.location = mathutils.Vector((0.0, -5.0, 1.55))
    cam.rotation_euler = (mathutils.Vector((0.0, 1.2, 1.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 30
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 5.0
    cam.data.dof.aperture_fstop = 4.0

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.eevee.taa_render_samples = 18
    scene.render.image_settings.file_format = "PNG"
    out_png = HERE / "preview_calle_cdmx.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"OK! Preview calle CDMX guardado en {out_png}")


if __name__ == "__main__":
    main()
