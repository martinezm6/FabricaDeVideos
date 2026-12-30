"""
Rig cuadrúpedo UNIVERSAL para TODOS los animales de la serie "El Brian":
  - Tyson (pitbull) y La Princesa (chihuahua) de build_nuevos_5.py
  - Perros callejeros (ElFlaco, ElGuero, ElPrieto, ElChaparro, Solovino, Prieto) de build_perros_y_gatos.py
  - Gatos (ElMicho, LaManchitas) de build_perros_y_gatos.py
  - Rata de barrio (Rata_Barrio) de build_extras_bichos.py

Crea pivotes en la parte superior de cada pata (hombros/caderas), cabeza y cola
para lograr una caminata cuadrúpeda real en diagonal (trote/paso) sin rebotar.
"""

import math
import bpy


def _attach_local(parent_obj, pname, piv_loc, child_objs):
    p = bpy.data.objects.new(pname, None)
    bpy.context.collection.objects.link(p)
    p.parent = parent_obj
    p.location = piv_loc
    px, py, pz = piv_loc
    for ob in child_objs:
        if ob is None or ob.parent != parent_obj:
            continue
        ob.parent = p
        ob.matrix_parent_inverse.identity()
        ob.location = (ob.location.x - px, ob.location.y - py, ob.location.z - pz)
    return p


def rig_animal(root):
    """Convierte cualquier perro, gato o rata en un rig cuadrúpedo articulado."""
    nm = root.name
    children = [o for o in bpy.data.objects if o.parent == root]

    leg_objs = [o for o in children if "_leg_" in o.name]
    paw_objs = [o for o in children if "_paw_" in o.name]

    # Agrupar cada pata con su patita/paw más cercana (si existe)
    legs = {}
    for leg in leg_objs:
        lx, ly, lz = leg.location.x, leg.location.y, leg.location.z
        key = ("F" if ly < 0 else "B") + ("L" if lx < 0 else "R")
        group = [leg]
        for paw in paw_objs:
            if abs(paw.location.x - lx) < 0.06 and abs(paw.location.y - ly) < 0.06:
                group.append(paw)
        # Pivote en la parte SUPERIOR de la pata (unión con el cuerpo)
        half_h = (leg.dimensions.z / (abs(root.scale.z) or 1.0)) * 0.48
        piv_loc = (lx, ly, lz + half_h)
        legs[key] = _attach_local(root, f"{nm}_pLeg_{key}", piv_loc, group)

    # Cabeza (cuello)
    head_keys = ("_head", "_snout", "_nose", "_earL", "_earR", "_eL", "_eR", "_eyeL", "_eyeR", "_browL", "_browR")
    head_children = [o for o in children if any(o.name.endswith(k) for k in head_keys) and o.parent == root]
    head_obj = next((o for o in head_children if o.name.endswith("_head")), None)
    p_head = None
    if head_obj:
        # Pivote un poco atrás y abajo del centro de la cabeza (base del cuello)
        piv_h = (head_obj.location.x, head_obj.location.y + 0.10, head_obj.location.z - 0.06)
        p_head = _attach_local(root, f"{nm}_pHead", piv_h, head_children)

    # Cola (uno o dos segmentos, p.ej. rata tiene _tail1 y _tail2)
    tail_children = [o for o in children if ("_tail" in o.name) and o.parent == root]
    p_tail = None
    if tail_children:
        t0 = sorted(tail_children, key=lambda o: o.location.y)[0]
        piv_t = (t0.location.x, t0.location.y - 0.05, t0.location.z - 0.04)
        p_tail = _attach_local(root, f"{nm}_pTail", piv_t, tail_children)

    return {
        "root": root,
        "name": nm,
        "legs": legs,
        "p_head": p_head,
        "p_tail": p_tail,
    }


def apply_animal_walk(
    rig,
    frame,
    loc,
    yaw=0.0,
    walk_phase=0.0,
    walking=True,
    stride=0.48,
    body_bob=0.014,
    tail_wag=0.38,
    head_rot=(0.0, 0.0, 0.0),
    tail_rot_base=(0.0, 0.0, 0.0),
):
    """
    Aplica una caminata cuadrúpeda natural en diagonal (FL+BR opuesto a FR+BL).
    - walking=True: balanceo real de 4 patas + sutil vaivén de cadera + movimiento de cola.
    - walking=False: postura firme en reposo con respiración mínima y movimiento suave de cola/cabeza.
    """
    root = rig["root"]
    x, y, z = loc

    if walking:
        s = math.sin(walk_phase)
        c = math.cos(walk_phase)
        # Rebote mínimo realista (NO saltando): solo al transferir peso en cada paso
        bob = abs(s) * body_bob
        roll = s * 0.032
        pitch = c * 0.018
        leg_angles = {
            "FL": s * stride,
            "BR": s * stride,
            "FR": -s * stride,
            "BL": -s * stride,
        }
        wag = math.sin(walk_phase * 1.45) * tail_wag
        head_nod = abs(c) * 0.045
    else:
        bob = math.sin(walk_phase * 0.5) * 0.004
        roll = 0.0
        pitch = 0.0
        leg_angles = {"FL": 0.0, "BR": 0.0, "FR": 0.0, "BL": 0.0}
        wag = math.sin(walk_phase * 0.9) * (tail_wag * 0.55)
        head_nod = math.sin(walk_phase * 0.45) * 0.025

    root.location = (x, y, z + bob)
    root.rotation_euler = (pitch, roll, yaw)
    root.keyframe_insert(data_path="location", frame=frame)
    root.keyframe_insert(data_path="rotation_euler", frame=frame)

    for key, p_leg in rig["legs"].items():
        p_leg.rotation_euler = (leg_angles.get(key, 0.0), 0.0, 0.0)
        p_leg.keyframe_insert(data_path="rotation_euler", frame=frame)

    if rig["p_head"]:
        hx, hy, hz = head_rot
        rig["p_head"].rotation_euler = (hx + head_nod, hy, hz)
        rig["p_head"].keyframe_insert(data_path="rotation_euler", frame=frame)

    if rig["p_tail"]:
        tx, ty, tz = tail_rot_base
        rig["p_tail"].rotation_euler = (tx, ty, tz + wag)
        rig["p_tail"].keyframe_insert(data_path="rotation_euler", frame=frame)


