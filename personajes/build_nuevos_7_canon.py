"""
Construye los 7 personajes nuevos del canon expandido de "El Brian"
con el MISMO lenguaje geométrico low-poly/mid-poly facetado, biselado y proporciones
de build_lineup.py y build_nuevos_5.py (100% compatibles con rig_vivo.py v2):
  1. DonRicardo     (40, papá de Brian, escala 1.14)
  2. Ximena         (7, hermana de Brian, escala 0.69)
  3. DonTono        (46, dueño Tortillería La Espiga, escala 1.11)
  4. DonaMeche      (64, vecina observadora, escala 0.96)
  5. MaestraVero    (32, maestra Primaria Rosario Castellanos, escala 1.07)
  6. TioRafa        (34, tío de Kevin, Taller de bicis El Rayo, escala 1.13)
  7. SenoraPatricia (42, dueña Papelería El Estudiante, escala 1.04)
"""

import sys
from pathlib import Path
import bpy
import bmesh

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_nuevos_5 as bn5


def _mat(name, col, rough=0.84, met=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = met
    return m


def _bm_box(name, size, loc, mat, rot=(0, 0, 0), bw=0.02, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.35), segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _add_apron(root, nm, col):
    m_ap = _mat(f"{nm}_apron", col, 0.88)
    _bm_box(f"{nm}_apr_f", (0.58, 0.08, 0.78), (0, -0.22, 1.24), m_ap, bw=0.02, parent=root)
    _bm_box(f"{nm}_apr_s", (0.68, 0.44, 0.06), (0, 0.0, 1.12), m_ap, bw=0.015, parent=root)


def make_don_ricardo(loc=(0, 0, 0)):
    """Don Ricardo (40, papá de Brian): chofer, camisa azul claro con botones y mangas remangadas, pantalón gris largo."""
    r = bn5.make_person(
        "DonRicardo", loc, 1.14, 1.04,
        skin_col=(0.54, 0.35, 0.22, 1.0),
        hair_col=(0.11, 0.09, 0.08, 1.0),
        shirt_col=(0.48, 0.72, 0.90, 1.0),
        pants_col=(0.24, 0.25, 0.28, 1.0),
        shoe_col=(0.08, 0.08, 0.09, 1.0),
        mustache=True,
        sleeve_style="rolled", pants_style="long", torso_detail="collar_buttons",
        cuff_col=(0.36, 0.60, 0.82, 1.0),
    )
    # Llavero metálico del transporte en la cintura
    _bm_box("DonRicardo_keys", (0.08, 0.08, 0.14), (0.35, -0.10, 0.98), _mat("DR_Key", (0.88, 0.76, 0.20, 1.0), 0.25, 0.85), parent=r)
    return r


def make_ximena(loc=(0, 0, 0)):
    """Ximena (7, hermana de Brian): escala 0.69, blusa turquesa manga corta abombada, shorts mezclilla y mochila."""
    r = bn5.make_person(
        "Ximena", loc, 0.69, 0.98,
        skin_col=(0.56, 0.36, 0.23, 1.0),
        hair_col=(0.10, 0.08, 0.08, 1.0),
        shirt_col=(0.18, 0.76, 0.74, 1.0),
        pants_col=(0.28, 0.44, 0.68, 1.0),
        shoe_col=(0.94, 0.56, 0.72, 1.0),
        bun=True,
        sleeve_style="puff", pants_style="shorts", torso_detail="crew_neck",
    )
    # Accesorios amarillos en el cabello (moñitos/pasadores bien visibles sobre las sienes) + mochilita de dibujos
    m_y = _mat("XIM_Yel", (0.98, 0.82, 0.14, 1.0), 0.55)
    _bm_box("Ximena_hl_clipL", (0.14, 0.12, 0.10), (-0.39, -0.10, 2.46), m_y, parent=r)
    _bm_box("Ximena_hl_clipR", (0.14, 0.12, 0.10), ( 0.39, -0.10, 2.46), m_y, parent=r)
    _bm_box("Ximena_pack", (0.44, 0.18, 0.44), (0, 0.27, 1.48), _mat("XIM_Pk", (0.96, 0.42, 0.58, 1.0)), bw=0.04, parent=r)
    return r


def make_don_tono(loc=(0, 0, 0)):
    """Don Toño (46, Tortillería La Espiga): canas sutiles, bigote, playera blanca manga corta, pantalón largo, mandil beige."""
    r = bn5.make_person(
        "DonTono", loc, 1.11, 1.08,
        skin_col=(0.62, 0.42, 0.28, 1.0),
        hair_col=(0.30, 0.29, 0.28, 1.0),
        shirt_col=(0.92, 0.91, 0.88, 1.0),
        pants_col=(0.38, 0.26, 0.18, 1.0),
        shoe_col=(0.16, 0.13, 0.11, 1.0),
        mustache=True,
        receding=True,
        sleeve_style="short", pants_style="long", torso_detail="crew_neck",
    )
    _add_apron(r, "DonTono", (0.82, 0.72, 0.54, 1.0))
    return r


def make_dona_meche(loc=(0, 0, 0)):
    """Doña Meche (64): corte corto femenino entrecano, lentes, blusa verde manga larga estampada, falda café."""
    r = bn5.make_person(
        "DonaMeche", loc, 0.96, 1.08,
        skin_col=(0.64, 0.44, 0.30, 1.0),
        hair_col=(0.64, 0.64, 0.62, 1.0),
        shirt_col=(0.24, 0.56, 0.34, 1.0),
        pants_col=(0.38, 0.25, 0.17, 1.0),
        shoe_col=(0.18, 0.14, 0.12, 1.0),
        glasses=True,
        short_lady=True,
        sleeve_style="long", pants_style="skirt", torso_detail="crew_neck",
    )
    # Detalle de estampado floral estilizado en la blusa
    m_fl = _mat("DM_Fl", (0.94, 0.78, 0.24, 1.0), 0.78)
    for fx, fz in ((-0.14, 1.54), (0.12, 1.38), (-0.06, 1.24)):
        _bm_box(f"DonaMeche_p_{fx:.1f}", (0.10, 0.04, 0.10), (fx, -0.21, fz), m_fl, bw=0.015, parent=r)
    return r


def make_maestra_vero(loc=(0, 0, 0)):
    """Maestra Vero (32, Primaria Rosario Castellanos): blusa azul camisera manga larga, pantalón beige largo."""
    r = bn5.make_person(
        "MaestraVero", loc, 1.07, 0.94,
        skin_col=(0.56, 0.36, 0.23, 1.0),
        hair_col=(0.08, 0.08, 0.09, 1.0),
        shirt_col=(0.20, 0.46, 0.78, 1.0),
        pants_col=(0.76, 0.68, 0.54, 1.0),
        shoe_col=(0.16, 0.14, 0.14, 1.0),
        bun=True,
        sleeve_style="long", pants_style="long", torso_detail="collar_buttons",
        cuff_col=(0.15, 0.36, 0.64, 1.0),
    )
    return r


def make_tio_rafa(loc=(0, 0, 0)):
    """Tío Rafa (34, Taller El Rayo): barba corta, playera verde oscura manga corta, jeans largos, gorra y trapo rojo."""
    r = bn5.make_person(
        "TioRafa", loc, 1.13, 1.04,
        skin_col=(0.54, 0.34, 0.22, 1.0),
        hair_col=(0.10, 0.09, 0.08, 1.0),
        shirt_col=(0.16, 0.38, 0.24, 1.0),
        pants_col=(0.24, 0.36, 0.56, 1.0),
        shoe_col=(0.46, 0.47, 0.49, 1.0),
        cap_col=(0.20, 0.22, 0.26, 1.0),
        cap_rot_z=0.12,
        sleeve_style="short", pants_style="long", torso_detail="crew_neck",
    )
    # Barba corta estilizada + trapo rojo de taller colgando del bolsillo
    _bm_box("TioRafa_beard", (0.36, 0.12, 0.14), (0, -0.37, 1.97), _mat("TR_Brd", (0.10, 0.09, 0.08, 1.0)), bw=0.03, parent=r)
    _bm_box("TioRafa_rag", (0.12, 0.10, 0.28), (-0.34, -0.06, 0.92), _mat("TR_Rag", (0.82, 0.14, 0.14, 1.0)), bw=0.02, parent=r)
    return r


def make_senora_patricia(loc=(0, 0, 0)):
    """Señora Patricia (42, Papelería El Estudiante): lentes, blusa naranja manga 3/4, pantalón oscuro largo, mandil azul."""
    r = bn5.make_person(
        "SenoraPatricia", loc, 1.04, 1.00,
        skin_col=(0.60, 0.40, 0.26, 1.0),
        hair_col=(0.26, 0.16, 0.10, 1.0),
        shirt_col=(0.92, 0.46, 0.14, 1.0),
        pants_col=(0.18, 0.20, 0.24, 1.0),
        shoe_col=(0.14, 0.13, 0.13, 1.0),
        glasses=True,
        bun=True,
        sleeve_style="rolled", pants_style="long", torso_detail="crew_neck",
    )
    _add_apron(r, "SenoraPatricia", (0.16, 0.42, 0.78, 1.0))
    return r


BUILDERS_7 = {
    "DonRicardo":     make_don_ricardo,
    "Ximena":         make_ximena,
    "DonTono":        make_don_tono,
    "DonaMeche":      make_dona_meche,
    "MaestraVero":    make_maestra_vero,
    "TioRafa":        make_tio_rafa,
    "SenoraPatricia": make_senora_patricia,
}
