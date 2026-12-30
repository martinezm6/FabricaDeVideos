"""
Modulo de LookDev cinematografico mexicano para Blender 5.3.1 (EEVEE Next + AgX).
REGLA DE TONO: Luz SIEMPRE alegre, luminosa y vibrante (nunca lugubre ni sepia oscura).
  - Sol brillante de tarde viva mexicana + cielo azul luminoso en sombras + colores vibrantes de barrio
  - Procedural Noise + Bump/Normal Mapping + Roughness Map (en piel, tela, cemento y barda)
  - Ambient Occlusion (ShaderNodeAmbientOcclusion multiplicado en Base Color)
  - Subsurface Scattering (SSS real en piel/orejas)
  - Soft Directional Shadows + Rim Light dorado + Emissive + Charco reflejante + AgX
"""

import math
import bpy


def upgrade_material_pbr(mat, kind="fabric"):
    """Enriquece cualquier material existente con AO, Procedural Noise, Roughness Map, Bump y SSS."""
    if not mat or not mat.use_nodes:
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return

    base_col = tuple(bsdf.inputs["Base Color"].default_value)
    base_rough = float(bsdf.inputs["Roughness"].default_value)
    base_metal = float(bsdf.inputs["Metallic"].default_value)

    # Coordenadas de objeto para ruido procedural consistente
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = {"skin": 28.0, "wall": 10.0, "concrete": 16.0, "fabric": 38.0}.get(kind, 24.0)
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])

    # Variacion sutil de color con Noise + Ambient Occlusion en esquinas
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.35 if kind in ("skin", "fabric") else 0.90
    ao.inputs["Color"].default_value = base_col

    col_var = nt.nodes.new("ShaderNodeMix")
    col_var.data_type = "RGBA"
    col_var.blend_type = "MULTIPLY"
    col_var.inputs["Factor"].default_value = 0.14 if kind in ("wall", "concrete") else 0.08
    nt.links.new(ao.outputs["Color"], col_var.inputs["A"])

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.25
    ramp_c.color_ramp.elements[0].color = (0.76, 0.72, 0.68, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.80
    ramp_c.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], col_var.inputs["B"])

    # Multiplica AO factor + boost de saturacion para colores vibrantes (nunca pastel/lavados bajo AgX)
    ao_mix = nt.nodes.new("ShaderNodeMix")
    ao_mix.data_type = "RGBA"
    ao_mix.blend_type = "MULTIPLY"
    ao_mix.inputs["Factor"].default_value = 0.55 if kind in ("wall", "concrete") else 0.42
    nt.links.new(col_var.outputs["Result"], ao_mix.inputs["A"])
    nt.links.new(ao.outputs["AO"], ao_mix.inputs["B"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.12 if kind == "skin" else 1.42
    hsv.inputs["Value"].default_value = 0.90
    nt.links.new(ao_mix.outputs["Result"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

    # Roughness Map procedural (nada se ve plastico plano)
    if base_metal < 0.5:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.25
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = max(0.32, base_rough - 0.18)
        mr.inputs["To Max"].default_value = min(0.98, base_rough + 0.12)
        nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Normal / Bump Mapping procedural
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = {"skin": 0.05, "wall": 0.34, "concrete": 0.28, "fabric": 0.12}.get(kind, 0.10)
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Subsurface Scattering (SSS) real en piel
    if kind == "skin":
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.24
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.035
        if "Subsurface Radius" in bsdf.inputs:
            bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.22)


def setup_mexican_lookdev(scene):
    """Configura luz ALEGRE y luminosa de tarde mexicana CDMX (~4:00 PM) + AgX vibrante + charco reflejante."""
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
    scene.view_settings.exposure = 0.05

    # Cielo de dia natural limpio (sin sobre-iluminar para no lavar colores)
    world = scene.world or bpy.data.worlds.new("W_MX_LookDev")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.90, 0.93, 0.96, 1.0)
    bg.inputs["Strength"].default_value = 0.42
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Limpia luces anteriores
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    # 1. Sol natural brillante de tarde mexicana (blanco calido limpio)
    bpy.ops.object.light_add(type="SUN", location=(7.0, -8.0, 8.5))
    sun = bpy.context.object
    sun.rotation_euler = (math.radians(46), math.radians(12), math.radians(36))
    sun.data.color = (1.0, 0.96, 0.88)
    sun.data.energy = 4.4
    sun.data.angle = math.radians(4.0)

    # 2. Relleno neutro controlado (mantiene contraste y saturacion viva)
    bpy.ops.object.light_add(type="AREA", location=(-4.5, -4.5, 4.0))
    fill = bpy.context.object
    fill.rotation_euler = (math.radians(55), 0.0, math.radians(-38))
    fill.data.color = (0.96, 0.97, 1.0)
    fill.data.energy = 45.0
    fill.data.size = 5.5

    # 3. Rim light dorado sutil por detras
    bpy.ops.object.light_add(type="AREA", location=(-2.0, 2.0, 3.2))
    rim = bpy.context.object
    rim.rotation_euler = (math.radians(-125), 0.0, math.radians(-20))
    rim.data.color = (1.0, 0.90, 0.72)
    rim.data.energy = 115.0
    rim.data.size = 3.2

    # 4. Foco emisivo calido colgado en la barda (Emissive + luz puntual suave)
    m_em = bpy.data.materials.new("MX_BulbEmissive")
    m_em.use_nodes = True
    bsdf = m_em.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.86, 0.52, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.80, 0.38, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 12.0
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09, location=(0.0, 2.38, 2.65))
    bpy.context.object.name = "MX_StreetBulb"
    bpy.context.object.data.materials.append(m_em)

    bpy.ops.object.light_add(type="POINT", location=(0.0, 2.25, 2.58))
    pt = bpy.context.object
    pt.data.color = (1.0, 0.78, 0.40)
    pt.data.energy = 45.0
    pt.data.shadow_soft_size = 0.25

    # 5. Charco reflejante en la banqueta (Glossy/Planar Reflection feel + water ripples)
    m_puddle = bpy.data.materials.new("MX_Puddle")
    m_puddle.use_nodes = True
    pnt = m_puddle.node_tree
    pbsdf = pnt.nodes.get("Principled BSDF")
    pbsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.18, 1.0)
    pbsdf.inputs["Roughness"].default_value = 0.04
    pbsdf.inputs["Metallic"].default_value = 0.15
    if "Coat Weight" in pbsdf.inputs:
        pbsdf.inputs["Coat Weight"].default_value = 1.0
        pbsdf.inputs["Coat Roughness"].default_value = 0.02
    wn = pnt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 18.0
    wb = pnt.nodes.new("ShaderNodeBump")
    wb.inputs["Strength"].default_value = 0.03
    pnt.links.new(wn.outputs["Fac"], wb.inputs["Height"])
    pnt.links.new(wb.outputs["Normal"], pbsdf.inputs["Normal"])

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.68, depth=0.006, location=(0.15, -0.95, 0.003))
    pud = bpy.context.object
    pud.name = "MX_Puddle"
    pud.scale = (1.45, 0.75, 1.0)
    pud.data.materials.append(m_puddle)
