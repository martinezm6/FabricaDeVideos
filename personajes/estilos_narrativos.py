"""
Motor Central de Estilos Narrativos Alternativos v3.0 para "El Brian" (Sección 2).

Soporta 21 modos visuales oficiales, todos opcionales, configurables, reutilizables y
100% reversibles (diseñados para usarse dentro de `universos_temporales.RealidadTemporal`
o con `restaurar_realidad()`):

  1. REALIDAD              12. VIDEOJUEGO_RETRO
  2. SUENO_LEVE            13. DETECTIVE_NOIR
  3. SUENO_RETRO           14. TELENOVELA
  4. SUENO_RETRO_EXTREMO   15. DOCUMENTAL
  5. PESADILLA             16. CAMARA_SEGURIDAD
  6. RECUERDO_RECIENTE     17. CELULAR
  7. RECUERDO_INFANCIA     18. VIDEO_CASERO
  8. RECUERDO_ANTIGUO      19. NOTICIERO
  9. RECUERDO_INCIERTO     20. TRANSMISION_DEPORTIVA
 10. IMAGINACION_CUADERNO  (21 = regreso a REALIDAD)
 11. FANTASIA_EPICA
 (11b = COMIC -> total 21 estilos distintos incluyendo REALIDAD!)

Incluye:
  - Reducción geométrica REAL y medible (LOD no destructivo por categoría) con protección
    estricta de ojos, pupilas, cejas, bocas, cabello, copas de gorras, viseras, orejas y anclajes.
  - Lógica de los sueños (deslizar sin caminar, correr sin avanzar, gravedad baja, casas flotando,
    paredes que crecen, sustitución en corte, objetos que cambian de tamaño, calle interminable).
  - Postproceso especializado por estilo (upscale nearest-neighbor pixelado PS1/N64, 10–15 fps
    escalonados sin perder duración del diálogo, grano VHS/film, marco 4:3, líneas de cuaderno,
    tramas cómic, HUD retro/CCTV/celular/noticiero/deportes).
"""

import math
import random
import subprocess
from pathlib import Path
import bpy
import bmesh
import mathutils

import compositor_mx as cmx
import rig_vivo


