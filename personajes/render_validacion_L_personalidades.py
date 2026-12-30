"""
PRUEBA L — PERSONALIDADES EN UNA MISMA SITUACION (v4.0)
Genera: validacion_L_personalidades.mp4 (1080x1920 @ 30 fps, ~32 s)

Situacion identica: Un balon rompe accidentalmente la ventana de una casa en Av. Principal.
9 reacciones consecutivas segun PERSONALIDADES_PERSONAJES.json (con textos temporales de dialogo):
  1. Balonazo rompe la ventana + susto general.
  2. Brian intenta disimular mirando al cielo.
  3. Kevin lo observa con absoluto desprecio.
  4. Mike reclama que el disparo fue tecnicamente perfecto.
  5. El Guero intenta reparar la ventana con cinta gris.
  6. Ximena revisa su libreta naranja e identifica al responsable.
  7. La Chayo comienza a organizar una cooperacion.
  8. Valeria se preocupa porque la estaban grabando.
  9. Dona Rosaura aparece inesperadamente -> Brian se congela mirando a camara.
"""

import math
import subprocess
import sys
from pathlib import Path
import bpy
import bmesh
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import colonia_cdmx_v3 as col3
import lookdev_mx
import compositor_mx
import estudio_showcase as est
import rig_vivo
import props_v4
import biblioteca_actuacion as act
import camaras_preset as cp
import validar_camaras as vcam
import escena_produccion as esc
import fx_comedia as fxc
import fx_narrativos as fxn
import transiciones_narrativas as trn
import personalidades as pers

TMP = PROJ / "_tmp_val_L"


def _setup_colonia():
    col3.build_colonia_v3()
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 20
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.filter_size = 1.85
    try:
        scene.eevee.use_gtao = True
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    lookdev_mx.setup_mexican_lookdev(scene)
    compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    return scene


def _add_broken_window(loc=(-12.5, 5.45, 2.25)):
    """Crea una ventana con vidrio estrellado visible en la fachada norte (a >= 10 cm del muro)."""
    m_fr = bpy.data.materials.new("L_WinFrm"); m_fr.use_nodes = True
    m_fr.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.16, 0.14, 0.12, 1.0)
    m_gl = bpy.data.materials.new("L_WinGls"); m_gl.use_nodes = True
    m_gl.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.14, 0.22, 0.28, 1.0)
    m_cr = bpy.data.materials.new("L_Crack");  m_cr.use_nodes = True
    b = m_cr.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.95, 0.96, 0.98, 1.0)
    if "Emission Strength" in b.inputs:
        b.inputs["Emission Color"].default_value = (0.95, 0.96, 0.98, 1.0)
        b.inputs["Emission Strength"].default_value = 0.6

    root = bpy.data.objects.new("Ventana_Rota_L", None)
    bpy.context.collection.objects.link(root)
    root.location = loc

    def _b(nm, sz, lc, mat, rot=(0, 0, 0)):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(ob)
        ob.location = lc; ob.rotation_euler = rot; ob.data.materials.append(mat); ob.parent = root
        return ob

    _b("win_bg", (1.30, 0.06, 1.15), (0, 0, 0), m_gl)
    _b("win_t",  (1.42, 0.10, 0.08), (0, -0.02, 0.58), m_fr)
    _b("win_b",  (1.42, 0.10, 0.08), (0, -0.02,-0.58), m_fr)
    _b("win_l",  (0.08, 0.10, 1.24), (-0.68,-0.02, 0), m_fr)
    _b("win_r",  (0.08, 0.10, 1.24), ( 0.68,-0.02, 0), m_fr)
    cracks = []
    for i, ang in enumerate((0.2, 0.9, 1.7, 2.5, -0.6, -1.4)):
        cracks.append(_b(f"crack_{i}", (0.65, 0.04, 0.025), (0, -0.05, 0), m_cr, rot=(0, ang, 0)))
    return root, cracks


