"""
Sistema de Realidades Temporales v3.0 para "El Brian" (Sección 3).

Permite crear realidades alternativas y anidadas (ej. REALIDAD -> SUEÑO -> PESADILLA ->
RECUERDO -> IMAGINACIÓN -> REALIDAD) modificando temporalmente personajes, escalas,
vestuarios, casas, escenarios, clima, iluminación, materiales, mallas y render SIN alterar
jamás `universo_canon.json` ni dejar residuos al salir (incluso si ocurre una excepción).

Uso recomendado (context manager seguro ante excepciones):
    import universos_temporales as ut
    with ut.RealidadTemporal("SUENO_BRIAN_01", seed=42) as r:
        r.duplicar_personaje("ElBrian", "ElBrian_Copia", loc=(-12, -4, 0.16))
        r.alterar_escala(brian_root, 1.35)
        ...
    # Al salir del bloque `with`, todo vuelve exactamente a la realidad anterior.
"""

from dataclasses import dataclass, field
import random
import bpy
import mathutils


# Pila global de realidades activas (soporta anidamiento arbitrario)
_STACK: list["RealidadTemporal"] = []
# Registro global de excepciones narrativas intencionales para auditoría
_NARRATIVE_EXCEPTIONS: list[dict] = []


def get_active_reality():
    return _STACK[-1] if _STACK else None


def get_stack_depth() -> int:
    return len(_STACK)


def registrar_excepcion_narrativa(codigo: str, descripcion: str, toma: str = "") -> dict:
    entry = {
        "realidad": _STACK[-1].nombre if _STACK else "REALIDAD",
        "toma": toma,
        "codigo": codigo,
        "descripcion": descripcion,
    }
    _NARRATIVE_EXCEPTIONS.append(entry)
    return entry


def get_excepciones_narrativas(clear: bool = False) -> list[dict]:
    res = list(_NARRATIVE_EXCEPTIONS)
    if clear:
        _NARRATIVE_EXCEPTIONS.clear()
    return res


def _snapshot_scene(scene):
    """Captura una instantánea completa y restaurable del estado actual de la escena Blender."""
    snap = {
        "objects": {},
        "object_names": set(bpy.data.objects.keys()),
        "collection_names": set(bpy.data.collections.keys()),
        "mesh_names": set(bpy.data.meshes.keys()),
        "material_names": set(bpy.data.materials.keys()),
        "light_names": set(bpy.data.lights.keys()),
        "camera_names": set(bpy.data.cameras.keys()),
        "node_group_names": set(bpy.data.node_groups.keys()),
        "materials_state": {},
        "lights_state": {},
        "render": {},
        "world": {},
        "active_camera": scene.camera.name if scene.camera else None,
        "comp_group": scene.compositing_node_group.name if getattr(scene, "compositing_node_group", None) else None,
        "use_compositing": getattr(scene.render, "use_compositing", False),
        "rng_state": random.getstate(),
    }

    # 1. Objetos: transformaciones, visibilidad, malla, materiales por slot y modificadores
    for ob in bpy.data.objects:
        mats = []
        if ob.type == "MESH" and ob.data is not None:
            mats = [m.name if m else None for m in ob.data.materials]
        mods = [
            {
                "name": md.name,
                "show_viewport": md.show_viewport,
                "show_render": md.show_render,
            }
            for md in ob.modifiers
        ]
        snap["objects"][ob.name] = {
            "loc": tuple(ob.location),
            "rot": tuple(ob.rotation_euler),
            "scale": tuple(ob.scale),
            "hv": bool(ob.hide_viewport),
            "hr": bool(ob.hide_render),
            "data_name": ob.data.name if ob.data else None,
            "data_type": ob.type,
            "mats": mats,
            "mods": mods,
            "parent": ob.parent.name if ob.parent else None,
        }

    # 2. Materiales: parámetros Principled BSDF (color, roughness, metallic, emission) + smooth/flat
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                st = {
                    "base": tuple(bsdf.inputs["Base Color"].default_value),
                    "rough": float(bsdf.inputs["Roughness"].default_value),
                    "met": float(bsdf.inputs["Metallic"].default_value),
                }
                if "Emission Strength" in bsdf.inputs:
                    st["em_str"] = float(bsdf.inputs["Emission Strength"].default_value)
                if "Emission Color" in bsdf.inputs:
                    st["em_col"] = tuple(bsdf.inputs["Emission Color"].default_value)
                snap["materials_state"][m.name] = st

    # 3. Luces
    for lt in bpy.data.lights:
        snap["lights_state"][lt.name] = {
            "energy": float(lt.energy),
            "color": tuple(lt.color),
            "use_shadow": bool(getattr(lt, "use_shadow", True)),
        }

    # 4. Mundo
    if scene.world and scene.world.use_nodes and scene.world.node_tree:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            snap["world"]["bg_color"] = tuple(bg.inputs["Color"].default_value)
            snap["world"]["bg_strength"] = float(bg.inputs["Strength"].default_value)
        snap["world"]["name"] = scene.world.name

    # 5. Render & Color Management
    r = scene.render
    snap["render"] = {
        "rx": int(r.resolution_x),
        "ry": int(r.resolution_y),
        "res_pct": int(r.resolution_percentage),
        "fps": int(r.fps),
        "use_motion_blur": bool(r.use_motion_blur),
        "motion_blur_shutter": float(r.motion_blur_shutter),
        "filter_size": float(r.filter_size),
        "taa_samples": int(scene.eevee.taa_render_samples) if hasattr(scene, "eevee") else 16,
        "use_gtao": bool(getattr(scene.eevee, "use_gtao", True)) if hasattr(scene, "eevee") else True,
        "view_transform": str(scene.view_settings.view_transform),
        "look": str(scene.view_settings.look),
        "exposure": float(scene.view_settings.exposure),
        "gamma": float(scene.view_settings.gamma),
        "use_freestyle": bool(getattr(r, "use_freestyle", False)),
    }
    return snap