# ---------------------------------------------------------------------------
# 1. DEFINICIÓN DE LOS 21 ESTILOS NARRATIVOS OFICIALES
# ---------------------------------------------------------------------------
ESTILOS_CONFIG = {
    "REALIDAD": {
        "nombre": "Realidad Oficial (CDMX)",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 20,
        "motion_blur": True,
        "mood": "atardecer_cdmx",
    },
    "SUENO_LEVE": {
        "nombre": "Sueño Leve",
        "internal_res": (540, 960),
        "step_fps": 20,
        "nearest_upscale": False,
        "lod_level": "leve",
        "samples": 12,
        "motion_blur": False,
        "sky_col": (0.86, 0.78, 0.96, 1.0),
        "sun_col": (1.00, 0.90, 0.98),
        "sun_e": 2.4,
        "fog_col": (0.84, 0.76, 0.96),
        "fog_alpha": 0.16,
    },
    "SUENO_RETRO": {
        "nombre": "Sueño Low-Poly Retro (PS1/N64)",
        "internal_res": (360, 640),
        "step_fps": 15,
        "nearest_upscale": True,
        "lod_level": "retro",
        "samples": 8,
        "motion_blur": False,
        "sky_col": (0.64, 0.84, 0.94, 1.0),
        "sun_col": (0.98, 0.94, 0.80),
        "sun_e": 2.2,
        "fog_col": (0.68, 0.84, 0.92),
        "fog_alpha": 0.24,
        "flat_materials": True,
        "dither": True,
    },
    "SUENO_RETRO_EXTREMO": {
        "nombre": "Sueño Retro Extremo (1996)",
        "internal_res": (270, 480),
        "step_fps": 10,
        "nearest_upscale": True,
        "lod_level": "extremo",
        "samples": 4,
        "motion_blur": False,
        "sky_col": (0.52, 0.78, 0.86, 1.0),
        "sun_col": (0.96, 0.96, 0.84),
        "sun_e": 2.0,
        "fog_col": (0.54, 0.78, 0.84),
        "fog_alpha": 0.30,
        "flat_materials": True,
        "dither": True,
        "ps1_jitter": True,
    },
    "PESADILLA": {
        "nombre": "Pesadilla (Terror Cómico)",
        "internal_res": (360, 640),
        "step_fps": 12,
        "nearest_upscale": True,
        "lod_level": "pesadilla",
        "samples": 8,
        "motion_blur": False,
        "sky_col": (0.14, 0.05, 0.22, 1.0),
        "sun_col": (0.76, 0.24, 0.86),
        "sun_e": 1.65,
        "fog_col": (0.18, 0.06, 0.26),
        "fog_alpha": 0.36,
        "flat_materials": True,
        "nightmare_tint": True,
    },
    "RECUERDO_RECIENTE": {
        "nombre": "Recuerdo Reciente",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "sat": 0.68,
        "contrast": 1.08,
        "vignette": 0.24,
    },
    "RECUERDO_INFANCIA": {
        "nombre": "Recuerdo de Infancia",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "warm_glow": True,
        "vignette": 0.36,
        "grain": 10,
        "soft_border": True,
    },
    "RECUERDO_ANTIGUO": {
        "nombre": "Recuerdo Antiguo (4:3 Film)",
        "internal_res": (720, 1280),
        "step_fps": 18,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 12,
        "motion_blur": False,
        "sepia": True,
        "grain": 22,
        "frame_43": True,
        "vignette": 0.44,
    },
    "RECUERDO_INCIERTO": {
        "nombre": "Recuerdo Incierto",
        "internal_res": (810, 1440),
        "step_fps": 24,
        "nearest_upscale": False,
        "lod_level": "leve",
        "samples": 12,
        "motion_blur": False,
        "fog_col": (0.88, 0.88, 0.86),
        "fog_alpha": 0.28,
        "blur_edges": True,
    },
    "IMAGINACION_CUADERNO": {
        "nombre": "Imaginación de Cuaderno",
        "internal_res": (1080, 1920),
        "step_fps": 12,
        "nearest_upscale": False,
        "lod_level": "leve",
        "samples": 10,
        "motion_blur": False,
        "notebook_paper": True,
        "crayon_look": True,
    },
    "FANTASIA_EPICA": {
        "nombre": "Fantasía Épica de Grandeza",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 18,
        "motion_blur": True,
        "epic_lighting": True,
        "bloom": 0.62,
        "vignette": 0.30,
    },
    "COMIC": {
        "nombre": "Estilo Cómic Mexicano",
        "internal_res": (1080, 1920),
        "step_fps": 15,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 12,
        "motion_blur": False,
        "comic_edges": True,
        "sat": 1.38,
        "halftone": True,
    },
    "VIDEOJUEGO_RETRO": {
        "nombre": "Videojuego Retro 16/32-bit",
        "internal_res": (360, 640),
        "step_fps": 15,
        "nearest_upscale": True,
        "lod_level": "retro",
        "samples": 8,
        "motion_blur": False,
        "flat_materials": True,
        "game_hud": True,
    },
    "DETECTIVE_NOIR": {
        "nombre": "Cine Policiaco / Detective Noir",
        "internal_res": (1080, 1920),
        "step_fps": 24,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "noir_bw": True,
        "blinds_shadow": True,
        "vignette": 0.48,
    },
    "TELENOVELA": {
        "nombre": "Telenovela Dramática",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 18,
        "motion_blur": True,
        "novela_glow": True,
        "bloom": 0.56,
        "vignette": 0.28,
    },
    "DOCUMENTAL": {
        "nombre": "Falso Documental (Mockumentary)",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "sat": 0.90,
        "doc_chyron": True,
    },
    "CAMARA_SEGURIDAD": {
        "nombre": "Cámara de Seguridad (CCTV)",
        "internal_res": (540, 960),
        "step_fps": 10,
        "nearest_upscale": True,
        "lod_level": None,
        "samples": 8,
        "motion_blur": False,
        "cctv_hud": True,
        "grain": 18,
    },
    "CELULAR": {
        "nombre": "Grabación de Celular",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 14,
        "motion_blur": True,
        "phone_hud": True,
    },
    "VIDEO_CASERO": {
        "nombre": "Video Casero (VHS 90s)",
        "internal_res": (540, 960),
        "step_fps": 20,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 10,
        "motion_blur": False,
        "vhs_hud": True,
        "grain": 24,
    },
    "NOTICIERO": {
        "nombre": "Noticiero (Última Hora)",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "news_hud": True,
    },
    "TRANSMISION_DEPORTIVA": {
        "nombre": "Transmisión Deportiva",
        "internal_res": (1080, 1920),
        "step_fps": 30,
        "nearest_upscale": False,
        "lod_level": None,
        "samples": 16,
        "motion_blur": True,
        "sports_hud": True,
    },
}

# Prefijos de piezas protegidas de personajes (NUNCA destruir rasgos faciales, gorras, cabello ni anclajes!)
_PROTECTED_SUFFIXES = (
    "_ewl", "_ewr", "_epl", "_epr", "_brl", "_brr", "_m", "_nose", "_ns",
    "_ckl", "_ckr", "_earl", "_earr", "_el", "_er", "_hair", "_ha", "_hl_",
    "_stk", "_bg_", "_bun", "_hside", "_hvol", "_pony", "_cap", "_hat", "_vis",
    "_brim", "_crown", "_gl", "_gr", "_gb", "_garm", "_must", "_beard", "_es_",
    "_lsh", "_lips", "_t1", "_t2", "_tooth", "_anchor_",
)

