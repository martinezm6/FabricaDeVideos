"""
Rig vivo UNIVERSAL v2.1 para TODOS los personajes de la serie (build_lineup, build_nuevos_5,
build_homeless_barrio y build_nuevos_7_canon).

Mantiene 100% compatibilidad con v2 e incorpora:
  - Reposo orgánico discreto controlable (`idle_intensity=0.0..1.0`): respiración desfasada,
    micro-inclinaciones de cabeza, transferencia de peso entre piernas, relajación de hombros,
    movimientos oculares sutiles y parpadeo natural.
  - Sistema de miradas 3D coherente (`compute_eye_look`, `look_target`): apunta ambas pupilas
    en paralelo hacia otro personaje, un objeto, una coordenada o la cámara activa sin bizquera.
  - Contacto realista de pies con el suelo (`ground_z_at`, `walk_phase_for_distance`, compensación
    de altura de zancada para evitar patinaje, pies flotando o atravesando el pavimento).
  - Poses de agarre calibradas y anclajes precisos (`PROP_GRIPS`) para bolsa de tortillas,
    celular, mochila, balón, cuaderno, vaso, bolsa de mandado, carpeta, juguete y refresco.
"""

import math
import bpy
import bmesh
import mathutils


# Mapeo 2D de formas de boca Rhubarb -> (escala_X_ancho, escala_Z_alto)
MOUTH_SHAPES_2D = {
    "X": (1.00, 1.00),  # reposo / cerrada
    "A": (1.12, 0.55),  # P, B, M (labios apretados)
    "B": (1.15, 1.45),  # K, S, T, N
    "C": (1.35, 2.05),  # E, EH (ancha)
    "D": (1.28, 3.10),  # A (abierta grande)
    "E": (0.82, 2.55),  # O (redonda)
    "F": (0.58, 1.95),  # U, W (boquita cerrada redonda)
    "G": (1.18, 1.20),  # F, V
    "H": (1.22, 1.85),  # L
}

# Poses de agarre y offsets calibrados al centro de la manopla low-poly (cero flotación/clipping).
# Nota geométrica: al doblar brazo+codo ~-1.5 rad en X, el eje -Y local del antebrazo apunta hacia +Z mundo,
# por lo que los props verticales (vaso, refresco, celular) usan rot_x ≈ +pi/2 para mantenerse erguidos.
PROP_GRIPS = {
    "bolsa_tortillas": {
        "slot": "hand_R", "offset": (0.0, -0.05, -0.04), "rot": (math.pi * 0.45, 0.0, 0.0),
        "arm_r": (-0.42, 0.08, 0.0), "elbow_r": (-0.88, 0.0, 0.0),
    },
    "bolsa_mandado": {
        "slot": "hand_R", "offset": (0.0, -0.04, -0.02), "rot": (0.45, 0.0, 0.0),
        "arm_r": (-0.18, 0.12, 0.0), "elbow_r": (-0.32, 0.0, 0.0),
    },
    "celular": {
        "slot": "hand_R", "offset": (0.0, -0.10, -0.03), "rot": (math.pi * 0.38, 0.0, 0.0),
        "arm_r": (-0.58, -0.12, 0.0), "elbow_r": (-1.05, 0.0, 0.0),
    },
    "vaso": {
        "slot": "hand_R", "offset": (0.0, -0.12, -0.03), "rot": (math.pi * 0.50, 0.0, 0.0),
        "arm_r": (-0.48, -0.04, 0.0), "elbow_r": (-0.98, 0.0, 0.0),
    },
    "refresco": {
        "slot": "hand_R", "offset": (0.0, -0.14, -0.03), "rot": (math.pi * 0.50, 0.0, 0.0),
        "arm_r": (-0.48, -0.08, 0.0), "elbow_r": (-1.02, 0.0, 0.0),
    },
    "balon": {
        "slot": "hand_R", "offset": (0.02, -0.12, -0.06), "rot": (0.0, 0.0, 0.0),
        "arm_r": (-0.35, 0.16, 0.0), "elbow_r": (-0.85, 0.0, 0.0),
    },
    "cuaderno": {
        "slot": "hand_L", "offset": (0.04, -0.09, -0.02), "rot": (math.pi * 0.45, 0.18, 0.0),
        "arm_l": (-0.42, 0.14, 0.0), "elbow_l": (-1.05, 0.0, 0.0),
    },
    "carpeta": {
        "slot": "hand_L", "offset": (0.05, -0.09, -0.02), "rot": (math.pi * 0.45, 0.22, 0.0),
        "arm_l": (-0.44, 0.16, 0.0), "elbow_l": (-1.08, 0.0, 0.0),
    },
    "juguete": {
        "slot": "hand_R", "offset": (0.0, -0.11, -0.02), "rot": (math.pi * 0.45, 0.25, 0.0),
        "arm_r": (-0.50, -0.05, 0.0), "elbow_r": (-0.96, 0.0, 0.0),
    },
    "mochila": {
        "slot": "back", "offset": (0.0, 0.02, 0.0), "rot": (0.0, 0.0, 0.0),
    },
}


def _attach_local(parent_obj, pname, piv_loc, child_names):
    p = bpy.data.objects.new(pname, None)
    bpy.context.collection.objects.link(p)
    p.parent = parent_obj
    p.location = piv_loc
    px, py, pz = piv_loc
    for cname in child_names:
        ob = bpy.data.objects.get(cname)
        if ob is None or ob.parent != parent_obj:
            continue
        ob.parent = p
        ob.matrix_parent_inverse.identity()
        ob.location = (ob.location.x - px, ob.location.y - py, ob.location.z - pz)
    return p