def _render_clip(scene, tag, nf):
    fdir = TMP / tag
    fdir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = nf
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(fdir / "frame_")
    bpy.ops.render.render(animation=True)
    out = TMP / f"{tag}_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30", "-i", str(fdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an", str(out),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for png in fdir.glob("*.png"):
        png.unlink(missing_ok=True)
    fdir.rmdir()
    return out


def _cam_street(name, tgt, dist=3.2, dz=1.45, dx=0.0, lens=34.0):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cd.lens = lens; cd.clip_start = 0.25; cd.clip_end = 400.0
    loc = mathutils.Vector((tgt[0] + dx, tgt[1] - dist, dz))
    cam.location = loc
    cam.rotation_euler = (mathutils.Vector((tgt[0], tgt[1], dz - 0.08)) - loc).to_track_quat("-Z", "Y").to_euler()
    return cam


def run_prueba_l():
    TMP.mkdir(parents=True, exist_ok=True)
    scene = _setup_colonia()
    win_root, cracks = _add_broken_window(loc=(-12.5, 5.42, 2.25))

    # Construir los 8 personajes sobre la banqueta norte (y=+4.65, z=0.16, mirando al sur yaw=0)
    z0 = 0.16
    locs = {
        "ElBrian":   (-14.6, 4.65, z0),
        "ElKevin":   (-13.3, 4.65, z0),
        "ElMike":    (-12.0, 4.65, z0),
        "ElGuero":   (-10.8, 4.65, z0),
        "Ximena":    (-9.7,  4.65, z0),
        "LaChayo":   (-8.5,  4.65, z0),
        "LaValeria": (-7.2,  4.65, z0),
        "Mama":      (-16.0, 4.65, z0),
    }
    rigs = {cid: est.build_character(cid, loc=lc, do_rig=True) for cid, lc in locs.items()}
    esc.auditar_materiales_y_grafitis(scene)
    clights = esc.setup_char_lighting()

    # Props caracteristicos de cada personaje
    balon = props_v4.build_prop("balon", "Balon_L", loc=(-12.5, 2.2, 0.30))
    props_v4.attach_prop_v4(rigs["ElGuero"], "cinta_adhesiva", "Cinta_Guero")
    props_v4.attach_prop_v4(rigs["Ximena"], "libreta", "Libreta_Ximena")
    props_v4.attach_prop_v4(rigs["LaChayo"], "boletos_rifa", "Boletos_Chayo")
    props_v4.attach_prop_v4(rigs["LaValeria"], "celular", "Cel_Valeria")

    def _hide_mama(hide=True):
        for o in [rigs["Mama"]["root"]] + list(rigs["Mama"]["root"].children_recursive):
            o.hide_viewport = hide; o.hide_render = hide

    # Definir las 9 tomas de reaccion segun personalidad
    specs = [
        ("L01_impacto", 90,  "ElMike",    "El balon rompe la ventana", "\"¡CRAAASH!\"",                            "impacto"),
        ("L02_brian",   96,  "ElBrian",   "EL BRIAN — Disimula",       "\"¿Cual balon? Yo ni juego futbol\"",      "disimular_mirando_cielo"),
        ("L03_kevin",   96,  "ElKevin",   "EL KEVIN — Desprecio",      "\"Neta eres un caso perdido, wey\"",       "desprecio_absoluto"),
        ("L04_mike",    96,  "ElMike",    "EL MIKE — Excusa tecnica",  "\"¡Fue golazo al angulo! El vidrio estorbo\"", "reclamar_penal"),
        ("L05_guero",   96,  "ElGuero",   "EL GUERO — Cinta gris",     "\"Aguanten, con cinta gris ni se nota\"",  "reparar_con_cinta"),
        ("L06_ximena",  96,  "Ximena",    "XIMENA — Evidencia",        "\"16:42 hrs. Angulo 34°. Fue Brian.\"",    "revisar_libreta"),
        ("L07_chayo",   96,  "LaChayo",   "LA CHAYO — Cooperacion",    "\"¡Formense! De a 20 pesos para el vidrio\"", "organizar_cooperacion"),
        ("L08_valeria", 96,  "LaValeria", "LA VALERIA — En vivo",      "\"¡O sea, dime que no sali despeinada!\"", "acomodar_cabello_selfie"),
        ("L09_mama",    120, "Mama",      "DONA ROSAURA APARECE",      "\"¡BRIAN RAMIREZ LOPEZ!\"",                "senalar_acusatorio"),
    ]

    clips = []
    for tag, nf, focus_id, title, sub, emo in specs:
        out_mp4 = TMP / f"{tag}.mp4"
        if out_mp4.exists():
            print(f"  [RESUME] {tag}")
            clips.append(out_mp4)
            continue

        _hide_mama(tag != "L09_mama")
        if tag == "L01_impacto":
            cam = _cam_street(f"Cam_{tag}", (-12.5, 4.65, 1.8), dist=5.8, dz=1.95, lens=28.0)
            scene.camera = cam
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                hit = (f >= 36)
                for cr in cracks:
                    cr.hide_render = not hit; cr.hide_viewport = not hit
                    cr.keyframe_insert("hide_render", frame=f)
                if f < 36:
                    u = (f - 1) / 35.0
                    balon.location = (-12.5, 0.8 + u * 4.55, 0.35 + u * 1.95 + math.sin(u * math.pi) * 0.8)
                else:
                    u = min(1.0, (f - 36) / 28.0)
                    balon.location = (-12.5 + u * 1.4, 5.2 - u * 2.2, max(0.22, 2.25 * (1 - u * u)))
                balon.keyframe_insert("location", frame=f)
                for cid, rg in rigs.items():
                    if cid == "Mama":
                        continue
                    em = "inmovil_sorpresa" if hit else "curiosidad"
                    act.apply_acting(rg, f, locs[cid], 0.0, emocion=em, breath_t=t, perfil=cid)
            raw = _render_clip(scene, tag, nf)
            fxn.estampar_etiqueta_narrativa(raw, out_mp4, title, sub, color_hex="#EF4444")
            raw.unlink(missing_ok=True)
        elif tag == "L09_mama":
            # Dona Rosaura aparece junto a Brian -> Brian se congela mirando a camara!
            for cr in cracks:
                cr.hide_render = False; cr.hide_viewport = False
            cam = _cam_street(f"Cam_{tag}", (-15.1, 4.65, 1.55), dist=3.6, dz=1.55, lens=36.0)
            scene.camera = cam
            esc.aim_char_lighting(clights, (-15.1, 4.65, 0.16), cam.location, mode="exterior")
            vcam.validar_camara_toma(scene, cam, frames=[1, 60, nf], subject_objs=[rigs["Mama"]["root"], rigs["ElBrian"]["root"]], shot_name=tag, strict=False)
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                if f <= 35:
                    u = (f - 1) / 34.0
                    mx = -17.5 + u * 1.65
                    rig_vivo.pose_char(rigs["Mama"], f, (mx, 4.65, z0), math.pi * 0.5, walk_phase=t * 7.5, walk_amp=1.0, breath_t=t)
                else:
                    act.apply_acting(rigs["Mama"], f, (-15.85, 4.65, z0), 0.45, emocion="senalar_acusatorio", breath_t=t, perfil="Mama", look_target=rigs["ElBrian"]["root"])
                if f < 45:
                    act.apply_acting(rigs["ElBrian"], f, locs["ElBrian"], 0.0, emocion="disimular_mirando_cielo", breath_t=t, perfil="ElBrian")
                else:
                    act.apply_acting(rigs["ElBrian"], f, locs["ElBrian"], 0.0, emocion="camara_post_estupidez", breath_t=t, perfil="ElBrian", look_target=cam, blink_override=(82 <= f <= 90))
                act.apply_acting(rigs["ElKevin"], f, locs["ElKevin"], -0.25, emocion="desprecio_absoluto", breath_t=t, perfil="ElKevin", look_target=rigs["ElBrian"]["root"])
            raw = _render_clip(scene, tag, nf)
            fxn.estampar_etiqueta_narrativa(raw, out_mp4, title, sub, color_hex="#EF4444")
            raw.unlink(missing_ok=True)
        else:
            for cr in cracks:
                cr.hide_render = False; cr.hide_viewport = False
            lc = locs[focus_id]
            h_f = est.char_height(rigs[focus_id]["root"])
            cam = _cam_street(f"Cam_{tag}", lc, dist=2.85, dz=h_f * 0.68, lens=40.0)
            scene.camera = cam
            esc.aim_char_lighting(clights, lc, cam.location, mode="closeup")
            vcam.validar_camara_toma(scene, cam, frames=[1, nf // 2, nf], subject_objs=[rigs[focus_id]["root"]], shot_name=tag, strict=False)
            mods = pers.get_acting_modifiers(focus_id)
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                for cid, rg in rigs.items():
                    if cid == "Mama":
                        continue
                    if cid == focus_id:
                        lt = rigs["ElBrian"]["root"] if cid in ("ElKevin", "Ximena") else (cam if cid == "LaValeria" else None)
                        em_use = "senalar_acusatorio" if (cid == "Ximena" and f > 55) else emo
                        act.apply_acting(
                            rg, f, locs[cid], 0.0, emocion=em_use, breath_t=t,
                            perfil=cid, look_target=lt,
                            intensidad=mods.get("intensidad_corporal", 1.0),
                            idle_intensity=mods.get("idle_intensity", 0.5),
                        )
                    else:
                        act.apply_acting(rg, f, locs[cid], 0.0, emocion="reposo", breath_t=t, perfil=cid, idle_intensity=0.35)
            raw = _render_clip(scene, tag, nf)
            fxn.estampar_etiqueta_narrativa(raw, out_mp4, title, sub, color_hex="#FFD633")
            raw.unlink(missing_ok=True)
        clips.append(out_mp4)
        print(f"OK Toma L: {tag}")

    out_final = PROJ / "validacion_L_personalidades.mp4"
    trn.ensamblar_secuencia_con_transiciones(clips, ["corte_directo"] * (len(clips) - 1), out_final)
    print(f"OK! PRUEBA L LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_l()
