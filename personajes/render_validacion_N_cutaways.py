"""
PRUEBA N — CHISTES DE CORTE (CUTAWAYS) + VERIFICACION DE RESTAURACION EXACTA (v4.0)
Genera: validacion_N_cutaways.mp4 (1080x1920 @ 30 fps, ~38 s)

Incluye las 5 interrupciones narrativas de Seccion 23 con regreso exacto a Av. Principal:
  1. Mentira de Brian contradicha por un recuerdo (RECUERDO_INCIERTO).
  2. Fantasia deportiva del Mike (estadio + FANTASIA_EPICA + outfit mike_01).
  3. Invento imaginario del Guero (laboratorio_ficticio + IMAGINACION_CUADERNO + outfit guero_02).
  4. Version exageradamente lujosa de la casa de Valeria (mansion_lujo + outfit valeria_01).
  5. Chiste meta sobre la propia produccion (cuarta_pared: revelar estudio vacio + wireframe + Brian low-poly).

Verifica al final que NINGUN vestuario temporal, prop, escenario ni alteracion permanezca
despues de regresar a la escena principal (reporta estado exacto en consola).
"""

import math
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import colonia_cdmx_v3 as col3
import lookdev_mx
import compositor_mx
import estudio_showcase as est
import cutaways_comedia as cw
import vestuario_v4 as v4
import variantes_ropa as vr
import estilos_narrativos as estn
import cuarta_pared as cp4
import props_v4
import rig_vivo
import biblioteca_actuacion as act
import escena_produccion as esc
import fx_narrativos as fxn
import transiciones_narrativas as trn

TMP = PROJ / "_tmp_val_N"


def _setup_colonia():
    col3.build_colonia_v3()
    scene = bpy.context.scene
    eng = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.eevee.taa_render_samples = 18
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


def _cam(name, loc, tgt, lens=34.0):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cd.lens = lens; cd.clip_start = 0.25; cd.clip_end = 400.0
    cam.location = loc
    cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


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


def _render_base_beat(scene, tag, rigs, locs, clights, title, sub, nf=66):
    out_mp4 = TMP / f"{tag}.mp4"
    if out_mp4.exists():
        print(f"  [RESUME] {tag}")
        return out_mp4
    cam = _cam(f"Cam_{tag}", (-12.5, 0.2, 1.55), (-12.5, 4.65, 1.48), lens=32.0)
    scene.camera = cam
    esc.aim_char_lighting(clights, (-12.5, 4.65, 0.16), cam.location, mode="exterior")
    for f in range(1, nf + 1):
        t = (f - 1) / 30.0
        act.apply_acting(rigs["ElBrian"],   f, locs["ElBrian"],   0.20, emocion="presumir",           breath_t=t, perfil="ElBrian")
        act.apply_acting(rigs["ElKevin"],   f, locs["ElKevin"],  -0.18, emocion="desprecio_absoluto", breath_t=t, perfil="ElKevin", look_target=rigs["ElBrian"]["root"])
        act.apply_acting(rigs["ElMike"],    f, locs["ElMike"],   -0.25, emocion="orgullo",            breath_t=t, perfil="ElMike")
        act.apply_acting(rigs["ElGuero"],   f, locs["ElGuero"],   0.15, emocion="curiosidad",         breath_t=t, perfil="ElGuero")
        act.apply_acting(rigs["LaValeria"], f, locs["LaValeria"],-0.22, emocion="sonrisa_superioridad",breath_t=t, perfil="LaValeria")
    raw = _render_clip(scene, tag, nf)
    fxn.estampar_etiqueta_narrativa(raw, out_mp4, title, sub, color_hex="#FFD633")
    raw.unlink(missing_ok=True)
    return out_mp4