def _split_single_arm(root, arm_obj, nm, side):
    """Divide un brazo de 1 pieza en brazo superior + antebrazo preservando material y posicion exacta."""
    loc = arm_obj.location.copy()
    dims = arm_obj.dimensions.copy()
    sx_s = abs(root.scale.x) or 1.0
    sy_s = abs(root.scale.y) or 1.0
    sz_s = abs(root.scale.z) or 1.0
    w = dims.x / sx_s
    d = dims.y / sy_s
    h = dims.z / sz_s
    mat = arm_obj.data.materials[0] if arm_obj.data.materials else None

    half_h = h * 0.52
    u_name = f"{nm}_uarm_{side}"
    f_name = f"{nm}_farm_{side}"

    for part_name, dz in ((u_name, h * 0.25), (f_name, -h * 0.25)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(w, d, half_h), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(w, d) * 0.22, segments=2, affect="EDGES")
        mesh = bpy.data.meshes.new(part_name)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(part_name, mesh)
        bpy.context.collection.objects.link(ob)
        ob.parent = root
        ob.location = (loc.x, loc.y, loc.z + dz)
        if mat:
            ob.data.materials.append(mat)

    bpy.data.objects.remove(arm_obj, do_unlink=True)
    return u_name, f_name, (loc.x, loc.y, loc.z + h * 0.44), (loc.x, loc.y, loc.z)