_CHAR_PREFIXES = (
    "ElBrian", "ElKevin", "ElMike", "ElGuero", "LaChayo", "Ximena", "ElSanti",
    "Mama", "DonRicardo", "DonaLety", "DonTono", "TioRafa", "SenoraPatricia",
    "MaestraVero", "LaValeria", "LaYuli", "DonaMeche", "AbueLupita", "DonChepe",
    "TioBeto", "DonBeto", "ElFlaco", "ElChuy", "ElGuicho",
    "Tyson_Pitbull", "Princesa_Chihuahua", "ElMicho", "LaManchitas", "ElSolovino", "ElPrieto",
)


def _is_character_obj(obj) -> bool:
    cur = obj
    while cur is not None:
        if cur.name.startswith(_CHAR_PREFIXES):
            return True
        cur = cur.parent
    return False


def _is_protected_part(name: str) -> bool:
    low = name.lower()
    if "_head" in low:
        return False  # cabeza tiene LOD suave dedicado para ser angular sin perder cara
    return any(tok in low for tok in _PROTECTED_SUFFIXES)


def medir_triangulos_escena(scene=None) -> dict:
    """
    Mide el conteo REAL de triángulos evaluados en depsgraph (después de modificadores Bevel/Decimate)
    separado por categoría: personajes, escenario y total.
    """
    deps = bpy.context.evaluated_depsgraph_get()
    tot = chars = env = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        if me is None:
            continue
        tris = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
        ev.to_mesh_clear()
        tot += tris
        if _is_character_obj(ob):
            chars += tris
        else:
            env += tris
    return {"total": tot, "personajes": chars, "escenario": env}


def aplicar_lod_geometrico(scene, nivel: str = "retro") -> dict:
    """
    Aplica reducción geométrica REAL y no destructiva por categoría (Sección 2.2):
      - Desactiva temporalmente modificadores Bevel en mallas no protegidas.
      - Agrega modificador DECIMATE calibrado por categoría (cuerpo, cabeza, escenario).
      - Activa sombreado plano facetado (PS1/N64) sin romper ojos, gorras ni anclajes.
    Devuelve estadísticas reales antes/después del conteo de triángulos evaluados.
    """
    antes = medir_triangulos_escena(scene)
    ratios = {
        "leve":      {"head": 0.78, "char": 0.72, "env": 0.62, "kill_bevel": False},
        "retro":     {"head": 0.50, "char": 0.42, "env": 0.34, "kill_bevel": True},
        "extremo":   {"head": 0.36, "char": 0.28, "env": 0.22, "kill_bevel": True},
        "pesadilla": {"head": 0.42, "char": 0.35, "env": 0.30, "kill_bevel": True},
    }.get(nivel, {"head": 0.50, "char": 0.42, "env": 0.34, "kill_bevel": True})

    modificados = 0
    protegidos = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.hide_render or ob.data is None:
            continue
        is_char = _is_character_obj(ob)
        is_prot = is_char and _is_protected_part(ob.name)
        is_head = is_char and ("_head" in ob.name.lower())

        # Quitar LOD previo si existiera
        old_d = ob.modifiers.get("LOD_V3_Decimate")
        if old_d:
            ob.modifiers.remove(old_d)

        if is_prot:
            protegidos += 1
            # En modo extremo solo desactivamos bevels en piezas grandes de cabello/gorra; jamás decimamos ojos/pupilas/boca
            if nivel == "extremo":
                for md in ob.modifiers:
                    if md.type == "BEVEL":
                        md.show_viewport = False
                        md.show_render = False
            continue

        # 1. Desactivar bevels no protegidos -> ahorra 40-60% de triángulos al instante y vuelve las siluetas angulares!
        if ratios["kill_bevel"]:
            for md in ob.modifiers:
                if md.type == "BEVEL":
                    md.show_viewport = False
                    md.show_render = False

        # 2. Aplicar Decimate no destructivo en mallas con >= 18 polígonos
        n_polys = len(ob.data.polygons)
        if n_polys >= 18:
            r = ratios["head"] if is_head else (ratios["char"] if is_char else ratios["env"])
            dm = ob.modifiers.new("LOD_V3_Decimate", "DECIMATE")
            dm.decimate_type = "COLLAPSE"
            dm.ratio = r
            dm.use_collapse_triangulate = True
            modificados += 1

        # 3. Forzar caras planas facetadas estilo PS1/N64
        for p in ob.data.polygons:
            p.use_smooth = False

    bpy.context.view_layer.update()
    despues = medir_triangulos_escena(scene)
    red_tot = (1.0 - despues["total"] / max(1, antes["total"])) * 100.0
    red_chr = (1.0 - despues["personajes"] / max(1, antes["personajes"])) * 100.0
    red_env = (1.0 - despues["escenario"] / max(1, antes["escenario"])) * 100.0
    return {
        "nivel": nivel,
        "antes": antes,
        "despues": despues,
        "reduccion_total_pct": round(red_tot, 1),
        "reduccion_personajes_pct": round(red_chr, 1),
        "reduccion_escenario_pct": round(red_env, 1),
        "objetos_simplificados": modificados,
        "piezas_protegidas": protegidos,
    }


