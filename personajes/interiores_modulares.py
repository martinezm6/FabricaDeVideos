"""
Interiores modulares en estilo low-poly/mid-poly CDMX (compatibles con encuadres 9:16).
Cada interior se construye en su propia Collection ('INT_*') con paredes frontal y laterales
ocultables (cutaway) para colocar cámaras verticales sin estorbos.

Los 10 interiores prioritarios:
  1. interior_tortilleria            (Tortillería La Espiga — Don Toño)
  2. interior_casa_brian_sala_cocina (Casa Ramírez López #205)
  3. interior_la_guadalupana         (Abarrotes Doña Lety #204)
  4. interior_salon_clases           (Escuela Primaria Rosario Castellanos)
  5. interior_habitacion_brian
  6. interior_habitacion_ximena
  7. interior_casa_kevin
  8. interior_papeleria              (Papelería El Estudiante — Sra. Patricia)
  9. interior_estetica_karen
 10. interior_taller_bicicletas      (Taller El Rayo — Tío Rafa)
"""

import math
import bpy
import bmesh


def _mat(name, col, rough=0.82, met=0.0, em=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = met
    if em > 0 and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = em
    return m


def _col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _box(col_obj, name, size, loc, mat, rot=(0, 0, 0), bw=0.02, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    col_obj.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _cyl(col_obj, name, r1, r2, h, loc, mat, rot=(0, 0, 0), segs=12, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    col_obj.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _build_room_shell(col_obj, root, w, d, h, wall_col, floor_col, hide_front=True):
    m_w = _mat(f"{root.name}_Wall", wall_col, 0.88)
    m_f = _mat(f"{root.name}_Floor", floor_col, 0.84)
    m_c = _mat(f"{root.name}_Ceil", (0.92, 0.90, 0.86, 1.0), 0.92)
    m_trim = _mat(f"{root.name}_Trim", (0.86, 0.82, 0.74, 1.0), 0.85)
    _box(col_obj, f"{root.name}_floor", (w, d, 0.14), (0, 0, -0.07), m_f, bw=0.0, parent=root)
    _box(col_obj, f"{root.name}_ceil",  (w, d, 0.14), (0, 0, h + 0.07), m_c, bw=0.0, parent=root)
    _box(col_obj, f"{root.name}_wBack", (w, 0.18, h), (0, d * 0.5, h * 0.5), m_w, bw=0.0, parent=root)
    _box(col_obj, f"{root.name}_wLeft", (0.18, d, h), (-w * 0.5, 0, h * 0.5), m_w, bw=0.0, parent=root)
    _box(col_obj, f"{root.name}_wRight",(0.18, d, h), (w * 0.5, 0, h * 0.5), m_w, bw=0.0, parent=root)
    _box(col_obj, f"{root.name}_zoclo", (w - 0.1, 0.22, 0.18), (0, d * 0.5 - 0.06, 0.09), m_trim, bw=0.0, parent=root)
    w_front = _box(col_obj, f"{root.name}_wFront", (w, 0.18, h), (0, -d * 0.5, h * 0.5), m_w, bw=0.0, parent=root)
    if hide_front:
        w_front.hide_viewport = True
        w_front.hide_render = True
    # Foco cálido interior colgante
    m_bulb = _mat(f"{root.name}_Bulb", (1.0, 0.92, 0.72, 1.0), 0.15, em=5.0)
    _cyl(col_obj, f"{root.name}_cord", 0.015, 0.015, 0.55, (0, 0, h - 0.28), _mat("INT_Blk", (0.08, 0.08, 0.09, 1.0)), segs=6, parent=root)
    _cyl(col_obj, f"{root.name}_bulb", 0.10, 0.07, 0.14, (0, 0, h - 0.60), m_bulb, segs=10, parent=root)
    bpy.ops.object.light_add(type="AREA", location=(root.location.x, root.location.y - 0.8, root.location.z + h - 0.65))
    lt = bpy.context.object
    lt.name = f"{root.name}_KeyLight"
    lt.data.energy = 165.0
    lt.data.color = (1.0, 0.90, 0.74)
    lt.data.size = 2.6
    lt.rotation_euler = (0.35, 0.0, 0.0)
    return lt


def build_interior(tipo="interior_tortilleria", origin=(200.0, 0.0, 0.0)):
    """Construye cualquiera de los 10 interiores modulares en un origen aislado (sin estorbar la colonia)."""
    c = _col(f"INT_{tipo}")
    root = bpy.data.objects.new(f"Root_{tipo}", None)
    c.objects.link(root)
    root.location = origin

    m_steel = _mat("INT_Steel", (0.74, 0.76, 0.78, 1.0), 0.26, 0.85)
    m_wood  = _mat("INT_Wood",  (0.56, 0.34, 0.18, 1.0), 0.78)
    m_tile  = _mat("INT_TileB", (0.20, 0.52, 0.72, 1.0), 0.38)
    m_pap   = _mat("INT_Papel", (0.82, 0.66, 0.44, 1.0), 0.88)
    m_tort  = _mat("INT_Tort",  (0.95, 0.86, 0.64, 1.0), 0.85)
    m_red   = _mat("INT_Red",   (0.84, 0.16, 0.16, 1.0), 0.55)
    m_grn   = _mat("INT_Grn",   (0.16, 0.48, 0.28, 1.0), 0.80)
    m_wht   = _mat("INT_Wht",   (0.93, 0.92, 0.88, 1.0), 0.48)
    m_yel   = _mat("INT_Yel",   (0.96, 0.78, 0.14, 1.0), 0.62)

    if tipo == "interior_tortilleria":
        _build_room_shell(c, root, 6.8, 6.2, 3.6, (0.94, 0.88, 0.72, 1.0), (0.64, 0.58, 0.52, 1.0))
        # Franja de azulejo azul en pared trasera + letrero "TORTILLERIA LA ESPIGA"
        _box(c, "tort_azulejo", (6.5, 0.08, 1.45), (0, 2.98, 0.82), m_tile, bw=0.0, parent=root)
        _box(c, "tort_letrero", (3.6, 0.08, 0.62), (0, 2.95, 2.65), m_yel, bw=0.02, parent=root)
        _box(c, "tort_let_bar", (2.8, 0.10, 0.16), (0, 2.94, 2.68), m_red, bw=0.01, parent=root)
        # Mostrador de azulejo y acero + báscula + pilas de papel estraza y tortillas calientes
        _box(c, "tort_counter", (4.4, 0.95, 0.98), (0.2, 0.45, 0.49), m_tile, bw=0.03, parent=root)
        _box(c, "tort_top",     (4.5, 1.05, 0.08), (0.2, 0.45, 1.02), m_steel, bw=0.02, parent=root)
        _box(c, "tort_scale",   (0.42, 0.36, 0.18), (-0.95, 0.42, 1.15), m_wht, bw=0.02, parent=root)
        _box(c, "tort_sc_pan",  (0.36, 0.32, 0.04), (-0.95, 0.42, 1.28), m_steel, bw=0.01, parent=root)
        _box(c, "tort_paper",   (0.56, 0.42, 0.16), (0.45, 0.42, 1.14), m_pap, bw=0.015, parent=root)
        _cyl(c, "tort_stack",   0.18, 0.18, 0.24, (1.15, 0.42, 1.18), m_tort, segs=12, parent=root)
        # Máquina tortilladora de acero inoxidable atrás
        _box(c, "tort_maq_b",   (2.6, 1.05, 1.28), (1.3, 2.15, 0.64), m_steel, bw=0.04, parent=root)
        _box(c, "tort_maq_t",   (0.85, 0.85, 0.72), (0.55, 2.15, 1.56), m_steel, bw=0.04, parent=root)
        _cyl(c, "tort_chim",    0.16, 0.16, 1.55, (1.85, 2.15, 2.05), m_steel, segs=10, parent=root)
        _cyl(c, "tort_masa",    0.34, 0.30, 0.56, (-2.1, 1.85, 0.28), m_wht, segs=12, parent=root)

    elif tipo == "interior_casa_brian_sala_cocina":
        _build_room_shell(c, root, 7.6, 6.6, 3.4, (0.92, 0.76, 0.58, 1.0), (0.68, 0.54, 0.44, 1.0))
        _box(c, "br_sofa",   (2.4, 0.92, 0.84), (-1.9, 2.2, 0.42), _mat("INT_Sofa", (0.68, 0.24, 0.18, 1.0)), bw=0.06, parent=root)
        _box(c, "br_mesa",   (1.8, 1.15, 0.80), (1.4, 1.6, 0.40), m_wood, bw=0.03, parent=root)
        _box(c, "br_mantel", (1.86, 1.20, 0.04), (1.4, 1.6, 0.82), m_red, bw=0.01, parent=root)
        _box(c, "br_refri",  (0.88, 0.86, 1.95), (3.0, 2.5, 0.98), m_wht, bw=0.04, parent=root)
        _box(c, "br_estufa", (0.88, 0.78, 0.95), (1.9, 2.6, 0.48), m_steel, bw=0.03, parent=root)

    elif tipo == "interior_la_guadalupana":
        _build_room_shell(c, root, 6.8, 6.0, 3.5, (0.94, 0.80, 0.84, 1.0), (0.64, 0.60, 0.56, 1.0))
        # Puerta batiente de entrada (en pared izquierda frontal) con pivote en bisagra para animar entrada/salida
        m_door = _mat("INT_GuadDoor", (0.20, 0.46, 0.34, 1.0), 0.72)
        m_knob = _mat("INT_Knob", (0.90, 0.74, 0.22, 1.0), 0.35, 0.80)
        _box(c, "guad_dframeL", (0.12, 0.22, 2.35), (-2.68, -2.85, 1.18), m_wood, bw=0.015, parent=root)
        _box(c, "guad_dframeR", (0.12, 0.22, 2.35), (-1.42, -2.85, 1.18), m_wood, bw=0.015, parent=root)
        _box(c, "guad_dframeT", (1.38, 0.22, 0.14), (-2.05, -2.85, 2.38), m_wood, bw=0.015, parent=root)
        dpiv = bpy.data.objects.new("guad_door_pivot", None)
        c.objects.link(dpiv)
        dpiv.parent = root
        dpiv.location = (-2.60, -2.85, 0.0)
        dpiv.rotation_euler = (0.0, 0.0, math.radians(78.0))  # abierta hacia adentro sin bloquear paso
        _box(c, "guad_door", (1.12, 0.08, 2.28), (0.56, 0.0, 1.14), m_door, bw=0.015, parent=dpiv)
        _box(c, "guad_dwin", (0.76, 0.10, 0.86), (0.56, 0.0, 1.62), _mat("INT_DGlass", (0.68, 0.82, 0.90, 1.0), 0.25), bw=0.01, parent=dpiv)
        _cyl(c, "guad_knob", 0.04, 0.04, 0.12, (0.98, 0.0, 1.05), m_knob, rot=(math.pi * 0.5, 0, 0), segs=8, parent=dpiv)

        # Mostrador de madera con frente azul-turquesa típico de abarrotes + libreta de fiado + vitroleros
        _box(c, "guad_cnt",  (3.8, 0.82, 0.98), (0.0, 0.60, 0.49), m_wood, bw=0.03, parent=root)
        _box(c, "guad_top",  (3.9, 0.88, 0.06), (0.0, 0.60, 1.00), _mat("INT_GuadTop", (0.88, 0.82, 0.72, 1.0), 0.62), bw=0.015, parent=root)
        _box(c, "guad_libr", (0.34, 0.42, 0.05), (-0.80, 0.55, 1.06), m_yel, bw=0.008, parent=root)
        # Refrigerador rojo de refrescos con puerta de cristal + estante trasero lleno de productos coloridos
        _box(c, "guad_refr", (1.15, 0.85, 2.15), (-2.35, 2.25, 1.08), m_red, bw=0.04, parent=root)
        _box(c, "guad_refg", (0.92, 0.06, 1.48), (-2.35, 1.81, 1.24), _mat("INT_RefGl", (0.38, 0.54, 0.64, 1.0), 0.22), bw=0.01, parent=root)
        _box(c, "guad_est",  (3.6, 0.45, 2.25), (0.90, 2.65, 1.12), m_wood, bw=0.02, parent=root)
        # Cajas/latas/botanas de colores en el estante (dan profundidad y sabor CDMX real!)
        shelf_mats = [m_red, m_yel, m_tile, m_grn, m_wht]
        for rz in (0.72, 1.28, 1.84):
            for idx, px in enumerate((-0.45, 0.05, 0.55, 1.05, 1.55, 2.05)):
                _box(c, f"guad_pr_{rz:.1f}_{idx}", (0.32, 0.26, 0.34), (px, 2.46, rz), shelf_mats[(idx + int(rz * 3)) % len(shelf_mats)], bw=0.015, parent=root)
        for i, vx in enumerate((0.15, 0.72, 1.28)):
            _cyl(c, f"guad_vit{i}", 0.14, 0.14, 0.34, (vx, 0.62, 1.20), m_wht, segs=10, parent=root)
            _cyl(c, f"guad_cap{i}", 0.15, 0.15, 0.06, (vx, 0.62, 1.39), m_red if i % 2 == 0 else m_yel, segs=10, parent=root)
        # Letrero cálido interior arriba del estante
        _box(c, "guad_let", (3.2, 0.06, 0.48), (0.90, 2.86, 2.72), m_yel, bw=0.02, parent=root)
        _box(c, "guad_let2",(2.5, 0.08, 0.14), (0.90, 2.84, 2.72), m_red, bw=0.01, parent=root)
        # Pared frontal parcial con vano real de puerta (para que no se vea vacío al encuadrar la entrada)
        m_wall_g = _mat("Root_interior_la_guadalupana_Wall", (0.94, 0.80, 0.84, 1.0), 0.88)
        _box(c, "guad_wf_L", (0.72, 0.18, 3.50), (-3.04, -2.92, 1.75), m_wall_g, bw=0.0, parent=root)
        _box(c, "guad_wf_T", (1.42, 0.18, 1.10), (-2.05, -2.92, 2.95), m_wall_g, bw=0.0, parent=root)
        # Luz de relleno suave hacia el mostrador para lectura clara sin lavar los tonos cálidos
        bpy.ops.object.light_add(type="AREA", location=(root.location.x - 0.5, root.location.y - 2.1, root.location.z + 2.3))
        lf = bpy.context.object
        lf.name = "Root_interior_la_guadalupana_Fill"
        lf.data.energy = 52.0
        lf.data.color = (1.0, 0.92, 0.80)
        lf.data.size = 2.4
        lf.rotation_euler = (math.radians(65.0), 0.0, 0.0)

    elif tipo == "interior_salon_clases":
        # Escuela Primaria Rosario Castellanos
        _build_room_shell(c, root, 8.2, 7.6, 3.6, (0.92, 0.90, 0.82, 1.0), (0.64, 0.62, 0.58, 1.0))
        _box(c, "esc_piz",   (4.4, 0.08, 1.55), (0.0, 3.65, 1.85), m_grn, bw=0.02, parent=root)
        _box(c, "esc_piz_f", (4.55, 0.10, 0.10), (0.0, 3.64, 1.05), m_wood, bw=0.01, parent=root)
        _box(c, "esc_deskT", (1.6, 0.80, 0.82), (-1.9, 2.3, 0.41), m_wood, bw=0.02, parent=root)
        for r in range(2):
            for k in range(3):
                dx, dy = -2.2 + k * 2.2, 0.2 - r * 1.8
                _box(c, f"esc_pup_{r}_{k}", (1.15, 0.62, 0.72), (dx, dy, 0.36), m_wood, bw=0.02, parent=root)
                _box(c, f"esc_bk_{r}_{k}",  (0.32, 0.24, 0.05), (dx - 0.1, dy, 0.75), m_yel if k % 2 == 0 else m_red, bw=0.008, parent=root)

    else:
        # Resto de interiores modulares (habitaciones, casa Kevin, papelería, estética, taller bicis)
        pal_map = {
            "interior_habitacion_brian":  ((0.76, 0.84, 0.92, 1.0), m_red),
            "interior_habitacion_ximena": ((0.94, 0.82, 0.88, 1.0), m_yel),
            "interior_casa_kevin":        ((0.88, 0.82, 0.70, 1.0), m_wood),
            "interior_papeleria":         ((0.96, 0.88, 0.74, 1.0), m_tile),
            "interior_estetica_karen":    ((0.94, 0.78, 0.86, 1.0), m_wht),
            "interior_taller_bicicletas": ((0.76, 0.76, 0.74, 1.0), m_steel),
        }
        wcol, accent = pal_map.get(tipo, ((0.90, 0.86, 0.78, 1.0), m_wood))
        _build_room_shell(c, root, 6.2, 5.8, 3.4, wcol, (0.60, 0.56, 0.52, 1.0))
        _box(c, f"{tipo}_main", (2.4, 1.1, 0.84), (0.0, 1.6, 0.42), accent, bw=0.04, parent=root)
        _box(c, f"{tipo}_side", (1.2, 0.7, 1.55), (-2.1, 2.2, 0.78), m_wood, bw=0.03, parent=root)

    return root, c