def rig_vivo(root):
    """Convierte CUALQUIER personaje de build_lineup, build_nuevos_5, build_homeless_barrio o build_nuevos_7_canon en rig vivo."""
    nm = root.name
    all_children = [o for o in bpy.data.objects if o.parent == root]
    names = {o.name for o in all_children}

    # Detectar familia de modelo (lineup / nuevos_5 / homeless)
    is_new5 = f"{nm}_pt_L" in names
    is_homeless = f"{nm}_uarm_L" in names

    # 1. Dividir brazos de 1 pieza en brazo superior + antebrazo para tener CODOS reales
    shoulder_l = (-0.43, 0.0, 1.70)
    shoulder_r = (0.43, 0.0, 1.70)
    elbow_l = (-0.43, 0.0, 1.46)
    elbow_r = (0.43, 0.0, 1.46)

    if is_homeless:
        uL = bpy.data.objects.get(f"{nm}_uarm_L")
        uR = bpy.data.objects.get(f"{nm}_uarm_R")
        lx = uL.location.x if uL else -0.36
        rx = uR.location.x if uR else 0.36
        shoulder_l, shoulder_r = (lx, 0.0, 1.38), (rx, 0.0, 1.38)
        elbow_l, elbow_r = (lx, 0.0, 1.10), (rx, 0.0, 1.10)
        uarm_l_names, uarm_r_names = [f"{nm}_uarm_L"], [f"{nm}_uarm_R"]
        farm_l_names = [f"{nm}_farm_L", f"{nm}_hand_L", f"{nm}_card"]
        farm_r_names = [f"{nm}_farm_R", f"{nm}_hand_R", f"{nm}_bag", f"{nm}_btl"]
    else:
        arm_prefix = "ar" if is_new5 else "arm"
        hand_prefix = "hd" if is_new5 else "hand"
        aL = bpy.data.objects.get(f"{nm}_{arm_prefix}_L")
        aR = bpy.data.objects.get(f"{nm}_{arm_prefix}_R")
        if aL:
            uLn, fLn, shoulder_l, elbow_l = _split_single_arm(root, aL, nm, "L")
        else:
            uLn, fLn = f"{nm}_uarm_L", f"{nm}_farm_L"
        if aR:
            uRn, fRn, shoulder_r, elbow_r = _split_single_arm(root, aR, nm, "R")
        else:
            uRn, fRn = f"{nm}_uarm_R", f"{nm}_farm_R"
        uarm_l_names, uarm_r_names = [uLn], [uRn]
        farm_l_names = [fLn, f"{nm}_{hand_prefix}_L"]
        farm_r_names = [fRn, f"{nm}_{hand_prefix}_R"]

    # Refrescar hijos tras split de brazos
    all_children = [o for o in bpy.data.objects if o.parent == root]

    # 2. Clasificar piernas (muslo + rodilla/pantorrilla/zapato)
    if is_new5:
        thigh_l, thigh_r = [f"{nm}_pt_L"], [f"{nm}_pt_R"]
        shin_l = [f"{nm}_cf_L", f"{nm}_sho_L", f"{nm}_so_L"]
        shin_r = [f"{nm}_cf_R", f"{nm}_sho_R", f"{nm}_so_R"]
        hip_l, hip_r = (-0.19, 0.0, 0.96), (0.19, 0.0, 0.96)
        knee_l, knee_r = (-0.19, 0.0, 0.56), (0.19, 0.0, 0.56)
        torso_z, head_z = 1.05, 1.93
    elif is_homeless:
        thigh_l, thigh_r = [f"{nm}_pant_L"], [f"{nm}_pant_R"]
        shin_l = [f"{nm}_calf_L", f"{nm}_knee_d_L", f"{nm}_shoe_L", f"{nm}_sole_L"]
        shin_r = [f"{nm}_calf_R", f"{nm}_knee_d_R", f"{nm}_shoe_R", f"{nm}_sole_R"]
        hip_l, hip_r = (-0.15, 0.0, 0.74), (0.15, 0.0, 0.74)
        knee_l, knee_r = (-0.15, 0.0, 0.42), (0.15, 0.0, 0.42)
        torso_z, head_z = 0.80, 1.52
    else:
        thigh_l, thigh_r = [f"{nm}_pant_L"], [f"{nm}_pant_R"]
        shin_l = [f"{nm}_calf_L", f"{nm}_shoe_L", f"{nm}_sole_L"]
        shin_r = [f"{nm}_calf_R", f"{nm}_shoe_R", f"{nm}_sole_R"]
        hip_l, hip_r = (-0.19, 0.0, 0.96), (0.19, 0.0, 0.96)
        knee_l, knee_r = (-0.19, 0.0, 0.56), (0.19, 0.0, 0.56)
        torso_z, head_z = 1.05, 1.93

    # Emparentar mangas superiores (pAL/pAR), mangas inferiores/puños (pEL/pER) y perneras/calcetas (pKL/pKR)
    for o in all_children:
        on = o.name
        if on.startswith(f"{nm}_slvU"):
            (uarm_l_names if on.endswith("_L") else uarm_r_names).append(on)
        elif on.startswith((f"{nm}_slvF", f"{nm}_cuff")):
            (farm_l_names if on.endswith("_L") else farm_r_names).append(on)
        elif on.startswith((f"{nm}_pleg", f"{nm}_sock")):
            (shin_l if on.endswith("_L") else shin_r).append(on)

    # 3. Cabeza (incluye gorras, gorros, sombreros, cabello, lentes, ojos, pupilas, cejas, bigote, barba, boca)
    head_prefixes = (
        f"{nm}_head", f"{nm}_ear", f"{nm}_eL", f"{nm}_eR", f"{nm}_hair", f"{nm}_ha",
        f"{nm}_hl", f"{nm}_stk", f"{nm}_bg_", f"{nm}_bun", f"{nm}_hSide", f"{nm}_hVol",
        f"{nm}_pony", f"{nm}_nose", f"{nm}_ns", f"{nm}_ck", f"{nm}_smudge", f"{nm}_ebg",
        f"{nm}_eW", f"{nm}_eP", f"{nm}_ew", f"{nm}_ep", f"{nm}_gL", f"{nm}_gR", f"{nm}_gB",
        f"{nm}_gArm", f"{nm}_br", f"{nm}_m", f"{nm}_must", f"{nm}_beard", f"{nm}_hat",
        f"{nm}_es_", f"{nm}_lsh", f"{nm}_lips", f"{nm}_t1", f"{nm}_t2", f"{nm}_tooth",
        f"{nm}_Cap", f"{nm}_cap", f"{nm}_vis", f"{nm}_brim", f"{nm}_crown",
    )
    head_names = [o.name for o in all_children if o.name.startswith(head_prefixes)]

    assigned = set(
        thigh_l + thigh_r + shin_l + shin_r +
        uarm_l_names + uarm_r_names + farm_l_names + farm_r_names +
        head_names + [f"{nm}_hip", f"{nm}_belt", f"{nm}_skirt"]
    )
    torso_names = [o.name for o in all_children if o.name not in assigned]

    # 4. Jerarquia de pivotes locales
    p_ll = _attach_local(root, f"{nm}_pLL", hip_l, thigh_l + shin_l)
    p_kl = _attach_local(p_ll, f"{nm}_pKL", (0.0, 0.0, knee_l[2] - hip_l[2]), shin_l)

    p_lr = _attach_local(root, f"{nm}_pLR", hip_r, thigh_r + shin_r)
    p_kr = _attach_local(p_lr, f"{nm}_pKR", (0.0, 0.0, knee_r[2] - hip_r[2]), shin_r)

    p_torso = _attach_local(
        root, f"{nm}_pTorso", (0.0, 0.0, torso_z),
        torso_names + uarm_l_names + uarm_r_names + farm_l_names + farm_r_names + head_names
    )

    p_al = _attach_local(p_torso, f"{nm}_pAL", (shoulder_l[0], shoulder_l[1], shoulder_l[2] - torso_z), uarm_l_names + farm_l_names)
    p_el = _attach_local(p_al, f"{nm}_pEL", (0.0, 0.0, elbow_l[2] - shoulder_l[2]), farm_l_names)

    p_ar = _attach_local(p_torso, f"{nm}_pAR", (shoulder_r[0], shoulder_r[1], shoulder_r[2] - torso_z), uarm_r_names + farm_r_names)
    p_er = _attach_local(p_ar, f"{nm}_pER", (0.0, 0.0, elbow_r[2] - shoulder_r[2]), farm_r_names)

    p_head = _attach_local(p_torso, f"{nm}_pHead", (0.0, 0.0, head_z - torso_z), head_names)

    # Puntos de anclaje reutilizables para sostener props
    hand_l_ob = bpy.data.objects.get(f"{nm}_hand_L") or bpy.data.objects.get(f"{nm}_hd_L")
    hand_r_ob = bpy.data.objects.get(f"{nm}_hand_R") or bpy.data.objects.get(f"{nm}_hd_R")
    a_hl = bpy.data.objects.new(f"{nm}_anchor_hand_L", None)
    a_hr = bpy.data.objects.new(f"{nm}_anchor_hand_R", None)
    a_bk = bpy.data.objects.new(f"{nm}_anchor_back", None)
    for a in (a_hl, a_hr, a_bk):
        bpy.context.collection.objects.link(a)
    a_hl.parent = p_el
    a_hl.location = hand_l_ob.location.copy() if hand_l_ob else (0.0, -0.02, -0.33)
    a_hr.parent = p_er
    a_hr.location = hand_r_ob.location.copy() if hand_r_ob else (0.0, -0.02, -0.33)
    a_bk.parent = p_torso
    a_bk.location = (0.0, 0.24, 0.42)

    # Detectar ojos, pupilas, cejas y boca
    eye_keys = ("eWL", "ePL", "eWR", "ePR", "ewL", "epL", "ewR", "epR")
    pupil_keys = ("ePL", "ePR", "epL", "epR")
    eyes = [bpy.data.objects[f"{nm}_{k}"] for k in eye_keys if f"{nm}_{k}" in bpy.data.objects]
    pupils = [bpy.data.objects[f"{nm}_{k}"] for k in pupil_keys if f"{nm}_{k}" in bpy.data.objects]
    brows = [bpy.data.objects[f"{nm}_{k}"] for k in ("brL", "brR") if f"{nm}_{k}" in bpy.data.objects]

    return {
        "root": root,
        "torso": p_torso,
        "head": p_head,
        "ll": p_ll, "lr": p_lr,
        "kl": p_kl, "kr": p_kr,
        "al": p_al, "ar": p_ar,
        "el": p_el, "er": p_er,
        "anchors": {"hand_L": a_hl, "hand_R": a_hr, "back": a_bk},
        "eyes": eyes,
        "pupils": pupils,
        "pupil_base": [p.location.copy() for p in pupils],
        "brows": brows,
        "brow_base_z": [b.location.z for b in brows],
        "mouth": bpy.data.objects.get(f"{nm}_m"),
        "attached_props": {},
    }