def _restore_scene(scene, snap, wardrobed_roots: list[str], extra_collections: list[str]):
    """Restaura con precisión quirúrgica la escena al estado capturado en `snap`."""
    # 0. Restaurar vestuarios modificados temporalmente (antes de borrar objetos nuevos)
    try:
        import variantes_ropa as vropa
        for rname in wardrobed_roots:
            rob = bpy.data.objects.get(rname)
            if rob is not None:
                vropa.restaurar_ropa_base(rob)
    except Exception:
        pass

    # 1. Eliminar objetos creados dentro de la realidad temporal
    new_objs = [bpy.data.objects[n] for n in list(bpy.data.objects.keys()) if n not in snap["object_names"]]
    for ob in new_objs:
        try:
            bpy.data.objects.remove(ob, do_unlink=True)
        except Exception:
            pass

    # 2. Eliminar colecciones temporales creadas dentro de la realidad
    for cname in list(bpy.data.collections.keys()):
        if cname not in snap["collection_names"] or cname in extra_collections:
            col = bpy.data.collections.get(cname)
            if col is not None:
                try:
                    for o in list(col.objects):
                        if o.name not in snap["object_names"]:
                            bpy.data.objects.remove(o, do_unlink=True)
                    bpy.data.collections.remove(col)
                except Exception:
                    pass

    # 3. Restaurar objetos originales (malla, modificadores, transformaciones, visibilidad, materiales)
    for oname, st in snap["objects"].items():
        ob = bpy.data.objects.get(oname)
        if ob is None:
            continue
        # Restaurar malla original si se sustituyó por un LOD temporal
        if st["data_type"] == "MESH" and st["data_name"]:
            orig_me = bpy.data.meshes.get(st["data_name"])
            if orig_me is not None and ob.data != orig_me:
                ob.data = orig_me
        # Eliminar modificadores añadidos temporalmente y restaurar estado de los originales
        orig_mod_map = {m["name"]: m for m in st["mods"]}
        for md in list(ob.modifiers):
            if md.name not in orig_mod_map:
                ob.modifiers.remove(md)
            else:
                md.show_viewport = orig_mod_map[md.name]["show_viewport"]
                md.show_render = orig_mod_map[md.name]["show_render"]
        # Restaurar materiales por slot
        if ob.type == "MESH" and ob.data is not None and st["mats"]:
            ob.data.materials.clear()
            for mname in st["mats"]:
                mat = bpy.data.materials.get(mname) if mname else None
                ob.data.materials.append(mat)
        ob.location = st["loc"]
        ob.rotation_euler = st["rot"]
        ob.scale = st["scale"]
        ob.hide_viewport = st["hv"]
        ob.hide_render = st["hr"]

    # 4. Restaurar materiales originales (Principled BSDF)
    for mname, mst in snap["materials_state"].items():
        m = bpy.data.materials.get(mname)
        if m and m.use_nodes and m.node_tree:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = mst["base"]
                bsdf.inputs["Roughness"].default_value = mst["rough"]
                bsdf.inputs["Metallic"].default_value = mst["met"]
                if "em_str" in mst and "Emission Strength" in bsdf.inputs:
                    bsdf.inputs["Emission Strength"].default_value = mst["em_str"]
                if "em_col" in mst and "Emission Color" in bsdf.inputs:
                    bsdf.inputs["Emission Color"].default_value = mst["em_col"]

    # 5. Restaurar luces originales
    for lname, lst in snap["lights_state"].items():
        lt = bpy.data.lights.get(lname)
        if lt:
            lt.energy = lst["energy"]
            lt.color = lst["color"]
            if hasattr(lt, "use_shadow"):
                lt.use_shadow = lst["use_shadow"]

    # 6. Restaurar mundo
    wname = snap["world"].get("name")
    if wname and bpy.data.worlds.get(wname):
        scene.world = bpy.data.worlds[wname]
        if scene.world.use_nodes and scene.world.node_tree:
            bg = scene.world.node_tree.nodes.get("Background")
            if bg and "bg_color" in snap["world"]:
                bg.inputs["Color"].default_value = snap["world"]["bg_color"]
                bg.inputs["Strength"].default_value = snap["world"]["bg_strength"]

    # 7. Restaurar cámara y compositor
    if snap["active_camera"] and bpy.data.objects.get(snap["active_camera"]):
        scene.camera = bpy.data.objects[snap["active_camera"]]
    if hasattr(scene.render, "use_compositing"):
        scene.render.use_compositing = snap["use_compositing"]
    cg_name = snap["comp_group"]
    if cg_name and bpy.data.node_groups.get(cg_name):
        scene.compositing_node_group = bpy.data.node_groups[cg_name]
    elif cg_name is None:
        scene.compositing_node_group = None

    # 8. Restaurar configuración de render y gestión de color
    rs = snap["render"]
    r = scene.render
    r.resolution_x = rs["rx"]
    r.resolution_y = rs["ry"]
    r.resolution_percentage = rs["res_pct"]
    r.fps = rs["fps"]
    r.use_motion_blur = rs["use_motion_blur"]
    r.motion_blur_shutter = rs["motion_blur_shutter"]
    r.filter_size = rs["filter_size"]
    if hasattr(r, "use_freestyle"):
        r.use_freestyle = rs["use_freestyle"]
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = rs["taa_samples"]
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = rs["use_gtao"]
    try:
        scene.view_settings.view_transform = rs["view_transform"]
        scene.view_settings.look = rs["look"]
    except Exception:
        pass
    scene.view_settings.exposure = rs["exposure"]
    scene.view_settings.gamma = rs["gamma"]

    # 9. Limpiar data-blocks huérfanos creados durante la realidad temporal (control de memoria!)
    for coll, orig_names in (
        (bpy.data.meshes, snap["mesh_names"]),
        (bpy.data.materials, snap["material_names"]),
        (bpy.data.lights, snap["light_names"]),
        (bpy.data.cameras, snap["camera_names"]),
        (bpy.data.node_groups, snap["node_group_names"]),
    ):
        for nm in list(coll.keys()):
            if nm not in orig_names:
                db = coll.get(nm)
                if db is not None and db.users == 0:
                    try:
                        coll.remove(db)
                    except Exception:
                        pass

    random.setstate(snap["rng_state"])
    bpy.context.view_layer.update()


