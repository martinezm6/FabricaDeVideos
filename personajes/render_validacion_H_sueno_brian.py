"""
PRUEBA H — Historia Completa de un Sueño (`validacion_H_sueno_brian.mp4`, Sección 13).

Vertical 1080x1920 @ 30 fps, ~65 segundos, SIN diálogos ni música (storytelling 100% visual).
Las 8 escenas exactas:
  1. La realidad: Brian en su habitación de noche (pijama limpia sin gorra/mariconera), bosteza, se acuesta y cierra ojos.
  2. Entrada al sueño: Abre ojos en colonia low-poly retro (PS1/N64), mira manos/ropa/edificios, se toca la gorra.
  3. Aparece Kevin: Llega deslizándose sin mover piernas; Solovino pasa flotando lentamente detrás.
  4. La calle imposible: Pasan varias veces frente a La Guadalupana; Brian corre sin avanzar mientras Kevin se desliza.
  5. La puerta: Entra a su salón de clases; Maestra Vero sostiene un examen gigante; la puerta desaparece detrás.
  6. La pesadilla: Luz morada/oscura, paredes crecen, Maestra Vero cambia por Doña Rosaura, examen crece, zoom a ojos.
  7. El despertar: Corte abrupto, Brian despierta sobresaltado en su cama en estilo oficial, mira a ambos lados y suspira.
  8. Remate: Doña Rosaura aparece en la puerta con un examen normal; Brian mira hoja -> mamá -> cámara (parpadeo lento).
"""

import math
import shutil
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

import colonia_cdmx_v3 as col
import estudio_showcase as est
import interiores_modulares as imod
import ambiente_modular as amod
import compositor_mx as cmx
import camaras_preset as cp
import camaras_especiales as ce
import biblioteca_actuacion as act
import escena_produccion as esc
import fx_comedia as fxc
import rig_vivo
import variantes_ropa as vropa
import universos_temporales as ut
import estilos_narrativos as estn
import transiciones_narrativas as trn
import produccion_larga as prodl
import validar_camaras as vcam


TMP = PROJ / "_tmp_val_H"