def rebind_rig(nm: str):
    """Reconstruye el diccionario de control de rig_vivo tras anexar un personaje desde .blend."""
    root = bpy.data.objects[nm]
    pupils = [bpy.data.objects[f"{nm}_{k}"] for k in ("ePL", "ePR", "epL", "epR") if f"{nm}_{k}" in bpy.data.objects]
    brows = [bpy.data.objects[f"{nm}_{k}"] for k in ("brL", "brR") if f"{nm}_{k}" in bpy.data.objects]
    eyes = [bpy.data.objects[f"{nm}_{k}"] for k in ("eWL", "ePL", "eWR", "ePR", "ewL", "epL", "ewR", "epR") if f"{nm}_{k}" in bpy.data.objects]
    return {
        "root": root,
        "torso": bpy.data.objects[f"{nm}_pTorso"],
        "head": bpy.data.objects[f"{nm}_pHead"],
        "ll": bpy.data.objects[f"{nm}_pLL"], "lr": bpy.data.objects[f"{nm}_pLR"],
        "kl": bpy.data.objects[f"{nm}_pKL"], "kr": bpy.data.objects[f"{nm}_pKR"],
        "al": bpy.data.objects[f"{nm}_pAL"], "ar": bpy.data.objects[f"{nm}_pAR"],
        "el": bpy.data.objects[f"{nm}_pEL"], "er": bpy.data.objects[f"{nm}_pER"],
        "anchors": {
            "hand_L": bpy.data.objects.get(f"{nm}_anchor_hand_L"),
            "hand_R": bpy.data.objects.get(f"{nm}_anchor_hand_R"),
            "back": bpy.data.objects.get(f"{nm}_anchor_back"),
        },
        "eyes": eyes,
        "pupils": pupils,
        "pupil_base": [p.location.copy() for p in pupils],
        "brows": brows,
        "brow_base_z": [b.location.z for b in brows],
        "mouth": bpy.data.objects.get(f"{nm}_m"),
        "attached_props": {},
    }


def get_grip_pose(tipo: str):
    """Retorna la pose de brazo/codo calibrada para sostener un prop tipo `tipo`."""
    g = PROP_GRIPS.get(tipo, {})
    return {k: g[k] for k in ("arm_l", "elbow_l", "arm_r", "elbow_r") if k in g}


def attach_prop(rig, prop_obj, slot=None, offset=None, rot=None, tipo=None):
    """
    Ancla cualquier objeto a la mano o espalda usando offsets calibrados para manos tipo manopla.
    Si se especifica `tipo` (ej. 'refresco', 'bolsa_tortillas'), aplica automáticamente el offset/rotación exactos.
    """
    cfg = PROP_GRIPS.get(tipo, {}) if tipo else {}
    slot_use = slot or cfg.get("slot", "hand_R")
    off_use = offset if offset is not None else cfg.get("offset", (0.0, -0.05, -0.02))
    rot_use = rot if rot is not None else cfg.get("rot", (0.0, 0.0, 0.0))

    anchor = rig.get("anchors", {}).get(slot_use)
    if anchor is None or prop_obj is None:
        return None
    prop_obj.parent = anchor
    prop_obj.matrix_parent_inverse.identity()
    prop_obj.location = off_use
    prop_obj.rotation_euler = rot_use
    rig.setdefault("attached_props", {})[slot_use] = {"obj": prop_obj, "tipo": tipo or prop_obj.name}
    return prop_obj