def apply_animal_action(rig, frame, loc, yaw=0.0, action="reposo", phase=0.0, orbit_center=None, orbit_radius=0.95):
    """
    Acciones reutilizables para perros, gatos y rata (100% compatible con rig_animal):
      caminar | reposo | sentarse | acostarse | levantarse | mirar_sonido |
      inclinar_cabeza | olfatear | mover_cola | estirarse | dormir | rodear_personaje
    """
    root = rig["root"]
    x, y, z = loc
    if action == "caminar":
        apply_animal_walk(rig, frame, loc, yaw=yaw, walk_phase=phase, walking=True)
        return
    if action == "rodear_personaje" and orbit_center is not None:
        ox = orbit_center[0] + math.cos(phase * 0.25) * orbit_radius
        oy = orbit_center[1] + math.sin(phase * 0.25) * orbit_radius
        oyaw = phase * 0.25 + math.pi
        apply_animal_walk(rig, frame, (ox, oy, z), yaw=oyaw, walk_phase=phase * 1.4, walking=True)
        return

    pitch, roll, dz = 0.0, 0.0, 0.0
    leg_angles = {"FL": 0.0, "FR": 0.0, "BL": 0.0, "BR": 0.0}
    head_rot = (0.0, 0.0, 0.0)
    tail_wag = math.sin(phase * 1.2) * 0.22

    if action == "sentarse":
        pitch, dz = 0.36, -0.09
        leg_angles = {"FL": -0.25, "FR": -0.25, "BL": -1.05, "BR": -1.05}
        head_rot = (-0.28, 0.0, 0.0)
    elif action == "acostarse":
        dz = -0.18
        leg_angles = {"FL": -1.25, "FR": -1.25, "BL": 1.25, "BR": 1.25}
        head_rot = (0.08, 0.0, 0.0)
        tail_wag *= 0.3
    elif action == "dormir":
        dz = -0.19
        leg_angles = {"FL": -1.30, "FR": -1.30, "BL": 1.30, "BR": 1.30}
        head_rot = (-0.22, 0.25, 0.18)
        tail_wag = 0.0
    elif action == "levantarse":
        u = max(0.0, min(1.0, phase))
        dz = -0.18 * (1.0 - u)
        ang = -1.20 * (1.0 - u)
        leg_angles = {"FL": ang, "FR": ang, "BL": -ang, "BR": -ang}
    elif action == "mirar_sonido":
        head_rot = (0.14, 0.0, 0.42)
        tail_wag = 0.08
    elif action == "inclinar_cabeza":
        head_rot = (0.06, 0.34, 0.08)
        tail_wag = math.sin(phase * 1.6) * 0.28
    elif action == "olfatear":
        pitch = -0.16
        head_rot = (-0.42 + math.sin(phase * 3.0) * 0.08, 0.0, math.sin(phase * 1.5) * 0.22)
        tail_wag = math.sin(phase * 2.2) * 0.32
    elif action == "mover_cola":
        tail_wag = math.sin(phase * 3.4) * 0.65
        head_rot = (0.08, 0.0, 0.0)
    elif action == "estirarse":
        pitch, dz = -0.26, -0.05
        leg_angles = {"FL": -0.78, "FR": -0.78, "BL": 0.35, "BR": 0.35}
        head_rot = (0.28, 0.0, 0.0)

    root.location = (x, y, z + dz)
    root.rotation_euler = (pitch, roll, yaw)
    root.keyframe_insert(data_path="location", frame=frame)
    root.keyframe_insert(data_path="rotation_euler", frame=frame)
    for k, p_leg in rig["legs"].items():
        p_leg.rotation_euler = (leg_angles.get(k, 0.0), 0.0, 0.0)
        p_leg.keyframe_insert(data_path="rotation_euler", frame=frame)
    if rig["p_head"]:
        rig["p_head"].rotation_euler = head_rot
        rig["p_head"].keyframe_insert(data_path="rotation_euler", frame=frame)
    if rig["p_tail"]:
        rig["p_tail"].rotation_euler = (0.0, 0.0, tail_wag)
        rig["p_tail"].keyframe_insert(data_path="rotation_euler", frame=frame)


pose_animal = apply_animal_action