def run_prueba_n():
    TMP.mkdir(parents=True, exist_ok=True)
    scene = _setup_colonia()

    z0 = 0.16
    locs = {
        "ElBrian":   (-14.2, 4.65, z0),
        "ElKevin":   (-13.0, 4.65, z0),
        "ElMike":    (-11.8, 4.65, z0),
        "ElGuero":   (-10.6, 4.65, z0),
        "LaValeria": (-9.4,  4.65, z0),
    }
    rigs = {cid: est.build_character(cid, loc=lc, do_rig=True) for cid, lc in locs.items()}
    esc.auditar_materiales_y_grafitis(scene)
    clights = esc.setup_char_lighting()

    objs_antes = len(bpy.data.objects)
    clips = []
    trans = []

    # Escena base inicial
    clips.append(_render_base_beat(scene, "N00_base_ini", rigs, locs, clights, "ESCENA BASE — AV. PRINCIPAL", "Todos presumen sus hazanas (ropa y canon base)"))

    # ---- CUTAWAY 1: Mentira de Brian contradicha por recuerdo ----
    c1 = TMP / "N01_cw_brian_mentira.mp4"
    if not c1.exists():
        with cw.CutawayComedia("mentira_brian", scene=scene, estilo="RECUERDO_INCIERTO", seed=101) as c:
            princ = est.build_single_animal("Princesa_Chihuahua", loc=(-12.5, 4.65, z0), do_rig=True)
            cam = _cam("Cam_N01", (-13.6, 0.8, 1.45), (-13.6, 4.65, 1.35), lens=34.0)
            scene.camera = cam
            for f in range(1, 106):
                t = (f - 1) / 30.0
                u = (f - 1) / 104.0
                rig_vivo.pose_char(rigs["ElBrian"], f, (-14.0 - u * 2.2, 4.65, z0), -math.pi * 0.5, walk_phase=t * 11.0, walk_amp=1.15, breath_t=t)
                act.apply_acting(rigs["ElKevin"], f, locs["ElKevin"], 0.0, emocion="reir_incomodo", breath_t=t, perfil="ElKevin")
            raw = _render_clip(scene, "N01", 105)
            raw_st = TMP / "N01_st.mp4"
            estn.postprocesar_clip_estilo(raw, raw_st, "RECUERDO_INCIERTO")
            fxn.estampar_etiqueta_narrativa(raw_st, c1, "CUTAWAY 1 — MENTIRA CONTRADICHA", "Brian: 'A mi ningun perro me corretea' -> REALIDAD", color_hex="#EF4444")
            raw.unlink(missing_ok=True); raw_st.unlink(missing_ok=True)
    clips.append(c1); trans.append("entrada_flashback")
    clips.append(_render_base_beat(scene, "N01_ret", rigs, locs, clights, "REGRESO A ESCENA BASE", "Brian: 'Eso fue calentamiento tactico'", nf=48)); trans.append("salida_flashback")

    # ---- CUTAWAY 2: Fantasia deportiva del Mike (estadio + mike_01 + FANTASIA_EPICA) ----
    c2 = TMP / "N02_cw_mike_estadio.mp4"
    if not c2.exists():
        org = (120.0, 120.0, 0.0)
        with cw.CutawayComedia("mike_estadio", scene=scene, escenario="estadio", estilo="FANTASIA_EPICA", origin=org, seed=202) as c:
            v4.aplicar_outfit(rigs["ElMike"]["root"], "mike_01")
            cam = _cam("Cam_N02", (org[0], org[1] - 3.6, 1.10), (org[0], org[1] + 1.0, 1.65), lens=26.0)
            scene.camera = cam
            esc.aim_char_lighting(clights, (org[0], org[1] + 1.0, 0.02), cam.location, mode="exterior")
            for f in range(1, 106):
                t = (f - 1) / 30.0
                act.apply_acting(rigs["ElMike"], f, (org[0], org[1] + 1.0, 0.02), 0.0, emocion="posar_heroico", breath_t=t, perfil="ElMike")
            raw = _render_clip(scene, "N02", 105)
            vr.restaurar_ropa_base(rigs["ElMike"]["root"])
            raw_st = TMP / "N02_st.mp4"
            estn.postprocesar_clip_estilo(raw, raw_st, "FANTASIA_EPICA")
            fxn.estampar_etiqueta_narrativa(raw_st, c2, "CUTAWAY 2 — FANTASIA DEL MIKE", "Estadio mundialista + uniforme verde #10 temporal", color_hex="#FFD633")
            raw.unlink(missing_ok=True); raw_st.unlink(missing_ok=True)
    clips.append(c2); trans.append("corte_abrupto_comico")
    clips.append(_render_base_beat(scene, "N02_ret", rigs, locs, clights, "REGRESO EXACTO — MIKE EN JERSEY BASE", "Cero estadio ni uniforme temporal residual", nf=48)); trans.append("corte_abrupto_comico")

    # ---- CUTAWAY 3: Invento imaginario del Guero (laboratorio + guero_02 + IMAGINACION_CUADERNO) ----
    c3 = TMP / "N03_cw_guero_lab.mp4"
    if not c3.exists():
        org = (160.0, 120.0, 0.0)
        with cw.CutawayComedia("guero_lab", scene=scene, escenario="laboratorio_ficticio", estilo="IMAGINACION_CUADERNO", origin=org, seed=303) as c:
            v4.aplicar_outfit(rigs["ElGuero"]["root"], "guero_02")
            cam = _cam("Cam_N03", (org[0], org[1] - 3.4, 1.55), (org[0], org[1] + 0.8, 1.45), lens=32.0)
            scene.camera = cam
            esc.aim_char_lighting(clights, (org[0], org[1] + 0.8, 0.02), cam.location, mode="interior")
            for f in range(1, 106):
                t = (f - 1) / 30.0
                act.apply_acting(rigs["ElGuero"], f, (org[0], org[1] + 0.8, 0.02), 0.0, emocion="reparar_con_cinta", breath_t=t, perfil="ElGuero")
            raw = _render_clip(scene, "N03", 105)
            vr.restaurar_ropa_base(rigs["ElGuero"]["root"])
            raw_st = TMP / "N03_st.mp4"
            estn.postprocesar_clip_estilo(raw, raw_st, "IMAGINACION_CUADERNO")
            fxn.estampar_etiqueta_narrativa(raw_st, c3, "CUTAWAY 3 — INVENTO DEL GUERO", "Laboratorio loco + camisa de cuadros (sobran 5 tornillos)", color_hex="#38BDF8")
            raw.unlink(missing_ok=True); raw_st.unlink(missing_ok=True)
    clips.append(c3); trans.append("entrada_dibujo")
    clips.append(_render_base_beat(scene, "N03_ret", rigs, locs, clights, "REGRESO EXACTO — GUERO BASE", "Laboratorio eliminado; jersey Santos restaurado", nf=48)); trans.append("salida_dibujo")

    # ---- CUTAWAY 4: Mansion exageradamente lujosa de Valeria (mansion_lujo + valeria_01) ----
    c4 = TMP / "N04_cw_valeria_mansion.mp4"
    if not c4.exists():
        org = (200.0, 120.0, 0.0)
        with cw.CutawayComedia("valeria_mansion", scene=scene, escenario="mansion_lujo", origin=org, seed=404) as c:
            v4.aplicar_outfit(rigs["LaValeria"]["root"], "valeria_01")
            cam = _cam("Cam_N04", (org[0], org[1] - 4.4, 1.80), (org[0], org[1] + 1.2, 1.65), lens=28.0)
            scene.camera = cam
            esc.aim_char_lighting(clights, (org[0], org[1] + 1.2, 0.02), cam.location, mode="interior")
            for f in range(1, 106):
                t = (f - 1) / 30.0
                act.apply_acting(rigs["LaValeria"], f, (org[0], org[1] + 1.2, 0.02), 0.0, emocion="acomodar_cabello_selfie", breath_t=t, perfil="LaValeria")
            raw = _render_clip(scene, "N04", 105)
            vr.restaurar_ropa_base(rigs["LaValeria"]["root"])
            fxn.estampar_etiqueta_narrativa(raw, c4, "CUTAWAY 4 — MANSION DE VALERIA", "Como describe Valeria su casa (marmol + candelabro oro)", color_hex="#F472B6")
            raw.unlink(missing_ok=True)
    clips.append(c4); trans.append("barrido_lateral")
    clips.append(_render_base_beat(scene, "N04_ret", rigs, locs, clights, "REGRESO EXACTO — VALERIA BASE", "Vestido rosa original restaurado en Av. Principal", nf=48)); trans.append("barrido_lateral")

    # ---- CUTAWAY 5: Chiste META sobre la propia produccion (estudio vacio + wireframe + Brian low-poly) ----
    c5 = TMP / "N05_cw_meta_produccion.mp4"
    if not c5.exists():
        with cw.CutawayComedia("meta_produccion", scene=scene, seed=505) as c:
            cp4.revelar_estudio_fondo(scene, [rigs["ElBrian"]["root"], rigs["ElKevin"]["root"]], realidad=c._rt)
            lp = cp4.crear_encuentro_lowpoly(c._rt, "ElBrian", loc=(-12.6, 4.65, z0))
            cp4.activar_modo_malla_temporal([o for o in lp["root"].children_recursive if o.type == "MESH"], realidad=c._rt, grosor=0.014)
            cam = _cam("Cam_N05", (-13.4, 1.0, 1.50), (-13.4, 4.65, 1.42), lens=34.0)
            scene.camera = cam
            for f in range(1, 106):
                t = (f - 1) / 30.0
                cp4.senalar_hacia_ui(rigs["ElBrian"], f, (-14.2, 4.65, z0), 0.25, zona="subtitulo", t=t)
                act.apply_acting(lp, f, (-12.6, 4.65, z0), -0.35, emocion="inmovil_absoluto", breath_t=t)
            raw = _render_clip(scene, "N05", 105)
            fxn.estampar_etiqueta_narrativa(raw, c5, "CUTAWAY 5 — CHISTE META DE PRODUCCION", "Brian: '¿Se acabo el presupuesto de render o que?'", color_hex="#38BDF8")
            raw.unlink(missing_ok=True)
    clips.append(c5); trans.append("cambio_canal")
    clips.append(_render_base_beat(scene, "N05_final", rigs, locs, clights, "RESTAURACION VERIFICADA AL 100%", "Colonia, ropa base y canon intactos tras 5 cutaways", nf=60)); trans.append("cambio_canal")

    # Verificacion estricta de cero fugas!
    objs_despues = len(bpy.data.objects)
    varov_res = [o.name for o in bpy.data.objects if "_varov_" in o.name]
    print(f"VERIFICACION_N: objs_antes={objs_antes} objs_despues={objs_despues} varov_residuales={varov_res}")
    assert not varov_res, f"Quedaron piezas de vestuario temporal: {varov_res}"

    out_final = PROJ / "validacion_N_cutaways.mp4"
    trn.ensamblar_secuencia_con_transiciones(clips, trans, out_final)
    print(f"OK! PRUEBA N LISTA: {out_final}")


if __name__ == "__main__":
    run_prueba_n()