def detach_prop(rig, prop_obj, world_loc=None, world_rot=(0.0, 0.0, 0.0), slot=None):
    """Desancla un prop de la mano y lo deposita limpiamente en una superficie o posición del mundo."""
    if prop_obj is None:
        return None
    prop_obj.parent = None
    if world_loc is not None:
        prop_obj.location = world_loc
    prop_obj.rotation_euler = world_rot
    ap = rig.get("attached_props", {})
    if slot and slot in ap:
        del ap[slot]
    else:
        for k in list(ap.keys()):
            if ap[k].get("obj") == prop_obj:
                del ap[k]
    return prop_obj


def make_prop_mano(tipo="bolsa_tortillas", name=None):
    """Crea props low-poly reutilizables listos para anclar con attach_prop()."""
    nm = name or f"Prop_{tipo}"
    root = bpy.data.objects.new(nm, None)
    bpy.context.collection.objects.link(root)

    def _m(mn, col, r=0.78, met=0.0):
        m = bpy.data.materials.get(mn) or bpy.data.materials.new(mn)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = met
        return m

    def _bx(pn, sz, loc, mat, bw=0.015):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        if bw > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(sz) * 0.35), segments=2, affect="EDGES")
        me = bpy.data.meshes.new(pn)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(pn, me)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.location = loc
        o.data.materials.append(mat)
        return o

    def _cy(pn, r1, r2, h, loc, mat, segs=10):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
        me = bpy.data.meshes.new(pn)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(pn, me)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.location = loc
        o.data.materials.append(mat)
        return o

    if tipo == "bolsa_tortillas":
        m_bag = _m("PR_BagW", (0.94, 0.92, 0.88, 1.0), 0.58)
        m_pap = _m("PR_Estraza", (0.78, 0.62, 0.42, 1.0), 0.90)
        _bx(f"{nm}_body", (0.26, 0.15, 0.28), (0, 0, -0.17), m_bag, bw=0.038)
        _bx(f"{nm}_wrap", (0.20, 0.12, 0.15), (0, 0, -0.10), m_pap, bw=0.022)
        _bx(f"{nm}_asaL", (0.038, 0.038, 0.11), (-0.08, 0, -0.02), m_bag, bw=0.01)
        _bx(f"{nm}_asaR", (0.038, 0.038, 0.11), (0.08, 0, -0.02), m_bag, bw=0.01)
    elif tipo == "celular":
        _bx(f"{nm}_ph", (0.10, 0.022, 0.18), (0, 0, 0), _m("PR_Ph", (0.10, 0.10, 0.12, 1.0), 0.35), bw=0.006)
        _bx(f"{nm}_sc", (0.082, 0.025, 0.145), (0, -0.002, 0), _m("PR_Sc", (0.24, 0.64, 0.96, 1.0), 0.22), bw=0.003)
    elif tipo == "vaso":
        _cy(f"{nm}_cup", 0.055, 0.072, 0.19, (0, 0, 0.0), _m("PR_Cup", (0.88, 0.16, 0.16, 1.0), 0.48), segs=10)
    elif tipo == "refresco":
        # Botella clásica de refresco mexicano (bien legible en plano medio y primer plano)
        m_liq = _m("PR_RefLiq", (0.14, 0.06, 0.04, 1.0), 0.34)
        m_lbl = _m("PR_RefLbl", (0.90, 0.10, 0.12, 1.0), 0.52)
        m_cap = _m("PR_RefCap", (0.96, 0.80, 0.14, 1.0), 0.42, 0.25)
        _cy(f"{nm}_bdy", 0.074, 0.074, 0.24, (0, 0, -0.02), m_liq, segs=10)
        _cy(f"{nm}_lbl", 0.078, 0.078, 0.11, (0, 0, -0.01), m_lbl, segs=10)
        _cy(f"{nm}_nck", 0.070, 0.032, 0.12, (0, 0, 0.15), m_liq, segs=10)
        _cy(f"{nm}_cap", 0.036, 0.036, 0.034, (0, 0, 0.22), m_cap, segs=10)
    elif tipo == "balon":
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.17)
        me = bpy.data.meshes.new(f"{nm}_bl")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"{nm}_bl", me)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.data.materials.append(_m("PR_Ball", (0.94, 0.94, 0.92, 1.0), 0.65))
    elif tipo in ("cuaderno", "carpeta"):
        col = (0.18, 0.44, 0.78, 1.0) if tipo == "carpeta" else (0.94, 0.76, 0.16, 1.0)
        _bx(f"{nm}_bk", (0.24, 0.04, 0.30), (0, 0, -0.03), _m(f"PR_{tipo}", col, 0.75), bw=0.008)
    elif tipo == "bolsa_mandado":
        m_m = _m("PR_Mand", (0.86, 0.24, 0.54, 1.0), 0.80)
        _bx(f"{nm}_b", (0.32, 0.17, 0.32), (0, 0, -0.20), m_m, bw=0.03)
        _bx(f"{nm}_h", (0.18, 0.03, 0.11), (0, 0, -0.02), m_m, bw=0.008)
    elif tipo == "juguete":
        # Cubo/juguete colorido low-poly fácil de agarrar con manopla
        _bx(f"{nm}_c1", (0.14, 0.14, 0.14), (0, 0, 0), _m("PR_ToyY", (0.96, 0.74, 0.12, 1.0), 0.55), bw=0.015)
        _bx(f"{nm}_c2", (0.145, 0.06, 0.06), (0, 0, 0.03), _m("PR_ToyR", (0.90, 0.16, 0.18, 1.0), 0.55), bw=0.008)
        _bx(f"{nm}_c3", (0.06, 0.145, 0.06), (0.03, 0, -0.03), _m("PR_ToyB", (0.16, 0.52, 0.90, 1.0), 0.55), bw=0.008)
    elif tipo == "mochila":
        _bx(f"{nm}_pk", (0.42, 0.20, 0.48), (0, 0.06, -0.02), _m("PR_Moch", (0.20, 0.56, 0.84, 1.0), 0.82), bw=0.05)
        _bx(f"{nm}_pkf", (0.32, 0.08, 0.22), (0, 0.16, -0.10), _m("PR_Moch2", (0.94, 0.78, 0.16, 1.0), 0.82), bw=0.03)
    return root