class RealidadTemporal:
    """
    Context manager anidado y seguro ante excepciones que aísla cualquier modificación
    visual, geométrica, espacial o de personajes sin tocar el canon oficial.
    """

    def __init__(self, nombre: str, scene=None, seed: int | None = None, descripcion: str = ""):
        self.nombre = nombre
        self.scene = scene or bpy.context.scene
        self.seed = seed
        self.descripcion = descripcion
        self._snap = None
        self._wardrobed_roots: list[str] = []
        self._extra_collections: list[str] = []
        self._clones: dict[str, dict] = {}
        self.active = False

    def __enter__(self) -> "RealidadTemporal":
        self._snap = _snapshot_scene(self.scene)
        if self.seed is not None:
            random.seed(self.seed)
        _STACK.append(self)
        self.active = True
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Siempre restaura incluso si hubo una excepción dentro del bloque!
        try:
            _restore_scene(self.scene, self._snap, self._wardrobed_roots, self._extra_collections)
        finally:
            if self in _STACK:
                _STACK.remove(self)
            self.active = False
        return False  # No ocultar la excepción al llamador, pero garantizar restauración 100%

    # --- Helpers de manipulación temporal (nunca tocan universo_canon.json) ---

    def duplicar_personaje(self, char_id: str, alias_id: str, loc=(0.0, 0.0, 0.0), scale_mult: float = 1.0, do_rig: bool = True):
        """
        Crea una copia independiente y riggeable de un personaje con identificador temporal `alias_id`
        (ej. copias mentales de Brian o duplicados en un sueño). Se elimina automáticamente al salir.
        """
        import estudio_showcase as est
        # Construir temporalmente y renombrar su jerarquía para evitar colisiones con el original
        existing = set(bpy.data.objects.keys())
        # Si ya existe un objeto llamado char_id, ocultarlo momentáneamente de colisiones por nombre
        orig_ob = bpy.data.objects.get(char_id)
        temp_rename = None
        if orig_ob is not None:
            temp_rename = f"__HOLD_{char_id}"
            orig_ob.name = temp_rename
            for ch in orig_ob.children_recursive:
                if ch.name.startswith(f"{char_id}_"):
                    ch.name = f"__HOLD_{ch.name}"

        try:
            built = est.build_single_human(char_id, loc=loc, do_rig=False)
            # Renombrar el clon a alias_id antes de aplicar rig_vivo!
            built.name = alias_id
            for ch in list(built.children_recursive):
                if ch.name.startswith(f"{char_id}_"):
                    ch.name = f"{alias_id}_{ch.name[len(char_id)+1:]}"
            if abs(scale_mult - 1.0) > 1e-4:
                built.scale = (built.scale.x * scale_mult, built.scale.y * scale_mult, built.scale.z * scale_mult)
            if do_rig:
                import rig_vivo
                res = rig_vivo.rig_vivo(built)
            else:
                res = built
        finally:
            # Restaurar nombres originales del personaje real
            if orig_ob is not None and temp_rename:
                orig_ob.name = char_id
                for ch in orig_ob.children_recursive:
                    if ch.name.startswith(f"__HOLD_{char_id}_"):
                        ch.name = ch.name[len("__HOLD_"):]

        self._clones[alias_id] = res
        registrar_excepcion_narrativa("TEMP_CLONE", f"Clon temporal '{alias_id}' de '{char_id}'")
        return res

    def alterar_escala(self, obj_or_rig, factor_xyz):
        ob = obj_or_rig["root"] if isinstance(obj_or_rig, dict) else obj_or_rig
        if isinstance(factor_xyz, (int, float)):
            fx = fy = fz = float(factor_xyz)
        else:
            fx, fy, fz = factor_xyz
        ob.scale = (ob.scale.x * fx, ob.scale.y * fy, ob.scale.z * fz)
        registrar_excepcion_narrativa("TEMP_SCALE", f"Escala temporal x({fx:.2f},{fy:.2f},{fz:.2f}) en {ob.name}")

    def alterar_vestuario(self, obj_or_rig, variante: str, sin_gorra=None, equipo=None):
        import variantes_ropa as vropa
        ob = obj_or_rig["root"] if isinstance(obj_or_rig, dict) else obj_or_rig
        vropa.aplicar_variante_ropa(ob, variante=variante, sin_gorra=sin_gorra, equipo=equipo)
        if ob.name not in self._wardrobed_roots:
            self._wardrobed_roots.append(ob.name)

    def alterar_edificio(self, prefix: str, dz: float = 0.0, scale_z: float = 1.0, rot_z: float = 0.0):
        """Eleva (casas flotando) o estira verticalmente (pesadilla) edificios por prefijo."""
        count = 0
        for ob in bpy.data.objects:
            if ob.name.startswith(prefix) and ob.parent is None:
                ob.location.z += dz
                ob.scale.z *= scale_z
                ob.rotation_euler.z += rot_z
                count += 1
        registrar_excepcion_narrativa("TEMP_BUILDING", f"Alterados {count} edificios '{prefix}' (dz={dz}, sz={scale_z})")
        return count

    def alterar_clima_y_hora(self, horario: str | None = None, clima: str | None = None, centro=(0.0, 0.0)):
        import ambiente_modular as am
        if horario:
            am.aplicar_horario(self.scene, horario)
        if clima:
            col = am.aplicar_clima_temporada(self.scene, clima, centro=centro)
            if col is not None:
                self._extra_collections.append(col.name)