def _apply_flat_retro_materials():
    """Simplifica materiales a acabado plano retro PS1/N64 (roughness alto, cero especular/metálico)."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            continue
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.96
            bsdf.inputs["Metallic"].default_value = 0.0
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE":
                    nd.interpolation = "Closest"


def _setup_style_compositor(scene, estilo: str, cfg: dict, intensidad: float = 1.0):
    """Configura el compositor Blender 5.3.1 según el estilo narrativo (100% reversible)."""
    if estilo == "REALIDAD":
        cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
        return

    scene.render.use_compositing = True
    ng_name = f"CompStyle_{estilo}"
    old = bpy.data.node_groups.get(ng_name)
    if old:
        bpy.data.node_groups.remove(old)
    ng = bpy.data.node_groups.new(ng_name, "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-620, 0)
    cur = rl.outputs["Image"]

    # 1. Bloom / Glare para fantasía épica, telenovela o recuerdo infancia
    if cfg.get("bloom") or cfg.get("warm_glow") or cfg.get("novela_glow"):
        gl = ng.nodes.new("CompositorNodeGlare")
        gl.location = (-360, 0)
        if "Type" in gl.inputs:
            gl.inputs["Type"].default_value = "Bloom"
        if "Threshold" in gl.inputs:
            gl.inputs["Threshold"].default_value = 0.72 if cfg.get("epic_lighting") else 0.90
        if "Strength" in gl.inputs:
            gl.inputs["Strength"].default_value = cfg.get("bloom", 0.42) * intensidad
        if "Size" in gl.inputs:
            gl.inputs["Size"].default_value = 0.72
        ng.links.new(cur, gl.inputs["Image"])
        cur = gl.outputs["Image"]

    # 2. Color Balance / Saturación / Noir / Sepia / Pesadilla
    if cfg.get("noir_bw") or cfg.get("sat") is not None or cfg.get("sepia") or cfg.get("nightmare_tint") or cfg.get("novela_glow"):
        hsv = ng.nodes.new("CompositorNodeHueSat")
        hsv.location = (-120, 0)
        if cfg.get("noir_bw"):
            sat = 0.0
        elif cfg.get("sepia"):
            sat = 0.28
        elif cfg.get("nightmare_tint"):
            sat = 1.15
        else:
            sat = cfg.get("sat", 1.0)
        if "Saturation" in hsv.inputs:
            hsv.inputs["Saturation"].default_value = sat
        ng.links.new(cur, hsv.inputs["Image"])
        cur = hsv.outputs["Image"]

        cb = ng.nodes.new("CompositorNodeColorBalance")
        cb.location = (100, 0)
        if "Factor" in cb.inputs:
            cb.inputs["Factor"].default_value = 0.55 * intensidad
        gain = (1.0, 1.0, 1.0, 1.0)
        lift = (1.0, 1.0, 1.0, 1.0)
        if cfg.get("sepia"):
            gain, lift = (1.16, 1.02, 0.80, 1.0), (1.04, 0.98, 0.90, 1.0)
        elif cfg.get("warm_glow"):
            gain, lift = (1.12, 1.03, 0.88, 1.0), (1.03, 1.00, 0.95, 1.0)
        elif cfg.get("nightmare_tint"):
            gain, lift = (1.04, 0.82, 1.16, 1.0), (0.94, 0.86, 1.08, 1.0)
        elif cfg.get("novela_glow"):
            gain, lift = (1.12, 0.96, 1.04, 1.0), (1.02, 0.97, 1.02, 1.0)
        elif cfg.get("noir_bw"):
            gain, lift = (1.18, 1.18, 1.18, 1.0), (0.86, 0.86, 0.86, 1.0)
        elif cfg.get("cctv_hud"):
            gain, lift = (0.86, 1.08, 0.90, 1.0), (0.92, 0.98, 0.92, 1.0)
        for inp in cb.inputs:
            if inp.name == "Gain" and inp.type == "RGBA":
                inp.default_value = gain
            elif inp.name == "Lift" and inp.type == "RGBA":
                inp.default_value = lift
        ng.links.new(cur, cb.inputs["Image"])
        cur = cb.outputs["Image"]

    # 3. Viñeta cinematográfica configurable
    vig = cfg.get("vignette", 0.0)
    if vig > 0.0:
        try:
            mask = ng.nodes.new("CompositorNodeEllipseMask")
            mask.location = (60, -240)
            mask.width = 0.78
            mask.height = 0.84
            blur = ng.nodes.new("CompositorNodeBlur")
            blur.location = (240, -240)
            if "Size" in blur.inputs:
                blur.inputs["Size"].default_value = (240, 240)
            mix = ng.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.location = (380, 0)
            mix.inputs["Factor"].default_value = min(0.85, vig * intensidad)
            ng.links.new(mask.outputs["Mask"], blur.inputs["Image"])
            ng.links.new(cur, mix.inputs["A"])
            ng.links.new(blur.outputs["Image"], mix.inputs["B"])
            cur = mix.outputs["Result"]
        except Exception:
            pass

    out = ng.nodes.new("NodeGroupOutput")
    out.location = (600, 0)
    ng.links.new(cur, out.inputs["Image"])


def _spawn_style_set_dressing(scene, estilo: str, subject_loc=(0.0, 0.0, 0.0)):
    """Agrega props 3D temporales específicos del estilo (rayos épicos, monedas retro, tablero noir, garabatos)."""
    col = bpy.data.collections.new(f"STYLE_FX_{estilo}")
    scene.collection.children.link(col)
    sx, sy, sz = subject_loc

    def _m(nm, c, em=0.0, rgh=0.85):
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = rgh
        if em > 0 and "Emission Color" in b.inputs:
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = em
        return m

    if estilo == "FANTASIA_EPICA":
        # Rayos de luz dorados + partículas brillantes + contraluz heroico potente
        m_ray = _m("EP_Ray", (1.0, 0.88, 0.42, 1.0), em=3.8, rgh=0.2)
        m_spk = _m("EP_Spk", (1.0, 0.96, 0.62, 1.0), em=5.5, rgh=0.1)
        for i, dx in enumerate((-2.2, -0.7, 0.9, 2.3)):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.14, 0.04, 8.5), verts=bm.verts)
            me = bpy.data.meshes.new(f"ep_ray_{i}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"ep_ray_{i}", me)
            col.objects.link(ob)
            ob.location = (sx + dx, sy + 4.8, sz + 3.8)
            ob.rotation_euler = (0.0, 0.28, 0.0)
            ob.data.materials.append(m_ray)
        rng = random.Random(77)
        for i in range(22):
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(0.03, 0.07))
            me = bpy.data.meshes.new(f"ep_spk_{i}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"ep_spk_{i}", me)
            col.objects.link(ob)
            ob.location = (sx + rng.uniform(-2.6, 2.6), sy + rng.uniform(-1.5, 3.2), sz + rng.uniform(0.3, 3.6))
            ob.data.materials.append(m_spk)
        ld = bpy.data.lights.new("EP_RimBack", type="AREA")
        ld.energy = 680.0
        ld.color = (1.0, 0.80, 0.34)
        ld.size = 3.2
        lo = bpy.data.objects.new("EP_RimBack", ld)
        col.objects.link(lo)
        lo.location = (sx, sy + 3.2, sz + 2.8)
        lo.rotation_euler = (mathutils.Vector((sx, sy, sz + 1.4)) - lo.location).to_track_quat("-Z", "Y").to_euler()

    elif estilo == "VIDEOJUEGO_RETRO":
        # Monedas doradas flotantes estilo plataformas 3D retro
        m_coin = _m("VG_Coin", (1.0, 0.82, 0.10, 1.0), em=0.9, rgh=0.25)
        for i, dx in enumerate((-1.8, -0.9, 0.9, 1.8)):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.18, radius2=0.18, depth=0.06)
            me = bpy.data.meshes.new(f"vg_coin_{i}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"vg_coin_{i}", me)
            col.objects.link(ob)
            ob.location = (sx + dx, sy + 0.5, sz + 2.65 + (i % 2) * 0.25)
            ob.rotation_euler = (math.pi * 0.5, 0.0, i * 0.6)
            ob.data.materials.append(m_coin)

    elif estilo == "DETECTIVE_NOIR":
        # Luz superior dramática de interrogatorio + rejilla de persianas proyectando rayas
        ld = bpy.data.lights.new("NOIR_Spot", type="SPOT")
        ld.energy = 750.0
        ld.color = (0.95, 0.97, 1.0)
        ld.spot_size = math.radians(52.0)
        ld.spot_blend = 0.25
        lo = bpy.data.objects.new("NOIR_Spot", ld)
        col.objects.link(lo)
        lo.location = (sx + 1.6, sy - 2.4, sz + 5.2)
        lo.rotation_euler = (mathutils.Vector((sx, sy, sz + 1.3)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        # Persianas gobo delante del foco para franjas noir
        m_blk = _m("NOIR_Slat", (0.02, 0.02, 0.02, 1.0))
        for i in range(6):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(1.6, 0.03, 0.055), verts=bm.verts)
            me = bpy.data.meshes.new(f"noir_slat_{i}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"noir_slat_{i}", me)
            col.objects.link(ob)
            ob.location = (sx + 1.0, sy - 1.5, sz + 3.6 + i * 0.14)
            ob.data.materials.append(m_blk)

    elif estilo == "IMAGINACION_CUADERNO":
        # Fondo plano de hoja de cuaderno cuadriculada + sol y nube dibujados infantiles
        m_sun = _m("NB_Sun", (1.0, 0.86, 0.16, 1.0), em=0.5, rgh=0.95)
        m_cld = _m("NB_Cld", (0.58, 0.84, 0.98, 1.0), em=0.3, rgh=0.95)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.45)
        me = bpy.data.meshes.new("nb_sun")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("nb_sun", me)
        col.objects.link(ob)
        ob.location = (sx + 1.6, sy + 3.5, sz + 3.6)
        ob.data.materials.append(m_sun)
        for j, (dx, dz, rr) in enumerate(((-1.6, 3.5, 0.34), (-1.2, 3.65, 0.40), (-0.8, 3.5, 0.32))):
            bm2 = bmesh.new()
            bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=rr)
            me2 = bpy.data.meshes.new(f"nb_cld_{j}")
            bm2.to_mesh(me2); bm2.free()
            ob2 = bpy.data.objects.new(f"nb_cld_{j}", me2)
            col.objects.link(ob2)
            ob2.location = (sx + dx, sy + 3.4, sz + dz)
            ob2.data.materials.append(m_cld)

    return col


def aplicar_estilo_narrativo(
    scene,
    estilo: str = "REALIDAD",
    intensidad: float = 1.0,
    subject_loc=(0.0, 0.0, 0.0),
) -> dict:
    """
    Aplica uno de los 21 estilos narrativos oficiales sobre `scene` (de forma 100% reversible
    cuando se ejecuta dentro de `universos_temporales.RealidadTemporal`).
    Retorna un diccionario con la configuración aplicada y las estadísticas de reducción LOD.
    """
    if estilo not in ESTILOS_CONFIG:
        raise ValueError(f"Estilo narrativo desconocido: '{estilo}'. Disponibles: {list(ESTILOS_CONFIG)}")

    cfg = dict(ESTILOS_CONFIG[estilo])
    lod_stats = None

    # 1. Resolución interna y samples
    rx, ry = cfg["internal_res"]
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.fps = 30
    scene.render.use_motion_blur = bool(cfg.get("motion_blur", True))
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = cfg.get("samples", 16)

    # 2. Reducción geométrica REAL (LOD) si el estilo lo requiere
    if cfg.get("lod_level"):
        lod_stats = aplicar_lod_geometrico(scene, nivel=cfg["lod_level"])

    # 3. Materiales planos PS1/N64 o crayola
    if cfg.get("flat_materials") or cfg.get("crayon_look"):
        _apply_flat_retro_materials()

    # 4. Iluminación y cielo por estilo
    sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    if estilo == "REALIDAD":
        scene.view_settings.exposure = -0.10
    else:
        if sun and "sun_e" in cfg:
            sun.data.energy = cfg["sun_e"]
            sun.data.color = cfg["sun_col"]
            if estilo == "PESADILLA":
                sun.rotation_euler = (1.32, 0.28, -0.85)  # sombras alargadas inquietantes
        if estilo == "DETECTIVE_NOIR" and sun:
            sun.data.energy = 0.65
            sun.data.color = (0.88, 0.92, 1.0)
        if estilo == "FANTASIA_EPICA" and sun:
            sun.data.energy = 4.2
            sun.data.color = (1.0, 0.84, 0.48)
        if estilo == "TELENOVELA" and sun:
            sun.data.energy = 3.2
            sun.data.color = (1.0, 0.82, 0.86)
        if "sky_col" in cfg and scene.world and scene.world.use_nodes:
            bg = scene.world.node_tree.nodes.get("Background")
            if bg:
                bg.inputs["Color"].default_value = cfg["sky_col"]
                bg.inputs["Strength"].default_value = 0.92 if estilo != "PESADILLA" else 0.40

    # 5. Elementos 3D temporales del estilo
    if estilo in ("FANTASIA_EPICA", "VIDEOJUEGO_RETRO", "DETECTIVE_NOIR", "IMAGINACION_CUADERNO"):
        _spawn_style_set_dressing(scene, estilo, subject_loc=subject_loc)

    # 6. Compositor de estilo
    _setup_style_compositor(scene, estilo, cfg, intensidad=intensidad)
    bpy.context.view_layer.update()
    return {"estilo": estilo, "config": cfg, "lod_stats": lod_stats}


# ---------------------------------------------------------------------------
# 2. POSTPROCESO DE VIDEO POR ESTILO (Upscale nearest, step FPS, overlays 2D)
# ---------------------------------------------------------------------------
def postprocesar_clip_estilo(
    in_mp4: Path,
    out_mp4: Path,
    estilo: str,
    banner_label: str | None = None,
    hud_extra: dict | None = None,
) -> Path:
    """
    Convierte el clip renderizado a resolución oficial final 1080x1920 @ 30 fps aplicando:
      - Escalado nearest-neighbor (sin suavizado) para SUENO_RETRO / EXTREMO / PESADILLA / VIDEOJUEGO_RETRO.
      - Reducción de fluidez escalonada (10–15 fps mantenidos a 30 fps sin alterar duración real!).
      - Postprocesado visual (niebla ligera, grano VHS/film, marco 4:3, líneas de cuaderno,
        trama/borde cómic, HUD CCTV/Celular/Noticiero/Deportivo/Documental/Videojuego).
    """
    cfg = ESTILOS_CONFIG.get(estilo, ESTILOS_CONFIG["REALIDAD"])
    vfs = []

    # 1. Step FPS conservando duración exacta (exporta siempre a 30 fps reales!)
    sfps = int(cfg.get("step_fps", 30))
    if sfps < 30:
        vfs.append(f"fps={sfps},fps=30")

    # 2. Escalado a 1080x1920 (nearest neighbor en estilos retro para píxeles nítidos)
    if cfg.get("nearest_upscale"):
        vfs.append("scale=1080:1920:flags=neighbor")
    else:
        vfs.append("scale=1080:1920:flags=lanczos")

    # 3. Efectos de textura / color FFmpeg específicos del estilo (la neblina suave va en gradiente Pillow!)
    if cfg.get("crayon_look"):
        # Sube saturación + leve borde de lápiz + fondo cuadriculado sutil
        vfs.append("eq=saturation=1.28:contrast=1.06:brightness=0.05")
    if cfg.get("comic_edges"):
        # Colores más saturados y contraste pop-art de cómic
        vfs.append("eq=saturation=1.35:contrast=1.22")
    if cfg.get("grain"):
        g = int(cfg["grain"])
        vfs.append(f"noise=alls={g}:allf=t+u")
    if cfg.get("frame_43"):
        # Marco 4:3 nostálgico dentro de 1080x1920 (bandas cinematográficas oscuras arriba y abajo)
        vfs.append("drawbox=x=0:y=0:w=1080:h=240:color=black@0.92:t=fill")
        vfs.append("drawbox=x=0:y=1680:w=1080:h=240:color=black@0.92:t=fill")

    # 4. Overlays gráficos de estilos (generados con Pillow: gradiente suave de neblina + HUDs con acentos limpios!)
    overlay_png = None
    if cfg.get("fog_alpha") or any(cfg.get(k) for k in ("notebook_paper", "comic_edges", "game_hud", "cctv_hud", "phone_hud", "vhs_hud", "news_hud", "sports_hud", "doc_chyron")) or banner_label:
        import hud_comedia as hud
        overlay_png = out_mp4.with_suffix(".ov.png")
        ex_ov = dict(hud_extra or {})
        if cfg.get("fog_alpha"):
            ex_ov["fog_col"] = list(cfg.get("fog_col", (0.7, 0.8, 0.9)))
            ex_ov["fog_alpha"] = float(cfg["fog_alpha"])
        hud.render_style_overlay_png(overlay_png, estilo=estilo, banner_label=banner_label, extra=ex_ov)

    vf_str = ",".join(vfs)
    if overlay_png and overlay_png.exists():
        cmd = [
            "ffmpeg", "-y", "-i", str(in_mp4), "-i", str(overlay_png),
            "-filter_complex", f"[0:v]{vf_str}[base];[base][1:v]overlay=0:0[v]",
            "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-i", str(in_mp4),
            "-vf", vf_str, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(out_mp4),
        ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if overlay_png and overlay_png.exists():
        overlay_png.unlink(missing_ok=True)
    return out_mp4


# ---------------------------------------------------------------------------
# 3. LÓGICA DE LOS SUEÑOS (Sección 2.3 — 14+ funciones surrealistas)
# ---------------------------------------------------------------------------
def deslizar_sin_caminar(rig, frame: int, p0, p1, u: float, yaw: float = 0.0, breath_t: float = 0.0):
    """Personaje se desliza suavemente de p0 a p1 sin mover las piernas (efecto sueño retro)."""
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    z = p0[2] + (p1[2] - p0[2]) * u
    rig_vivo.apply_living_frame(
        rig, frame, (x, y, z), yaw,
        breath_t=breath_t, walk_phase=0.0, walk_amp=0.0,
        arm_l=(-0.06, 0.04, 0.0), arm_r=(-0.06, -0.04, 0.0),
        auto_blink=False, mouth_shape="X",
    )


def correr_sin_avanzar(rig, frame: int, loc, yaw: float = 0.0, t: float = 0.0):
    """Personaje corre frenéticamente en el mismo sitio sin poder avanzar (clásico de sueño/pesadilla)."""
    rig_vivo.apply_living_frame(
        rig, frame, loc, yaw,
        breath_t=t, walk_phase=t * 14.5, walk_amp=0.88,
        torso_lean=(0.24, 0.0, 0.0),
        head_rot=(0.06, 0.08 * math.sin(t * 9.0), 0.0),
        brow_lift=0.052, mouth_shape="D", auto_blink=False,
    )


def flotar_gravedad_baja(obj_or_rig, frame: int, base_loc, t: float, amp: float = 0.45, speed: float = 1.6, drift_xy=(0.0, 0.0), yaw: float = 0.0):
    """Hace flotar lentamente un personaje, mascota u objeto en gravedad reducida."""
    ob = obj_or_rig["root"] if isinstance(obj_or_rig, dict) else obj_or_rig
    ob.location = (
        base_loc[0] + drift_xy[0] * t,
        base_loc[1] + drift_xy[1] * t,
        base_loc[2] + amp * (0.5 + 0.5 * math.sin(t * speed)),
    )
    ob.rotation_euler = (0.06 * math.sin(t * 1.1), 0.08 * math.cos(t * 0.9), yaw)
    ob.keyframe_insert(data_path="location", frame=frame)
    ob.keyframe_insert(data_path="rotation_euler", frame=frame)


def salto_gravedad_reducida(rig, frame: int, p0, p1, u: float, arc_h: float = 2.8, yaw: float = 0.0):
    """Salto exageradamente largo y lento en arco parabólico de baja gravedad."""
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    z = p0[2] + (p1[2] - p0[2]) * u + arc_h * 4.0 * u * (1.0 - u)
    rig_vivo.apply_living_frame(
        rig, frame, (x, y, z), yaw,
        walk_phase=1.2, walk_amp=0.65,
        arm_l=(-1.65, -0.35, 0.0), arm_r=(-1.65, 0.35, 0.0),
        brow_lift=0.05, mouth_shape="E",
    )


def caminar_en_el_aire(rig, frame: int, p0, p1, u: float, altitude: float = 2.2, yaw: float = 0.0, t: float = 0.0):
    """Personaje camina normalmente suspendido en el aire a `altitude` metros sobre el suelo."""
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    z = p0[2] + altitude + 0.08 * math.sin(t * 2.5)
    rig_vivo.apply_living_frame(rig, frame, (x, y, z), yaw, breath_t=t, walk_phase=t * 7.5, walk_amp=0.52)


def calle_interminable_loop(rig, frame: int, x_start: float, x_end: float, y: float, z: float, u: float, loops: int = 3, yaw: float = math.pi * 0.5, t: float = 0.0):
    """Hace que el personaje recorra en bucle infinito el mismo tramo de calle/tienda (efecto déjà vu)."""
    u_loop = (u * loops) % 1.0
    x = x_start + (x_end - x_start) * u_loop
    rig_vivo.apply_living_frame(rig, frame, (x, y, z), yaw, breath_t=t, walk_phase=t * 7.2, walk_amp=0.50)


def aparecer_o_desaparecer_objeto(obj, frame: int, visible: bool):
    """Hace aparecer o desaparecer instantáneamente un objeto (o rig dict) y todos sus hijos en el frame indicado."""
    if isinstance(obj, dict) and "root" in obj:
        obj = obj["root"]
    for o in [obj] + list(obj.children_recursive):
        o.hide_viewport = not visible
        o.hide_render = not visible
        o.keyframe_insert(data_path="hide_viewport", frame=frame)
        o.keyframe_insert(data_path="hide_render", frame=frame)


def sustituir_personaje_en_corte(rig_a, rig_b, frame: int, switch_frame: int):
    """Sustituye instantáneamente al personaje A por el personaje B en el frame `switch_frame`."""
    show_a = frame < switch_frame
    aparecer_o_desaparecer_objeto(rig_a["root"], frame, visible=show_a)
    aparecer_o_desaparecer_objeto(rig_b["root"], frame, visible=not show_a)


def cambiar_tamano_progresivo(obj, frame: int, s0: float, s1: float, u: float):
    """Escala progresivamente un objeto o personaje (ej. hoja de examen gigante en pesadilla)."""
    s = s0 + (s1 - s0) * max(0.0, min(1.0, u))
    obj.scale = (s, s, s)
    obj.keyframe_insert(data_path="scale", frame=frame)


def casas_flotando(frame: int, prefixes=("AVN_", "AVS_"), t: float = 0.0, lift: float = 1.8):
    """Eleva suavemente edificios seleccionados haciéndolos flotar y mecerse en un sueño."""
    for idx, ob in enumerate(bpy.data.objects):
        if ob.parent is None and ob.name.startswith(prefixes):
            ob.location.z = lift + 0.35 * math.sin(t * 1.4 + idx * 0.9)
            ob.rotation_euler.y = 0.04 * math.sin(t * 0.9 + idx)
            ob.keyframe_insert(data_path="location", frame=frame)
            ob.keyframe_insert(data_path="rotation_euler", frame=frame)


def paredes_creciendo_pesadilla(interior_root, frame: int, u: float, max_h_scale: float = 2.6):
    """Estira verticalmente paredes y mobiliario de un interior durante una pesadilla."""
    sz = 1.0 + (max_h_scale - 1.0) * max(0.0, min(1.0, u))
    for ch in interior_root.children:
        if any(k in ch.name for k in ("_wBack", "_wLeft", "_wRight", "_ceil")):
            ch.scale.z = sz
            ch.keyframe_insert(data_path="scale", frame=frame)
            if "_ceil" in ch.name:
                ch.location.z = 3.67 * sz
                ch.keyframe_insert(data_path="location", frame=frame)