# -------------------- CONTACTO CON EL SUELO Y CAMINATA SIN PATINAJE --------------------

def ground_z_at(scene, x: float, y: float, fallback_z: float = 0.0, start_z: float = 3.0, ignore_prefixes=None) -> float:
    """
    Mide la altura real Z del suelo/banqueta/interior/escalón en (x, y) mediante raycast hacia abajo,
    ignorando mallas de personajes para evitar pies flotando o hundidos.
    """
    if ignore_prefixes is None:
        ignore_prefixes = (
            "ElBrian", "ElKevin", "DonaLety", "Mama", "DonaRosaura", "ElGuero", "ElMike",
            "LaChayo", "LaValeria", "ElSanti", "LaYuli", "TioBeto", "AbueLupita", "DonChepe",
            "DonBeto", "ElFlaco", "ElChuy", "ElGuicho", "DonRicardo", "Ximena", "DonTono",
            "DonaMeche", "MaestraVero", "TioRafa", "SenoraPatricia", "Prop_", "Bolsa", "Refresco",
        )
    depsgraph = bpy.context.evaluated_depsgraph_get()
    origin = mathutils.Vector((x, y, start_z))
    direction = mathutils.Vector((0.0, 0.0, -1.0))
    for _ in range(8):
        hit, loc, norm, _idx, obj, _mat = scene.ray_cast(depsgraph, origin, direction, distance=start_z + 2.0)
        if not hit or obj is None:
            return fallback_z
        if obj.name.startswith(ignore_prefixes) or norm.z < 0.45:
            origin = loc + mathutils.Vector((0.0, 0.0, -0.02))
            continue
        return float(loc.z)
    return fallback_z


def walk_phase_for_distance(distance_m: float, char_scale: float = 1.0, walk_amp: float = 0.45) -> float:
    """
    Convierte la distancia recorrida en metros a la fase de caminata (radianes) coherente
    con la longitud real de zancada del personaje -> elimina el deslizamiento de pies!
    """
    leg_len = 0.94 * max(0.55, char_scale)
    stride_len = max(0.35, 2.0 * leg_len * math.sin(max(0.18, walk_amp)))
    # Un ciclo completo (2*pi) son 2 zancadas (izquierda + derecha)
    return (distance_m / stride_len) * math.pi


# -------------------- SISTEMA DE MIRADAS 3D COHERENTE --------------------

def resolve_target_world_pos(target) -> mathutils.Vector | None:
    """Convierte cualquier objetivo (rig, bpy.types.Object, cámara o tupla XYZ) en Vector mundo."""
    if target is None:
        return None
    if isinstance(target, dict) and "root" in target:
        r = target["root"]
        sz = abs(r.scale.z) or 1.0
        # Altura exacta de los ojos del personaje objetivo
        return mathutils.Vector((r.location.x, r.location.y, r.location.z + 2.18 * sz))
    if isinstance(target, bpy.types.Object):
        return target.matrix_world.translation.copy()
    if isinstance(target, (tuple, list, mathutils.Vector)) and len(target) >= 3:
        return mathutils.Vector((float(target[0]), float(target[1]), float(target[2])))
    return None


def compute_eye_look(rig, loc, yaw, target, head_rot=(0.0, 0.0, 0.0),
                     max_dx=0.032, max_dz=0.020, head_follow: float = 0.0):
    """
    Calcula desplazamiento paralelo `(dx, dz)` para las pupilas (jamás bizcas) apuntando a `target`
    (otro personaje, un objeto, una coordenada o la cámara activa).
    Si `head_follow > 0`, devuelve también un ajuste suave `(hx, hy, hz)` para acompañar con la cabeza.
    """
    tgt = resolve_target_world_pos(target)
    if tgt is None:
        return (0.0, 0.0), head_rot

    r = rig["root"]
    sz = abs(r.scale.z) or 1.0
    eye_world = mathutils.Vector((loc[0], loc[1], loc[2] + 2.18 * sz))
    v = tgt - eye_world
    if v.length < 0.08:
        return (0.0, 0.0), head_rot

    # Transformar al marco horizontal de la cabeza (frente = -Y local, derecha = +X local)
    total_yaw = yaw + head_rot[2]
    cy, sy = math.cos(-total_yaw), math.sin(-total_yaw)
    vx = v.x * cy - v.y * sy
    vy = v.x * sy + v.y * cy
    vz = v.z

    # En nuestra convención el frente es -Y -> forward = -vy
    fwd = max(0.25, -vy)
    ang_h = math.atan2(vx, fwd)   # +ang_h = derecha del personaje -> +dx en pupilas
    ang_v = math.atan2(vz, math.hypot(vx, fwd)) - head_rot[0]

    # Seguimiento suave de cabeza opcional para evitar torsión ocular extrema
    new_head = list(head_rot)
    if head_follow > 0.0:
        hz_add = max(-0.48, min(0.48, -ang_h * head_follow))
        hx_add = max(-0.22, min(0.22, ang_v * head_follow * 0.65))
        new_head[2] += hz_add
        new_head[0] += hx_add
        ang_h += hz_add
        ang_v -= hx_add

    dx = max(-max_dx, min(max_dx, (ang_h / 0.65) * max_dx))
    dz = max(-max_dz, min(max_dz, (ang_v / 0.50) * max_dz))
    return (dx, dz), tuple(new_head)


