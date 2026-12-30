"""
Compositor cinematografico nativo para Blender 5.3.1 (EEVEE Next):
  - Bloom suave en luces calidas (fogata, faroles, LEDs Escalade, signos FX)
  - Balance de color por mood (dia_cdmx / atardecer_cdmx / noche_fogata)
  - Viñeta cinematografica sutil en los bordes del cuadro (Multiply al 16%)
"""
import bpy


def setup_compositor_mx(scene, mood="atardecer_cdmx", bloom_strength=0.26, vignette=0.16):
    """Activa Compositor Blender 5.3+ con Bloom + ColorBalance + Viñeta sutil."""
    if hasattr(scene, "render") and hasattr(scene.render, "use_compositing"):
        scene.render.use_compositing = True

    old = bpy.data.node_groups.get("CompMX")
    if old:
        bpy.data.node_groups.remove(old)

    ng = bpy.data.node_groups.new("CompMX", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-520, 0)

    # 1. Glare / Bloom suave
    gl = ng.nodes.new("CompositorNodeGlare")
    gl.location = (-260, 0)
    if "Type" in gl.inputs:
        gl.inputs["Type"].default_value = "Bloom"
    if "Quality" in gl.inputs:
        gl.inputs["Quality"].default_value = "Medium"
    if "Threshold" in gl.inputs:
        gl.inputs["Threshold"].default_value = 1.05 if mood != "dia_cdmx" else 1.25
    if "Strength" in gl.inputs:
        gl.inputs["Strength"].default_value = bloom_strength
    if "Size" in gl.inputs:
        gl.inputs["Size"].default_value = 0.58

    # 2. Color Balance cinematografico (sockets RGBA Blender 5.3)
    cb = ng.nodes.new("CompositorNodeColorBalance")
    cb.location = (0, 0)
    if "Factor" in cb.inputs:
        cb.inputs["Factor"].default_value = 0.42
    if mood == "atardecer_cdmx":
        gain_v, lift_v = (1.05, 1.00, 0.93, 1.0), (0.98, 0.99, 1.02, 1.0)
    elif mood == "noche_fogata":
        gain_v, lift_v = (1.03, 0.98, 0.92, 1.0), (0.94, 0.96, 1.04, 1.0)
    else:
        gain_v, lift_v = (1.02, 1.01, 0.99, 1.0), (1.00, 1.00, 1.00, 1.0)
    for inp in cb.inputs:
        if inp.name == "Gain" and inp.type == "RGBA":
            inp.default_value = gain_v
        elif inp.name == "Lift" and inp.type == "RGBA":
            inp.default_value = lift_v

    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], cb.inputs["Image"])

    final_sock = cb.outputs["Image"]

    # 3. Viñeta cinematografica sutil (EllipseMask + Blur + Mix Multiply)
    if vignette > 0.0:
        try:
            mask = ng.nodes.new("CompositorNodeEllipseMask")
            mask.location = (-120, -260)
            mask.width = 0.82
            mask.height = 0.86
            blur = ng.nodes.new("CompositorNodeBlur")
            blur.location = (80, -260)
            if "Size" in blur.inputs:
                blur.inputs["Size"].default_value = (260, 260)
            mix = ng.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.location = (280, 0)
            mix.inputs["Factor"].default_value = vignette
            ng.links.new(mask.outputs["Mask"], blur.inputs["Image"])
            ng.links.new(cb.outputs["Image"], mix.inputs["A"])
            ng.links.new(blur.outputs["Image"], mix.inputs["B"])
            final_sock = mix.outputs["Result"]
        except Exception:
            final_sock = cb.outputs["Image"]

    out = ng.nodes.new("NodeGroupOutput")
    out.location = (520, 0)
    ng.links.new(final_sock, out.inputs["Image"])
    return True
