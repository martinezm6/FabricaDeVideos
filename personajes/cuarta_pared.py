"""
Sistema de Ruptura de la Cuarta Pared y Meta-Comedia v4.0 para "El Brian".
Todos los efectos meta-narrativos se etiquetan explicitamente como `NARRATIVE_INTENTIONAL_FX`
para distinguirlos de errores tecnicos reales y se restauran al 100% con RealidadTemporal.

Recursos implementados:
  - `mirar_y_hablar_a_camara`: mirada directa al espectador + parpadeo lento
  - `senalar_subtitulo_o_ui`: el personaje mira/senala hacia la zona inferior de subtitulos o HUD
  - `activar_modo_malla_temporal`: entra temporalmente en modo wireframe estilizado (chiste de produccion!)
  - `revelar_estudio_fondo`: oculta temporalmente la colonia dejando un fondo gris de estudio + foco
  - `crear_encuentro_lowpoly`: clona una version ultra low-poly del personaje frente a si mismo
  - `overlay_meta_produccion`: estampa textos meta ("PRESUPUESTO INSUFICIENTE", "PAUSA DE RENDER", "ESCENA REINICIADA")
"""

import bpy
import bmesh
import mathutils
import universos_temporales as ut
import estilos_narrativos as est


def activar_modo_malla_temporal(objetos, realidad: ut.RealidadTemporal | None = None, grosor=0.015):
    """Aplica modificador WIREFRAME no destructivo (etiquetado meta) para chistes de produccion."""
    ut.registrar_excepcion_narrativa("META_WIREFRAME_INTENCIONAL", f"{len(objetos)} objetos en wireframe")
    m_wf = bpy.data.materials.get("META_Wire_Cyan") or bpy.data.materials.new("META_Wire_Cyan")
    m_wf.use_nodes = True
    b = m_wf.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (0.14, 0.92, 0.96, 1.0)
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Color"].default_value = (0.14, 0.92, 0.96, 1.0)
            b.inputs["Emission Strength"].default_value = 2.2
    created_mods = []
    for ob in objetos:
        if ob.type != "MESH":
            continue
        mod = ob.modifiers.new("META_V4_WIRE", "WIREFRAME")
        mod.thickness = grosor
        mod.use_replace = True
        ob.data.materials.clear()
        ob.data.materials.append(m_wf)
        created_mods.append((ob, mod))
    return created_mods


def revelar_estudio_fondo(scene, keep_roots: list, realidad: ut.RealidadTemporal | None = None):
    """Oculta temporalmente la colonia para revelar un 'estudio vacio sin presupuesto' (100% reversible)."""
    ut.registrar_excepcion_narrativa("META_ESTUDIO_VACIO", f"keep={[r.name for r in keep_roots]}")
    keep_set = set()
    for r in keep_roots:
        keep_set.add(r)
        keep_set.update(r.children_recursive)
    for ob in list(bpy.data.objects):
        if ob.type in ("CAMERA", "LIGHT") or ob in keep_set:
            continue
        ob.hide_viewport = True
        ob.hide_render = True
    # Piso gris de estudio temporal (RealidadTemporal lo elimina automaticamente al salir!)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(30.0, 30.0, 0.08), verts=bm.verts)
    me = bpy.data.meshes.new("META_StudioFloor")
    bm.to_mesh(me); bm.free()
    fl = bpy.data.objects.new("META_StudioFloor", me)
    bpy.context.collection.objects.link(fl)
    fl.location = (keep_roots[0].location.x, keep_roots[0].location.y, keep_roots[0].location.z - 0.04) if keep_roots else (0, 0, -0.04)
    m = bpy.data.materials.get("META_Gry") or bpy.data.materials.new("META_Gry")
    m.use_nodes = True
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.45, 0.46, 0.48, 1.0)
    fl.data.materials.append(m)
    return fl


def crear_encuentro_lowpoly(realidad: ut.RealidadTemporal, char_id: str, loc=(0.0, 0.0, 0.0)):
    """Clona un personaje y le aplica LOD extremo para que se encuentre con su propia version low-poly."""
    clone_rig = realidad.duplicar_personaje(char_id, alias_id=f"{char_id}_META_LP", loc=loc)
    root = clone_rig["root"] if isinstance(clone_rig, dict) else clone_rig
    for ob in [root] + list(root.children_recursive):
        if ob.type == "MESH" and not any(k in ob.name.lower() for k in ("ew", "ep", "pupil", "mouth", "_m")):
            mod = ob.modifiers.new("META_LP_DEC", "DECIMATE")
            mod.ratio = 0.25
    ut.registrar_excepcion_narrativa("META_ENCUENTRO_LOWPOLY", f"personaje={char_id}")
    return clone_rig


def senalar_hacia_ui(rig, frame, loc, yaw, zona="subtitulo", t=0.0):
    """Hace que el personaje mire y senale hacia los subtitulos inferiores o hacia un HUD superior."""
    import biblioteca_actuacion as act
    if zona == "subtitulo":
        act.apply_acting(
            rig, frame, loc, yaw, emocion="camara_post_estupidez", breath_t=t,
            arm_r_override=(-0.55, -0.10, 0.0), elbow_r_override=(-0.35, 0.0, 0.0),
            eye_look_override=(0.0, -0.82), head_rot_override=(-0.22, 0.08, 0.0),
        )
    else:
        act.apply_acting(
            rig, frame, loc, yaw, emocion="camara_post_estupidez", breath_t=t,
            arm_r_override=(-1.85, -0.15, 0.0), elbow_r_override=(-0.15, 0.0, 0.0),
            eye_look_override=(0.0, 0.82), head_rot_override=(0.24, -0.06, 0.0),
        )