# -------------------- FRAME VIVO CON REPOSO ORGÁNICO DISCRETO --------------------

def apply_living_frame(
    rig, f, loc, yaw,
    breath_t=0.0, torso_lean=(0.0, 0.0, 0.0),
    head_rot=(0.0, 0.0, 0.0),
    walk_phase=0.0, walk_amp=0.0,
    arm_l=None, arm_r=None,
    elbow_l=None, elbow_r=None,
    leg_l=None, leg_r=None,
    knee_l=None, knee_r=None,
    seated=False,
    eye_look=(0.0, 0.0),
    look_target=None,
    head_follow=0.0,
    blink=False,
    auto_blink=False,
    brow_lift=0.0,
    talk_open=0.0, mouth_shape=None,
    idle_intensity=0.0,
    idle_speed=1.0,
):
    r = rig["root"]
    nm_seed = (abs(hash(r.name)) % 1000) * 0.013
    t_idle = breath_t * max(0.25, idle_speed) + nm_seed
    idl = max(0.0, min(1.5, float(idle_intensity)))

    # 1. Reposo orgánico discreto (respiración ligera, transferencia de peso, cabeza, hombros)
    weight_x = 0.0
    idle_torso_roll = 0.0
    idle_torso_pitch = 0.0
    idle_head_x = 0.0
    idle_head_y = 0.0
    idle_head_z = 0.0
    idle_sh_l = 0.0
    idle_sh_r = 0.0
    idle_knee_rest_l = 0.0
    idle_knee_rest_r = 0.0
    if idl > 0.0 and walk_amp == 0.0 and not seated:
        # Transferencia de peso lenta y natural entre pierna izquierda y derecha (~7 s ciclo)
        w_wave = math.sin(t_idle * 0.85)
        weight_x = w_wave * 0.024 * idl
        idle_torso_roll = -w_wave * 0.024 * idl
        idle_torso_pitch = math.sin(t_idle * 0.52) * 0.018 * idl
        idle_head_x = math.sin(t_idle * 0.68 + 0.7) * 0.022 * idl
        idle_head_y = math.sin(t_idle * 0.55 + 1.4) * 0.026 * idl
        idle_head_z = math.sin(t_idle * 0.44 + 2.1) * 0.030 * idl
        idle_sh_l = math.sin(t_idle * 1.15) * 0.024 * idl
        idle_sh_r = math.sin(t_idle * 1.15 + 0.9) * 0.024 * idl
        # Ligera relajación de la rodilla contraria al peso
        idle_knee_rest_l = max(0.0, w_wave) * 0.06 * idl
        idle_knee_rest_r = max(0.0, -w_wave) * 0.06 * idl
    elif idl > 0.0 and seated:
        idle_torso_pitch = math.sin(t_idle * 0.62) * 0.016 * idl
        idle_head_x = math.sin(t_idle * 0.70 + 0.5) * 0.020 * idl
        idle_head_y = math.sin(t_idle * 0.48 + 1.2) * 0.022 * idl
        idle_sh_l = math.sin(t_idle * 1.05) * 0.018 * idl
        idle_sh_r = math.sin(t_idle * 1.05 + 0.8) * 0.018 * idl

    # 2. Contacto firme de pies con el suelo al caminar (evita flotación/hundimiento!)
    if walk_amp > 0.0:
        stride_ang = abs(math.sin(walk_phase)) * walk_amp
        leg_h = 0.94 * (abs(r.scale.z) or 1.0)
        # Cuando las piernas se abren en zancada, la cadera baja levemente (1 - cos) para mantener el pie en el piso
        bob = -leg_h * (1.0 - math.cos(stride_ang * 0.62)) + abs(math.sin(walk_phase)) * 0.016
    else:
        bob = 0.0

    # Desplazamiento lateral de peso en marco local del personaje
    ca, sa = math.cos(yaw), math.sin(yaw)
    r.location = (loc[0] + weight_x * ca, loc[1] + weight_x * sa, loc[2] + bob)
    r.rotation_euler = (0.0, 0.0, yaw)
    r.keyframe_insert(data_path="location", frame=f)
    r.keyframe_insert(data_path="rotation_euler", frame=f)

    # 3. Respiración natural + inclinación viva del torso
    br = math.sin(breath_t * 2.15 + nm_seed)
    br_amp = 0.018 if idl > 0.0 else 0.022
    rig["torso"].rotation_euler = (
        torso_lean[0] + idle_torso_pitch + br * br_amp,
        torso_lean[1] + idle_torso_roll + math.sin(breath_t * 1.05 + nm_seed) * 0.014,
        torso_lean[2],
    )
    rig["torso"].scale = (1.0 - br * 0.009, 1.0 + br * 0.009, 1.0 + br * 0.012)
    rig["torso"].keyframe_insert(data_path="rotation_euler", frame=f)
    rig["torso"].keyframe_insert(data_path="scale", frame=f)

    # 4. Mirada 3D coherente (si hay look_target, calcula eye_look y seguimiento suave de cabeza)
    eff_head = (
        head_rot[0] + idle_head_x + br * 0.012,
        head_rot[1] + idle_head_y,
        head_rot[2] + idle_head_z,
    )
    eff_eye = eye_look
    if look_target is not None:
        eff_eye, eff_head = compute_eye_look(rig, loc, yaw, look_target, head_rot=eff_head, head_follow=head_follow)
    elif idl > 0.0 and eye_look == (0.0, 0.0):
        # Micro-movimiento ocular ocasional y discreto en reposo (sin parecer inquieto)
        sacc_cycle = (t_idle * 0.28) % 1.0
        if 0.68 <= sacc_cycle <= 0.80:
            eff_eye = (0.012 * idl * (1.0 if math.sin(t_idle) >= 0 else -1.0), 0.004 * idl)

    rig["head"].rotation_euler = eff_head
    rig["head"].keyframe_insert(data_path="rotation_euler", frame=f)

    # 5. Piernas + RODILLAS reales
    sw = math.sin(walk_phase) * walk_amp
    if seated:
        ll_rot = leg_l if leg_l else (-1.34, 0.0, -0.07)
        lr_rot = leg_r if leg_r else (-1.34, 0.0, 0.07)
        kl_rot = knee_l if knee_l else (1.32, 0.0, 0.0)
        kr_rot = knee_r if knee_r else (1.32, 0.0, 0.0)
    else:
        ll_rot = leg_l if leg_l else (sw - idle_knee_rest_l * 0.4, 0.0, 0.0)
        lr_rot = leg_r if leg_r else (-sw - idle_knee_rest_r * 0.4, 0.0, 0.0)
        kl_auto = max(0.0, math.sin(walk_phase + 0.9)) * walk_amp * 1.15 + idle_knee_rest_l
        kr_auto = max(0.0, math.sin(walk_phase + math.pi + 0.9)) * walk_amp * 1.15 + idle_knee_rest_r
        kl_rot = knee_l if knee_l else (kl_auto, 0.0, 0.0)
        kr_rot = knee_r if knee_r else (kr_auto, 0.0, 0.0)

    rig["ll"].rotation_euler = ll_rot
    rig["lr"].rotation_euler = lr_rot
    rig["kl"].rotation_euler = kl_rot
    rig["kr"].rotation_euler = kr_rot

    # 6. Brazos + CODOS reales (con ligera relajación de hombros en reposo)
    al_base = arm_l if arm_l else (-sw * 0.78 + br * 0.03, 0.05, 0.0)
    ar_base = arm_r if arm_r else (sw * 0.78 - br * 0.03, -0.05, 0.0)
    al_rot = (al_base[0] + idle_sh_l, al_base[1], al_base[2])
    ar_rot = (ar_base[0] + idle_sh_r, ar_base[1], ar_base[2])
    el_auto = (-0.22 - max(0.0, -al_rot[0]) * 0.35, 0.0, 0.0)
    er_auto = (-0.22 - max(0.0, -ar_rot[0]) * 0.35, 0.0, 0.0)
    rig["al"].rotation_euler = al_rot
    rig["ar"].rotation_euler = ar_rot
    rig["el"].rotation_euler = elbow_l if elbow_l else el_auto
    rig["er"].rotation_euler = elbow_r if elbow_r else er_auto

    for k in ("ll", "lr", "kl", "kr", "al", "ar", "el", "er"):
        rig[k].keyframe_insert(data_path="rotation_euler", frame=f)

    # 7. Parpadeo real (manual o natural espaciado por personaje)
    is_blink = bool(blink)
    if not is_blink and auto_blink:
        period = 96 + (abs(hash(r.name)) % 35)
        offset_f = abs(hash(r.name + "_blk")) % period
        is_blink = ((f + offset_f) % period) in (0, 1, 2)
    ez = 0.12 if is_blink else 1.0
    for e in rig["eyes"]:
        e.scale = (1.0, 1.0, ez)
        e.keyframe_insert(data_path="scale", frame=f)

    # 8. Pupilas móviles en paralelo (cero bizquera)
    lx = max(-0.034, min(0.034, eff_eye[0]))
    lz = max(-0.024, min(0.024, eff_eye[1]))
    for p_obj, pb in zip(rig["pupils"], rig["pupil_base"]):
        p_obj.location = (pb.x + lx, pb.y, pb.z + lz)
        p_obj.keyframe_insert(data_path="location", frame=f)

    # 9. Cejas expresivas (con limite fisico seguro en metros para nunca despegarse de la frente)
    bl_safe = max(-0.042, min(0.045, float(brow_lift)))
    for br_obj, bz in zip(rig["brows"], rig["brow_base_z"]):
        br_obj.location.z = bz + bl_safe
        br_obj.keyframe_insert(data_path="location", frame=f)

    # 10. Boca viva 2D (por forma exacta de fonema Rhubarb o talk_open)
    if rig["mouth"]:
        if mouth_shape is not None and mouth_shape in MOUTH_SHAPES_2D:
            mx, mz = MOUTH_SHAPES_2D[mouth_shape]
            rig["mouth"].scale = (mx, 1.0, mz)
        else:
            rig["mouth"].scale = (1.0 + talk_open * 0.25, 1.0, 1.0 + talk_open * 2.2)
        rig["mouth"].keyframe_insert(data_path="scale", frame=f)


pose_char = apply_living_frame