def _make_exam_paper(name="HojaExamen", loc=(0, 0, 0), scale=1.0, parent=None):
    """Hoja de examen estilizada con calificación roja '5' bien reconocible."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.scale = (scale, scale, scale)
    if parent:
        root.parent = parent

    def _m(nm, c, em=0.0):
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = 0.85
        if em > 0 and "Emission Color" in b.inputs:
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = em
        return m

    def _box(nm, sz, lc, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(ob)
        ob.location = lc
        ob.data.materials.append(mat)
        ob.parent = root
        return ob

    m_p = _m("EX_Paper", (0.96, 0.95, 0.90, 1.0))
    m_l = _m("EX_Ink",   (0.22, 0.24, 0.30, 1.0))
    m_r = _m("EX_Red5",  (0.90, 0.10, 0.12, 1.0), em=0.35)
    _box(f"{name}_sheet", (0.34, 0.025, 0.44), (0, 0, 0), m_p)
    for i, dz in enumerate((0.12, 0.04, -0.04, -0.12)):
        _box(f"{name}_ln{i}", (0.24, 0.032, 0.018), (-0.02, -0.005, dz), m_l)
    # Marca roja grande de examen reprobado arriba derecha
    _box(f"{name}_mk1", (0.10, 0.036, 0.10), (0.09, -0.008, 0.13), m_r)
    return root


def _render_clip(scene, sid: str, estilo: str, n_frames: int) -> Path:
    out_mp4 = TMP / f"{sid}.mp4"
    sdir = TMP / sid
    sdir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = n_frames
    scene.render.filepath = str(sdir / "frame_")
    bpy.ops.render.render(animation=True)
    raw = TMP / f"{sid}_raw.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(sdir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", str(raw),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    estn.postprocesar_clip_estilo(raw, out_mp4, estilo=estilo)
    raw.unlink(missing_ok=True)
    shutil.rmtree(sdir, ignore_errors=True)
    print(f"OK Escena H: {out_mp4.name}")
    return out_mp4


def _base_setup_bedroom(night=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 16
    scene.render.use_motion_blur = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = -0.25 if night else -0.10

    world = bpy.data.worlds.new("BedW")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.08, 0.16, 1.0) if night else (0.72, 0.80, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 0.35 if night else 0.72

    origin = (0.0, 0.0, 0.0)
    root_room, _ = imod.build_interior("interior_habitacion_brian", origin=origin)
    # Atenuar ligeramente el foco si es de noche
    klt = bpy.data.objects.get("Root_interior_habitacion_brian_KeyLight")
    if klt and night:
        klt.data.energy = 85.0
        klt.data.color = (0.72, 0.82, 1.0)
    cmx.setup_compositor_mx(scene, mood="atardecer_cdmx")
    return scene, root_room


def run_prueba_h():
    TMP.mkdir(exist_ok=True)
    clips = []

    # ---- ESCENA 1 (8.0 s, REALIDAD): Habitación de noche, Brian en pijama bosteza y cierra ojos ----
    s1 = TMP / "H01_realidad_cama.mp4"
    if not s1.exists():
        scene, _ = _base_setup_bedroom(night=True)
        loc_b = (0.0, 1.05, 0.25)
        rb = est.build_single_human("ElBrian", loc_b, do_rig=True)
        vropa.aplicar_variante_ropa(rb["root"], "pijama", sin_gorra=True)
        esc.auditar_materiales_y_grafitis(scene)
        nf = 240
        cam = ce.make_special_camera("Cam_H01", "acercamiento_dramatico", (0.0, 1.05, 1.55), 0.0, 1, nf)
        scene.camera = cam
        clt = esc.setup_char_lighting()
        esc.aim_char_lighting(clt, loc_b, cam.location, mode="interior")
        for f in range(1, nf + 1):
            t = (f - 1) / 30.0
            if f <= 95:
                act.apply_acting(rb, f, loc_b, 0.0, emocion="bostezar", breath_t=t, seated=True, perfil="ElBrian", idle_intensity=0.45)
            elif f <= 175:
                u = (f - 95) / 80.0
                act.apply_acting_transition(rb, f, loc_b, 0.0, "bostezar", "quedarse_dormido", u, breath_t=t, seated=True, perfil="ElBrian")
            else:
                act.apply_acting(rb, f, loc_b, 0.0, emocion="quedarse_dormido", breath_t=t, seated=True, perfil="ElBrian", blink_override=True, idle_intensity=0.20)
        s1 = _render_clip(scene, "H01_realidad_cama", "REALIDAD", nf)
    clips.append(s1)

    # ---- ESCENAS 2, 3 y 4 (SUENO_RETRO en la colonia low-poly, banqueta norte y=+4.65 con cámara en avenida!) ----
    need_col = any(not (TMP / f"{k}.mp4").exists() for k in ("H02_entrada_sueno", "H03_kevin_solovino", "H04_calle_imposible"))
    if need_col:
        col.build_colonia_v3()
        scene = bpy.context.scene
        rb = est.build_single_human("ElBrian", (-14.0, 4.65, 0.16), do_rig=True)
        rk = est.build_single_human("ElKevin", (-18.0, 4.65, 0.16), do_rig=True)
        rsol = est.build_single_animal("ElSolovino", (-18.0, 6.2, 2.2), do_rig=True)
        esc.auditar_materiales_y_grafitis(scene)

        # Escena 2 (8.0 s): Brian despierta en la colonia retro, mira sus manos y se toca la gorra
        s2 = TMP / "H02_entrada_sueno.mp4"
        if not s2.exists():
            with ut.RealidadTemporal("H02_SUENO", scene=scene, seed=101):
                estn.aparecer_o_desaparecer_objeto(rk["root"], 1, False)
                estn.aparecer_o_desaparecer_objeto(rsol, 1, False)
                estn.aplicar_estilo_narrativo(scene, "SUENO_RETRO", subject_loc=(-14.0, 4.65, 0.16))
                nf = 240
                cam = cp.make_preset_camera("Cam_H02", "plano_medio", (-14.0, 4.65, 1.45), 0.0, validate=True, subject_objs=[rb["root"]], strict_validate=True)
                scene.camera = cam
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    if f <= 90:
                        act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.15 * math.sin(t * 2.0), emocion="curiosidad", breath_t=t, perfil="ElBrian")
                    elif f <= 165:
                        act.apply_acting(rb, f, (-14.0, 4.65, 0.16), -0.35 * math.sin(t * 1.6), emocion="mirar_ambos_lados", breath_t=t, perfil="ElBrian")
                    else:
                        act.apply_acting(rb, f, (-14.0, 4.65, 0.16), 0.0, emocion="equivocarse", breath_t=t, perfil="ElBrian")
                s2 = _render_clip(scene, "H02_entrada_sueno", "SUENO_RETRO", nf)
        clips.append(s2)

        # Escena 3 (8.5 s): Kevin llega deslizándose sin caminar + Solovino flota detrás!
        s3 = TMP / "H03_kevin_solovino.mp4"
        if not s3.exists():
            with ut.RealidadTemporal("H03_SUENO", scene=scene, seed=102):
                estn.aplicar_estilo_narrativo(scene, "SUENO_RETRO", subject_loc=(-14.0, 4.65, 0.16))
                q_fx = fxc.add_signo_interrogacion("H03_Q", loc=(-14.2, 4.65, 3.05))
                nf = 255
                cam = cp.make_preset_camera("Cam_H03", "dos_personajes", (-14.2, 4.65, 1.50), 0.0, validate=True, subject_objs=[rb["root"]], strict_validate=True)
                scene.camera = cam
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    u = (f - 1) / max(1, nf - 1)
                    estn.deslizar_sin_caminar(rk, f, (-18.5, 4.65, 0.16), (-12.4, 4.65, 0.16), min(1.0, u * 1.15), yaw=math.pi * 0.5, breath_t=t)
                    act.apply_acting(rb, f, (-14.2, 4.65, 0.16), -0.35 + 0.65 * u, emocion="confusion", breath_t=t, look_target=rk["root"], head_follow=0.22, perfil="ElBrian")
                    estn.flotar_gravedad_baja(rsol, f, (-17.5, 5.4, 2.35), t, amp=0.45, speed=1.8, drift_xy=(0.85, 0.0), yaw=math.pi * 0.5)
                    q_fx.location.z = 3.05 + 0.12 * math.sin(t * 5.0)
                    q_fx.keyframe_insert(data_path="location", frame=f)
                s3 = _render_clip(scene, "H03_kevin_solovino", "SUENO_RETRO", nf)
        clips.append(s3)

        # Escena 4 (8.5 s): La calle imposible -> Brian corre sin avanzar mientras Kevin se aleja deslizándose!
        s4 = TMP / "H04_calle_imposible.mp4"
        if not s4.exists():
            with ut.RealidadTemporal("H04_SUENO", scene=scene, seed=103):
                estn.aparecer_o_desaparecer_objeto(rsol, 1, False)
                estn.aplicar_estilo_narrativo(scene, "SUENO_RETRO", subject_loc=(-14.0, 4.65, 0.16))
                nf = 255
                cam = cp.make_preset_camera("Cam_H04", "plano_abierto", (-13.6, 4.65, 1.45), 0.0)
                cam.location = (-13.6, -1.6, 1.65)
                cam.rotation_euler = (mathutils.Vector((-13.6, 4.65, 1.40)) - cam.location).to_track_quat("-Z", "Y").to_euler()
                scene.camera = cam
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    u = (f - 1) / max(1, nf - 1)
                    if f <= 95:
                        estn.calle_interminable_loop(rb, f, -16.5, -13.5, 4.65, 0.16, u * 2.5, loops=2, yaw=math.pi * 0.5, t=t)
                    else:
                        estn.correr_sin_avanzar(rb, f, (-14.2, 4.65, 0.16), yaw=math.pi * 0.5, t=t)
                    estn.deslizar_sin_caminar(rk, f, (-12.6, 4.65, 0.16), (-8.5, 4.65, 0.16), u, yaw=math.pi * 0.5, breath_t=t)
                s4 = _render_clip(scene, "H04_calle_imposible", "SUENO_RETRO", nf)
        clips.append(s4)
    else:
        clips += [TMP / "H02_entrada_sueno.mp4", TMP / "H03_kevin_solovino.mp4", TMP / "H04_calle_imposible.mp4"]

    # ---- ESCENAS 5 y 6 (Salón de clases: PUERTA QUE DESAPARECE -> PESADILLA CON MAMÁ Y EXAMEN GIGANTE) ----
    need_cls = any(not (TMP / f"{k}.mp4").exists() for k in ("H05_puerta_salon", "H06_pesadilla"))
    if need_cls:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
        scene.render.fps = 30
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
        world = bpy.data.worlds.new("ClsW")
        scene.world = world
        world.use_nodes = True

        root_cls, col_cls = imod.build_interior("interior_salon_clases", origin=(0.0, 0.0, 0.0))
        # Puerta en pared izquierda para hacerla desaparecer!
        m_door = bpy.data.materials.new("CLS_Door")
        m_door.use_nodes = True
        m_door.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.44, 0.24, 0.12, 1.0)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.14, 1.15, 2.35), verts=bm.verts)
        me = bpy.data.meshes.new("ClsDoor")
        bm.to_mesh(me); bm.free()
        ob_door = bpy.data.objects.new("ClsDoor", me)
        col_cls.objects.link(ob_door)
        ob_door.location = (-3.95, 0.6, 1.18)
        ob_door.data.materials.append(m_door)

        rb = est.build_single_human("ElBrian", (-1.1, -0.5, 0.0), do_rig=True)
        rm = est.build_single_human("MaestraVero", (0.8, 2.3, 0.0), do_rig=True)
        rmom = est.build_single_human("Mama", (0.8, 2.3, 0.0), do_rig=True)
        exam = _make_exam_paper("HojaExamenGigante", loc=(0.25, 1.75, 1.65), scale=1.9)
        esc.auditar_materiales_y_grafitis(scene)

        # Escena 5 (8.0 s, SUENO_RETRO): Maestra Vero con examen grande -> puerta desaparece!
        s5 = TMP / "H05_puerta_salon.mp4"
        if not s5.exists():
            with ut.RealidadTemporal("H05_SALON", scene=scene, seed=105):
                estn.aparecer_o_desaparecer_objeto(rmom["root"], 1, False)
                estn.aplicar_estilo_narrativo(scene, "SUENO_RETRO", subject_loc=(0.0, 1.0, 1.2))
                nf = 240
                cam = cp.make_preset_camera("Cam_H05", "dos_personajes", (-0.2, 1.0, 1.50), 0.0)
                cam.location = (-0.5, -3.5, 1.75)
                cam.rotation_euler = (mathutils.Vector((0.1, 1.5, 1.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
                scene.camera = cam
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    act.apply_acting(rm, f, (0.8, 2.3, 0.0), 0.15, emocion="explicar_idea", breath_t=t)
                    # En f=150 la puerta detrás de Brian desaparece!
                    estn.aparecer_o_desaparecer_objeto(ob_door, f, visible=(f < 145))
                    if f < 130:
                        act.apply_acting(rb, f, (-1.1, -0.5, 0.0), math.pi - 0.35, emocion="sorpresa_contenida", breath_t=t, perfil="ElBrian")
                    else:
                        act.apply_acting(rb, f, (-1.1, -0.5, 0.0), -math.pi * 0.45, emocion="ser_descubierto", breath_t=t, perfil="ElBrian")
                s5 = _render_clip(scene, "H05_puerta_salon", "SUENO_RETRO", nf)
        clips.append(s5)

        # Escena 6 (9.0 s, PESADILLA): Paredes crecen, Maestra -> Doña Rosaura, examen gigante, zoom a ojos!
        s6 = TMP / "H06_pesadilla.mp4"
        if not s6.exists():
            with ut.RealidadTemporal("H06_PESADILLA", scene=scene, seed=106):
                estn.aparecer_o_desaparecer_objeto(ob_door, 1, False)
                estn.aplicar_estilo_narrativo(scene, "PESADILLA", subject_loc=(0.0, 1.0, 1.2))
                klt = bpy.data.objects.get("Root_interior_salon_clases_KeyLight")
                if klt:
                    klt.data.color = (0.78, 0.22, 0.88)
                    klt.data.energy = 240.0
                nf = 270
                cam = ce.make_special_camera("Cam_H06", "inclinacion_dramatica", (0.0, 1.0, 1.55), 0.0, 1, nf)
                scene.camera = cam
                for f in range(1, nf + 1):
                    t = (f - 1) / 30.0
                    u = (f - 1) / max(1, nf - 1)
                    # Paredes del salón se vuelven cada vez más altas
                    estn.paredes_creciendo_pesadilla(root_cls, f, u, max_h_scale=2.5)
                    # Maestra Vero cambia repentinamente por Doña Rosaura en f=75!
                    estn.sustituir_personaje_en_corte(rm, rmom, f, switch_frame=75)
                    act.apply_acting(rm,   f, (0.8, 2.3, 0.0), 0.15, emocion="reclamar", breath_t=t)
                    act.apply_acting(rmom, f, (0.8, 2.3, 0.0), 0.15, emocion="enojo", breath_t=t, perfil="DonaRosaura")
                    # El examen crece a tamaño absurdo!
                    estn.cambiar_tamano_progresivo(exam, f, 1.9, 4.4, u)
                    # Brian corre sin avanzar + pupilas reducidas de terror cómico
                    estn.correr_sin_avanzar(rb, f, (-1.1, -0.5, 0.0), yaw=0.0, t=t)
                    fxc.set_ojos_reaccion(rb, "pupilas_reducidas" if f > 120 else "ojos_abiertos", frame=f)
                    # Últimos 80 frames: acercamiento directo a los ojos de Brian
                    if f <= 185:
                        cam.location = (-0.5, -3.5, 1.75)
                        tgt = mathutils.Vector((0.0, 1.1, 1.65 + 0.6 * u))
                    else:
                        u_z = (f - 185) / 85.0
                        cam.location = mathutils.Vector((-0.5, -3.5, 1.75)).lerp(mathutils.Vector((-1.1, -1.85, 2.08)), u_z)
                        tgt = mathutils.Vector((-1.1, -0.5, 2.06))
                    rot = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
                    rot.rotate_axis("Z", math.radians(10.0 * (1.0 - max(0.0, (f - 185) / 85.0))))
                    cam.rotation_euler = rot
                    cam.keyframe_insert(data_path="location", frame=f)
                    cam.keyframe_insert(data_path="rotation_euler", frame=f)
                s6 = _render_clip(scene, "H06_pesadilla", "PESADILLA", nf)
        clips.append(s6)
    else:
        clips += [TMP / "H05_puerta_salon.mp4", TMP / "H06_pesadilla.mp4"]

    # ---- ESCENAS 7 y 8 (REALIDAD OFICIAL: Despertar sobresaltado + Remate con Doña Rosaura y examen real) ----
    need_end = any(not (TMP / f"{k}.mp4").exists() for k in ("H07_despertar", "H08_remate"))
    if need_end:
        scene, _ = _base_setup_bedroom(night=False)
        loc_b = (0.0, 1.05, 0.25)
        loc_m = (-1.95, 0.15, 0.0)
        rb = est.build_single_human("ElBrian", loc_b, do_rig=True)
        vropa.aplicar_variante_ropa(rb["root"], "pijama", sin_gorra=True)
        rmom = est.build_single_human("Mama", loc_m, do_rig=True)
        exam_real = _make_exam_paper("HojaExamenReal", loc=(0, 0, 0), scale=0.85)
        rig_vivo.attach_prop(rmom, exam_real, tipo="cuaderno")
        esc.auditar_materiales_y_grafitis(scene)
        clt = esc.setup_char_lighting()

        # Escena 7 (6.5 s): Brian despierta sobresaltado, mira ambos lados y suspira aliviado
        s7 = TMP / "H07_despertar.mp4"
        if not s7.exists():
            estn.aparecer_o_desaparecer_objeto(rmom["root"], 1, False)
            nf = 195
            cam = cp.make_preset_camera("Cam_H07", "plano_medio", (0.0, 1.05, 1.55), 0.0)
            scene.camera = cam
            esc.aim_char_lighting(clt, loc_b, cam.location, mode="interior")
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                if f <= 55:
                    act.apply_acting(rb, f, loc_b, 0.0, emocion="despertar_sobresaltado", breath_t=t, seated=True, perfil="ElBrian")
                elif f <= 135:
                    yaw_look = 0.45 * math.sin((f - 55) * 0.10)
                    act.apply_acting(rb, f, loc_b, yaw_look, emocion="mirar_ambos_lados", breath_t=t, seated=True, perfil="ElBrian")
                else:
                    act.apply_acting(rb, f, loc_b, 0.0, emocion="aceptar_derrota", breath_t=t, seated=True, perfil="ElBrian", idle_intensity=0.4)
            s7 = _render_clip(scene, "H07_despertar", "REALIDAD", nf)
        clips.append(s7)

        # Escena 8 (8.0 s): Doña Rosaura aparece con examen normal -> Brian mira hoja -> mamá -> cámara (parpadeo lento)
        s8 = TMP / "H08_remate.mp4"
        if not s8.exists():
            estn.aparecer_o_desaparecer_objeto(rmom["root"], 1, True)
            nf = 240
            cam = cp.make_preset_camera("Cam_H08", "dos_personajes", (-0.85, 0.70, 1.50), 0.0)
            cam.location = (-0.6, -2.5, 1.72)
            cam.rotation_euler = (mathutils.Vector((-0.85, 0.75, 1.48)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.camera = cam
            esc.aim_char_lighting(clt, (-0.85, 0.70, 0.0), cam.location, mode="interior")
            grip = rig_vivo.get_grip_pose("cuaderno")
            for f in range(1, nf + 1):
                t = (f - 1) / 30.0
                act.apply_acting(
                    rmom, f, loc_m, math.pi * 0.35, emocion="esperar_respuesta", breath_t=t, perfil="DonaRosaura",
                    arm_l_override=grip.get("arm_l"), elbow_l_override=grip.get("elbow_l"),
                )
                if f <= 90:
                    # Brian mira la hoja y luego a mamá
                    act.apply_acting(rb, f, loc_b, -0.45, emocion="inmovil_sorpresa", breath_t=t, seated=True, look_target=rmom["root"], head_follow=0.18, perfil="ElBrian")
                elif f <= 165:
                    # Voltea lentamente directo a cámara con incredulidad
                    u = (f - 90) / 75.0
                    act.apply_acting_transition(rb, f, loc_b, -0.45 * (1.0 - u), "inmovil_sorpresa", "mirar_camara_cine", u, breath_t=t, seated=True, look_target=cam, head_follow=0.15, perfil="ElBrian")
                else:
                    # Parpadeo lento de incredulidad directo a la lente
                    blk = (192 <= f <= 204)
                    act.apply_acting(rb, f, loc_b, 0.0, emocion="mirar_camara_cine", breath_t=t, seated=True, look_target=cam, head_follow=0.12, blink_override=blk, perfil="ElBrian", idle_intensity=0.22)
            s8 = _render_clip(scene, "H08_remate", "REALIDAD", nf)
        clips.append(s8)
    else:
        clips += [TMP / "H07_despertar.mp4", TMP / "H08_remate.mp4"]

    # Ensamblar con transiciones narrativas oficiales (cerrar_ojos -> entrada sueño, puerta -> salón, entrada_pesadilla, despertar_repentino!)
    transitions = [
        "cerrar_ojos",          # H01 -> H02
        "corte_directo",        # H02 -> H03
        "corte_directo",        # H03 -> H04
        "puerta",               # H04 -> H05
        "entrada_pesadilla",    # H05 -> H06
        "despertar_repentino",  # H06 -> H07
        "corte_directo",        # H07 -> H08
    ]
    out_final = PROJ / "validacion_H_sueno_brian.mp4"
    trn.ensamblar_secuencia_con_transiciones(clips, transitions, out_final)
    print(f"OK! PRUEBA H LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_h()
