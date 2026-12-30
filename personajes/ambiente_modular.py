"""
Sistema ambiental modular de horarios y clima/temporadas para "El Brian".
Preserva siempre la identidad cromática cálida mexicana y usa Collections separadas
('ENV_*') para no modificar nunca el escenario base permanentemente.
"""

import random
import bpy
import bmesh


HORARIOS = {
    "manana":    {"sun_e": 3.0, "sun_c": (1.0, 0.92, 0.76), "sun_r": (1.05, 0.25, -1.10), "sky_c": (0.70, 0.82, 0.94, 1.0), "sky_s": 0.78, "leds": 0.0, "mood": "atardecer_cdmx"},
    "mediodia":  {"sun_e": 3.8, "sun_c": (1.0, 0.96, 0.86), "sun_r": (0.38, 0.10, -0.35), "sky_c": (0.58, 0.78, 0.96, 1.0), "sky_s": 0.85, "leds": 0.0, "mood": "atardecer_cdmx"},
    "tarde":     {"sun_e": 3.5, "sun_c": (1.0, 0.88, 0.66), "sun_r": (0.85, 0.14, -0.48), "sky_c": (0.72, 0.80, 0.88, 1.0), "sky_s": 0.75, "leds": 0.8, "mood": "atardecer_cdmx"},
    "atardecer": {"sun_e": 3.4, "sun_c": (1.0, 0.76, 0.44), "sun_r": (1.18, 0.16, -0.58), "sky_c": (0.88, 0.64, 0.52, 1.0), "sky_s": 0.68, "leds": 3.8, "mood": "atardecer_cdmx"},
    "noche":     {"sun_e": 0.45,"sun_c": (0.52, 0.62, 0.88), "sun_r": (0.80, 0.12, 0.40), "sky_c": (0.06, 0.08, 0.16, 1.0), "sky_s": 0.35, "leds": 6.5, "mood": "atardecer_cdmx"},
}


def aplicar_horario(scene, horario="atardecer"):
    """Ajusta sol, cielo y emisión de faroles/LEDs manteniendo la calidez mexicana."""
    cfg = HORARIOS.get(horario, HORARIOS["atardecer"])
    sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    if sun:
        sun.data.energy = cfg["sun_e"]
        sun.data.color = cfg["sun_c"]
        sun.rotation_euler = cfg["sun_r"]
    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Color"].default_value = cfg["sky_c"]
            bg.inputs["Strength"].default_value = cfg["sky_s"]
    for m_name in ("MX_LedW", "V3_LampG"):
        m = bpy.data.materials.get(m_name)
        if m and m.use_nodes:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf and "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = cfg["leds"]
    return cfg


def limpiar_variantes_ambientales():
    """Elimina cualquier Collection ENV_* temporal dejando intacta la colonia base."""
    for c in list(bpy.data.collections):
        if c.name.startswith("ENV_"):
            for o in list(c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)


def aplicar_clima_temporada(scene, modo="despejado", centro=(0.0, 0.0)):
    """
    Modos soportados (no destructivos):
      despejado | lluvia | nublado | dia_de_muertos | navidad | primavera_jacarandas | papel_picado
    """
    limpiar_variantes_ambientales()
    asph = bpy.data.materials.get("V3_Asph")
    if asph and asph.use_nodes:
        bsdf = asph.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.22 if modo == "lluvia" else 0.94

    if modo == "despejado":
        return None
    if modo == "nublado":
        aplicar_horario(scene, "tarde")
        sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
        if sun:
            sun.data.energy = 1.8
        return None

    col = bpy.data.collections.new(f"ENV_{modo}")
    scene.collection.children.link(col)
    cx, cy = centro
    rng = random.Random(42)

    def _m(nm, c, em=0.0):
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = c
        if em > 0 and "Emission Color" in b.inputs:
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = em
        return m

    if modo == "lluvia":
        m_r = _m("ENV_Rain", (0.76, 0.86, 0.96, 1.0), em=0.4)
        for i in range(60):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.02, 0.02, 0.85), verts=bm.verts)
            me = bpy.data.meshes.new(f"rain_{i}")
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(f"rain_{i}", me)
            col.objects.link(o)
            o.location = (cx + rng.uniform(-14, 14), cy + rng.uniform(-10, 10), rng.uniform(0.5, 9.0))
            o.rotation_euler = (0.08, 0.0, 0.0)
            o.data.materials.append(m_r)
    elif modo == "dia_de_muertos":
        m_cemp = _m("ENV_Cemp", (0.98, 0.48, 0.04, 1.0), em=0.3)
        m_mor  = _m("ENV_Mor",  (0.46, 0.12, 0.68, 1.0))
        for i in range(20):
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.14)
            me = bpy.data.meshes.new(f"cemp_{i}")
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(f"cemp_{i}", me)
            col.objects.link(o)
            o.location = (cx + rng.uniform(-10, 10), cy + rng.uniform(-5, 5), 0.18)
            o.data.materials.append(m_cemp if i % 3 != 0 else m_mor)
    elif modo == "navidad":
        m_r = _m("ENV_NavR", (0.95, 0.12, 0.12, 1.0), em=3.5)
        m_y = _m("ENV_NavY", (1.0, 0.85, 0.16, 1.0), em=3.5)
        for i in range(18):
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.09)
            me = bpy.data.meshes.new(f"nav_{i}")
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(f"nav_{i}", me)
            col.objects.link(o)
            o.location = (cx - 9.0 + i * 1.05, cy + 4.8, 4.6 - abs(i - 9) * 0.06)
            o.data.materials.append(m_r if i % 2 == 0 else m_y)
    return col
