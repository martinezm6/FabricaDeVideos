"""
DIRECTOR'S CUT (v2) — Episodio Piloto: "La Escalade de la Valeria" (33.09s | 1080x1920 @ 30fps)
Aprovecha TODA la suite nueva del estudio:
  1. Rhubarb Lip Sync real por fonemas (assets/piloto_lipsync.json -> 204 fonemas exactos)
  2. Biblioteca de Poses expresivas (biblioteca_poses.json) interpoladas con smoothstep
  3. FX comicos 3D (fx_comedia.py): signo '!' amarillo con rebote sobre Brian, gota de sudor azul
     deslizandose al justificarse, nube de polvo low-poly en el paso vehicular + flamas/humo de fogata
  4. Compositor cinematografico nativo Blender 5.3 (compositor_mx.py): Bloom suave en fogata/LEDs/FX
  5. Direccion de cine en 11 PLANOS DINAMICOS con camaras independientes en Timeline Markers:
       C01: Contrapicado heroico Brian + Motoneta tuneada en primer plano
       C02: Plano abierto a tres en Av. Insurgentes del Sur (Pesero + Taxi + La Guadalupana)
       C03: Plano medio de Kevin asintiendo entusiasmado
       C04: Over-the-shoulder hacia Mike burlandose y señalando hacia la cancha
       C05: REVEAL bajo cinematografico de la Cadillac Escalade negra (parrilla cromada + LEDs) -> Valeria
       C06: Plano medio de Valeria caminando con estilo hacia su camioneta
       C07: Reaccion de impacto: Signo '!' amarillo sobre Brian + Kevin boquiabierto + Mike riendose
       C08: Plano cerrado de Brian excusandose con GOTA DE SUDOR azul deslizandose
       C09: Plano abierto de Callejon del Aguacate (El Punto, tenis, graffitis, bache-llanta y fogata)
       C10: Plano medio calido de Don Beto filosofando junto al fuego parpadeante
       C11: Cierre 4ta pared de Brian con push-in suave y parpadeo lento dramatico
"""

import json
import math
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
ASSETS = PROJ / "assets"
TMP_DIR = HERE / "_tmp_piloto_v2_frames"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_homeless_barrio
import colonia_cdmx
import compositor_mx
import fx_comedia
import lipsync_rhubarb
import rig_vivo


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


def make_cam(name):
    cdata = bpy.data.cameras.new(name)
    cdata.clip_start = 0.25
    cdata.clip_end = 400.0
    cdata.dof.use_dof = True
    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    return cobj


def key_cam(cam, f, loc, tgt, lens, fstop):
    cam.location = mathutils.Vector(loc)
    cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.focus_distance = (mathutils.Vector(tgt) - cam.location).length
    cam.data.dof.aperture_fstop = fstop
    cam.keyframe_insert(data_path="location", frame=f)
    cam.keyframe_insert(data_path="rotation_euler", frame=f)
    cam.data.keyframe_insert(data_path="lens", frame=f)
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)
    cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def mouth_from_rhubarb(ls_data, personaje, t):
    """Obtiene apertura exacta de boca desde los fonemas de Rhubarb Lip Sync."""
    for seg in ls_data.values():
        if seg["personaje"] == personaje and seg["start"] <= t <= seg["end"]:
            return lipsync_rhubarb.mouth_open_at(seg["cues"], t - seg["start"])
    return 0.0


def build_fogata_y_adictos():
    """Los 4 adictos sentados alrededor del tambo quemando basura con flamas emisivas, humo y luz calida."""
    tambo = bpy.data.objects.get("tambo_esquina")
    fx, fy = -34.2, 15.1
    if tambo:
        tambo.location = (fx, fy, 0.44)

    m_fire1 = build_lineup.make_mat("MX_FireO", (1.0, 0.36, 0.04, 1.0), 0.3)
    m_fire2 = build_lineup.make_mat("MX_FireY", (1.0, 0.85, 0.16, 1.0), 0.3)
    m_smoke = build_lineup.make_mat("MX_Smoke", (0.56, 0.56, 0.58, 1.0), 0.95)
    for m, em in ((m_fire1, 4.2), (m_fire2, 5.5)):
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Emission Strength"].default_value = em

    flames = [
        colonia_cdmx.add_cone("fog_f1", 0.23, 0.02, 0.58, (fx, fy, 1.06), m_fire1, verts=7),
        colonia_cdmx.add_cone("fog_f2", 0.16, 0.02, 0.44, (fx + 0.08, fy - 0.06, 1.03), m_fire2, verts=7),
        colonia_cdmx.add_cone("fog_f3", 0.12, 0.02, 0.36, (fx - 0.09, fy + 0.05, 1.00), m_fire1, verts=7),
    ]
    smokes = [
        colonia_cdmx.fast_ico(f"fog_s{i}", 0.16 + i * 0.05, (fx, fy, 1.45 + i * 0.45), m_smoke, subdiv=1)
        for i in range(4)
    ]
    bpy.ops.object.light_add(type="POINT", location=(fx, fy, 1.38))
    fire_light = bpy.context.object
    fire_light.data.color = (1.0, 0.46, 0.12)
    fire_light.data.energy = 150.0
    fire_light.data.shadow_soft_size = 0.45

    mk = build_homeless_barrio.make_mat
    s_m = mk("H_SM", (0.52, 0.34, 0.22, 1))
    s_t = mk("H_ST", (0.66, 0.46, 0.32, 1))
    s_o = mk("H_SO", (0.42, 0.27, 0.18, 1))
    h_g = mk("H_HG", (0.36, 0.34, 0.32, 1))
    h_n = mk("H_HN", (0.10, 0.09, 0.09, 1))
    h_c = mk("H_HC", (0.24, 0.16, 0.10, 1))
    sh_d = mk("H_ShD", (0.18, 0.17, 0.16, 1))

    build_homeless_barrio.make_homeless("DonBeto", (-34.8, 16.05, -0.18), s_m, h_g,
                                        mk("DB_sh", (0.42, 0.38, 0.28, 1)), mk("DB_pa", (0.24, 0.24, 0.26, 1)), sh_d,
                                        beard_mat=h_g, hat_mat=mk("DB_ht", (0.30, 0.26, 0.22, 1)), bottle=True, height=0.96)
    bpy.data.objects["DonBeto"].rotation_euler = (0, 0, 0.35)

    build_homeless_barrio.make_homeless("ElFlaco", (-33.5, 16.0, -0.22), s_o, h_n,
                                        mk("EF_sh", (0.28, 0.34, 0.30, 1)), mk("EF_pa", (0.20, 0.22, 0.28, 1)), sh_d,
                                        hat_mat=mk("EF_ht", (0.36, 0.18, 0.18, 1)), torso_w=0.48, height=1.00)
    bpy.data.objects["ElFlaco"].rotation_euler = (0, 0, -0.45)

    build_homeless_barrio.make_homeless("ElChuy", (-32.7, 15.2, -0.26), s_t, h_c,
                                        mk("EC_sh", (0.46, 0.30, 0.22, 1)), mk("EC_pa", (0.26, 0.24, 0.20, 1)), sh_d,
                                        beard_mat=h_c, cardboard=True, height=0.92)
    bpy.data.objects["ElChuy"].rotation_euler = (0, 0, -1.15)

    build_homeless_barrio.make_homeless("ElGuicho", (-35.6, 15.2, -0.24), s_m, h_n,
                                        mk("EG_sh", (0.32, 0.28, 0.40, 1)), mk("EG_pa", (0.22, 0.24, 0.22, 1)), sh_d,
                                        jacket_mat=mk("EG_jk", (0.34, 0.26, 0.18, 1)), hat_mat=mk("EG_ht", (0.48, 0.18, 0.16, 1)),
                                        bottle=True, height=0.94)
    bpy.data.objects["ElGuicho"].rotation_euler = (0, 0, 1.15)

    return flames, smokes, fire_light


def main():
    meta = json.loads((ASSETS / "piloto_tiempos.json").read_text(encoding="utf-8"))
    ls_data = json.loads((ASSETS / "piloto_lipsync.json").read_text(encoding="utf-8"))
    poses = json.loads((HERE / "biblioteca_poses.json").read_text(encoding="utf-8"))
    FPS = float(meta["fps"])
    TOTAL = int(meta["total_frames"])

    TMP_DIR.mkdir(exist_ok=True)
    for old in TMP_DIR.glob("*.png"):
        old.unlink()

    # 1. Cargar modelos aprobados
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    keep = {"ElBrian", "ElMike", "ElKevin", "LaValeria"}
    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.parent is None and o.name not in keep:
            colonia_cdmx.hide_recursive(o)

    brian = rig_vivo.rig_vivo(bpy.data.objects["ElBrian"])
    mike = rig_vivo.rig_vivo(bpy.data.objects["ElMike"])
    kevin = rig_vivo.rig_vivo(bpy.data.objects["ElKevin"])
    valeria = rig_vivo.rig_vivo(bpy.data.objects["LaValeria"])

    # 2. Construir Colonia San Judas del Sur + LookDev PBR + Fogata + FX comicos + Compositor 5.3!
    colonia_cdmx.build_colonia_cdmx()
    scene = bpy.context.scene
    colonia_cdmx.setup_colonia_lookdev(scene)
    flames, smokes, fire_light = build_fogata_y_adictos()
    compositor_mx.setup_compositor_mx(scene, mood="dia_cdmx", bloom_strength=0.22)

    # Hacer que los LEDs de la Escalade tengan emision sutil para brillar con el Bloom del Compositor!
    m_led = bpy.data.materials.get("MX_LedW")
    if m_led:
        bsdf = m_led.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.98, 0.90, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 3.2

    # Reposicionar motoneta del Brian para lucirla en primer plano en C01
    moto = bpy.data.objects.get("MotonetaBrian")
    if moto:
        moto.location = (-4.45, -1.65, 0.0)
        moto.rotation_euler = (0.0, 0.0, 0.72)

    # FX comicos 3D (fx_comedia.py): Signo '!' sobre Brian, Gota de sudor en su sien, Nube de polvo!
    fx_alert = fx_comedia.add_signo_exclamacion("FX_BrianAlert", loc=(-3.55, 0.25, 2.75))
    fx_sudor = fx_comedia.add_gota_sudor("FX_BrianSudor", loc=(-3.22, -0.05, 2.15))
    fx_polvo = fx_comedia.add_nube_polvo("FX_PolvoCalle", loc=(0.0, 4.5, 0.15))

    pesero = bpy.data.objects.get("PeseroCDMX")
    taxi = bpy.data.objects.get("TaxiCDMX")
    paloma = bpy.data.objects.get("Paloma")
    don_beto = bpy.data.objects.get("DonBeto")
    el_flaco = bpy.data.objects.get("ElFlaco")
    el_guicho = bpy.data.objects.get("ElGuicho")

    # 3. 11 PLANOS DE DIRECCION DE CINE (camaras independientes en Timeline Markers!)
    # (id, start_s, end_s)
    SHOTS = [
        ("C01", 0.000, 2.750),   # Contrapicado heroico Brian + Motoneta tuneada
        ("C02", 2.750, 5.550),   # Plano abierto a tres en Av. Insurgentes + trafico
        ("C03", 5.550, 7.954),   # Plano medio de Kevin asintiendo feliz
        ("C04", 7.954, 12.197),  # Over-the-shoulder hacia Mike burlandose y señalando
        ("C05", 12.197, 14.550), # REVEAL bajo cinematografico de la Escalade negra -> Valeria
        ("C06", 14.550, 17.508), # Plano medio de Valeria caminando hacia la Escalade
        ("C07", 17.508, 20.489), # Reaccion impacto: Signo '!' sobre Brian + Kevin asombrado
        ("C08", 20.489, 23.904), # Plano cerrado de Brian nervioso con GOTA DE SUDOR
        ("C09", 23.904, 26.100), # Plano abierto Callejon del Aguacate (fogata, graffitis, tenis, bache)
        ("C10", 26.100, 28.448), # Plano medio calido de Don Beto junto a la fogata
        ("C11", 28.448, 33.090), # Cierre 4ta pared Brian + push-in + parpadeo lento
    ]
    cams = {sid: make_cam(f"Cam_{sid}") for sid, _, _ in SHOTS}
    scene.camera = cams["C01"]
    scene.timeline_markers.clear()
    for sid, s0, _ in SHOTS:
        sf = max(1, int(round(s0 * FPS)) + 1)
        mk = scene.timeline_markers.new(sid, frame=sf)
        mk.camera = cams[sid]

    scene.frame_start = 1
    scene.frame_end = TOTAL
    scene.render.fps = int(FPS)

    # 4. Animacion frame por frame
    for f in range(1, TOTAL + 1):
        t = (f - 1) / FPS

        # Determinar plano actual y progreso u (0..1)
        cur_sid, s0, s1 = SHOTS[-1]
        for sid, a, b in SHOTS:
            if a <= t < b:
                cur_sid, s0, s1 = sid, a, b
                break
        u = max(0.0, min(1.0, (t - s0) / max(0.05, s1 - s0)))

        # --- FONDO VIVO (Pesero, Taxi + Nube de polvo, Paloma, Fogata y Adictos) ---
        if pesero:
            pesero.location = (18.0 - ((t * 2.6) % 52.0), 10.1, -0.14)
            pesero.keyframe_insert(data_path="location", frame=f)
        if taxi:
            tx_pos = -16.0 + ((t * 3.4) % 56.0)
            taxi.location = (tx_pos, 4.5, -0.12)
            taxi.keyframe_insert(data_path="location", frame=f)
            # Nube de polvo detras del escape del taxi (visible al pasar en C02)
            p_sc = 0.55 + 0.35 * abs(math.sin(t * 6.0))
            fx_polvo.location = (tx_pos - 2.3, 4.5, 0.25 + 0.12 * abs(math.sin(t * 5.0)))
            fx_polvo.scale = (p_sc, p_sc, p_sc)
            fx_polvo.keyframe_insert(data_path="location", frame=f)
            fx_polvo.keyframe_insert(data_path="scale", frame=f)
        if paloma:
            peck = max(0.0, math.sin(t * 7.0)) ** 4
            paloma.location = (-2.65 + math.sin(t * 0.8) * 0.12, 1.45, peck * 0.04)
            paloma.rotation_euler = (peck * 0.35, 0.0, 0.4)
            paloma.keyframe_insert(data_path="location", frame=f)
            paloma.keyframe_insert(data_path="rotation_euler", frame=f)

        # Fogata viva parpadeando (flamas, humo y luz calida)
        for fi, fl in enumerate(flames):
            sc = 0.80 + 0.36 * abs(math.sin(t * (10.0 + fi * 3.5) + fi))
            fl.scale = (1.0, 1.0, sc)
            fl.keyframe_insert(data_path="scale", frame=f)
        for si, sm in enumerate(smokes):
            cy = (t * 0.65 + si * 0.25) % 1.0
            sm.location = (-34.2 + math.sin(t * 2.2 + si) * 0.16, 15.1, 1.38 + cy * 1.65)
            sm.scale = (0.55 + cy * 0.95, 0.55 + cy * 0.95, 0.55 + cy * 0.95)
            sm.keyframe_insert(data_path="location", frame=f)
            sm.keyframe_insert(data_path="scale", frame=f)
        fire_light.data.energy = 135.0 + 55.0 * math.sin(t * 15.0)
        fire_light.data.keyframe_insert(data_path="energy", frame=f)

        # Adictos interactuando alrededor de la fogata
        db_mouth = mouth_from_rhubarb(ls_data, "DON_BETO", t)
        if don_beto:
            nod = 0.07 * math.sin(t * 7.0) * (1.0 if db_mouth > 0.1 else 0.25)
            don_beto.rotation_euler = (nod, 0.0, 0.35 + 0.10 * math.sin(t * 2.5))
            don_beto.keyframe_insert(data_path="rotation_euler", frame=f)
        if el_flaco:
            el_flaco.rotation_euler = (0.06 * math.sin(t * 2.4 + 0.5), 0.0, -0.45)
            el_flaco.keyframe_insert(data_path="rotation_euler", frame=f)
        if el_guicho:
            el_guicho.rotation_euler = (0.05 * math.sin(t * 3.0 + 1.2), 0.0, 1.15 + 0.08 * math.sin(t * 1.8))
            el_guicho.keyframe_insert(data_path="rotation_euler", frame=f)

        # --- LIP-SYNC REAL DE RHUBARB PARA CADA PERSONAJE ---
        b_open = mouth_from_rhubarb(ls_data, "BRIAN", t)
        k_open = mouth_from_rhubarb(ls_data, "KEVIN", t)
        m_open = mouth_from_rhubarb(ls_data, "MIKE", t)
        v_open = mouth_from_rhubarb(ls_data, "VALERIA", t)

        # --- POSES DE BIBLIOTECA + ACTING RICO (RIG VIVO) ---
        # BRIAN: presumido (C01-C03) -> gira mirando a cancha (C04) -> panico + '!' (C07) -> nervioso + sudor (C08) -> resignado_4ta_pared (C11)
        if cur_sid in ("C01", "C02", "C03"):
            p = poses["presumido"]
            b_yaw = -0.35 if cur_sid != "C01" else -0.18
            b_lean = tuple(p["torso_lean"])
            b_head = (p["head_rot"][0], p["head_rot"][1], p["head_rot"][2] + (0.14 * math.sin(t * 3.5) if b_open > 0.1 else 0.0))
            b_al = (p["arm_l"][0] + (0.28 * math.sin(t * 5.0) if b_open > 0.1 else 0.0), p["arm_l"][1], 0.0)
            b_ar = (p["arm_r"][0] + (0.25 * math.cos(t * 4.5) if b_open > 0.1 else 0.0), p["arm_r"][1], 0.0)
            b_brow = p["brow_lift"]
        elif cur_sid == "C04":
            # Brian sigue con la mirada el dedo de Mike hacia la cancha (+X)
            look = smoothstep((u - 0.25) / 0.35)
            b_yaw = lerp(-0.35, -0.78, look)
            b_lean = (0.02, 0.0, 0.0)
            b_head = (0.02, 0.0, lerp(-0.15, -0.45, look))
            b_al, b_ar, b_brow = (-0.25, -0.05, 0.0), (-0.25, 0.05, 0.0), 0.02 * look
        elif cur_sid == "C07":
            p = poses["panico"]
            pop = smoothstep(u / 0.22)
            b_yaw = -0.35
            b_lean = lerp3((0, 0, 0), p["torso_lean"], pop)
            b_head = lerp3((0, 0, 0), p["head_rot"], pop)
            b_al = lerp3((-0.3, 0, 0), p["arm_l"], pop)
            b_ar = lerp3((-0.3, 0, 0), p["arm_r"], pop)
            b_brow = p["brow_lift"] * pop
        elif cur_sid == "C08":
            p = poses["nervioso"]
            b_yaw = -0.25
            b_lean = tuple(p["torso_lean"])
            b_head = (p["head_rot"][0], p["head_rot"][1], p["head_rot"][2] + 0.12 * math.sin(t * 6.0))
            b_al = (p["arm_l"][0] - 0.35 * abs(math.sin(t * 5.5)), p["arm_l"][1], 0.0)
            b_ar = (p["arm_r"][0] - 0.30 * abs(math.cos(t * 5.0)), p["arm_r"][1], 0.0)
            b_brow = p["brow_lift"]
        elif cur_sid == "C11":
            p = poses["resignado_4ta_pared"]
            turn = smoothstep(u / 0.20)
            b_yaw = lerp(-0.28, -0.04, turn)
            b_lean = lerp3((0, 0, 0), p["torso_lean"], turn)
            b_head = lerp3((0, 0, -0.2), p["head_rot"], turn)
            b_al = lerp3((-0.25, 0, 0), p["arm_l"], turn)
            b_ar = lerp3((-0.25, 0, 0), p["arm_r"], turn)
            b_brow = p["brow_lift"] * turn
        else:
            b_yaw, b_lean, b_head, b_al, b_ar, b_brow = -0.35, (0, 0, 0), (0, 0, 0), (-0.25, 0, 0), (-0.25, 0, 0), 0.0

        b_blink = (f % 85 in (28, 29, 30)) or (cur_sid == "C11" and TOTAL - 32 <= f <= TOTAL - 25)
        rig_vivo.apply_living_frame(
            brian, f, (-3.55, 0.25, 0.0), b_yaw,
            breath_t=t, torso_lean=b_lean, head_rot=b_head,
            arm_l=b_al, arm_r=b_ar, blink=b_blink, brow_lift=b_brow, talk_open=b_open,
        )

        # FX 1: Signo '!' amarillo brillante con rebote elastico en C07 sobre Brian!
        if cur_sid == "C07" and u < 0.72:
            bounce = smoothstep(u / 0.14) * (1.0 + 0.28 * math.sin(u * 18.0) * max(0.0, 1.0 - u * 2.0))
            fx_alert.location = (-3.55, 0.25, 2.75 + 0.12 * bounce)
            fx_alert.scale = (bounce, bounce, bounce)
        else:
            fx_alert.location = (-3.55, 0.25, -20.0)
            fx_alert.scale = (0.001, 0.001, 0.001)
        fx_alert.keyframe_insert(data_path="location", frame=f)
        fx_alert.keyframe_insert(data_path="scale", frame=f)

        # FX 2: Gota de sudor azul deslizandose por la sien de Brian en C08!
        if cur_sid == "C08":
            drop = smoothstep(u)
            s_sc = 1.15 * smoothstep(u / 0.12)
            fx_sudor.location = (-3.22, -0.08, 2.28 - drop * 0.28)
            fx_sudor.scale = (s_sc, s_sc, s_sc)
        else:
            fx_sudor.location = (-3.22, -0.08, -20.0)
            fx_sudor.scale = (0.001, 0.001, 0.001)
        fx_sudor.keyframe_insert(data_path="location", frame=f)
        fx_sudor.keyframe_insert(data_path="scale", frame=f)

        # MIKE: escuchando_esceptico (C01-C03) -> burlandose (C04, C07-C08)
        if cur_sid == "C04":
            pm = poses["burlandose"]
            pt = smoothstep(u / 0.20)
            m_lean = lerp3((0, 0, 0), pm["torso_lean"], pt)
            m_head = lerp3((0, 0, 0.15), pm["head_rot"], pt)
            m_al = lerp3((-0.4, 0.1, 0), pm["arm_l"], pt)
            m_ar = tuple(pm["arm_r"])
            m_brow = pm["brow_lift"] * pt
        elif cur_sid in ("C07", "C08"):
            laugh = 0.08 * math.sin(t * 14.0)
            m_lean, m_head = (-0.06 + laugh, 0.04, 0.0), (0.06 - laugh, 0.0, 0.28)
            m_al, m_ar, m_brow = (-0.75, 0.15, 0.0), (-0.45, -0.10, 0.0), 0.035
        else:
            pm = poses["escuchando_esceptico"]
            m_lean, m_head = tuple(pm["torso_lean"]), tuple(pm["head_rot"])
            m_al, m_ar, m_brow = tuple(pm["arm_l"]), tuple(pm["arm_r"]), pm["brow_lift"]
        rig_vivo.apply_living_frame(
            mike, f, (-4.95, 0.30, 0.0), 0.55,
            breath_t=t + 0.7, torso_lean=m_lean, head_rot=m_head,
            arm_l=m_al, arm_r=m_ar, blink=(f % 92 in (18, 19, 20)),
            brow_lift=m_brow, talk_open=m_open,
        )

        # KEVIN: asintiendo feliz (C03) -> asombrado/panico (C07) -> esceptico (C08)
        if cur_sid == "C03":
            k_head = (0.08 * math.sin(t * 8.0), 0.0, -0.15)
            k_al, k_ar, k_brow = (-0.55, 0.12, 0.0), (-0.95, -0.12, 0.0), 0.03
        elif cur_sid == "C07":
            k_head = (0.06, 0.0, -0.25)
            k_al, k_ar, k_brow = (-0.95, 0.18, 0.0), (-0.85, -0.18, 0.0), 0.055
        else:
            k_head = (0.0, 0.0, -0.20)
            k_al, k_ar, k_brow = (-0.30, 0.08, 0.0), (-0.30, -0.08, 0.0), 0.01
        rig_vivo.apply_living_frame(
            kevin, f, (-2.45, 0.45, 0.0), -0.58,
            breath_t=t + 1.3, head_rot=k_head, arm_l=k_al, arm_r=k_ar,
            blink=(f % 77 in (42, 43)), brow_lift=k_brow, talk_open=k_open,
        )

        # VALERIA (Zona Pudiente): camina con actitud fresa hacia su Escalade en C05-C06!
        if cur_sid in ("C05", "C06"):
            v_prog = max(0.0, min(1.0, (t - 12.197) / 4.2))
            vx = lerp(34.6, 35.8, smoothstep(v_prog))
            vy = lerp(15.6, 13.8, smoothstep(v_prog))
            v_walk = 0.34 if v_prog < 0.85 else 0.0
            v_ar = (-0.95, 0.25, 0.0) if (cur_sid == "C06" and v_open > 0.1) else (-0.25, 0.15, 0.0)
            rig_vivo.apply_living_frame(
                valeria, f, (vx, vy, 0.0), 0.28,
                breath_t=t + 0.4, walk_phase=t * 6.5, walk_amp=v_walk,
                head_rot=(0.05, 0.05 * math.sin(t * 2.5), -0.22),
                arm_l=(-0.35, -0.18, 0.0), arm_r=v_ar,
                blink=(f % 80 in (22, 23, 24)), brow_lift=0.03 if v_open > 0.1 else 0.01,
                talk_open=v_open,
            )
        else:
            rig_vivo.apply_living_frame(valeria, f, (34.6, 15.6, 0.0), 0.28, breath_t=t)

        # --- CAMARAS DE DIRECCION DE CINE (11 PLANOS) ---
        if cur_sid == "C01":
            # Contrapicado heroico: Motoneta de Brian en primer plano izq + Brian presumiendo
            key_cam(cams["C01"], f,
                    (lerp(-4.85, -4.45, smoothstep(u)), lerp(-3.60, -3.35, smoothstep(u)), lerp(0.95, 1.28, smoothstep(u))),
                    (-3.85, -0.35, 1.25), 22.0, 6.0)
        elif cur_sid == "C02":
            # Plano abierto a tres en Av. Insurgentes + trafico y La Guadalupana
            key_cam(cams["C02"], f, (-3.75 + math.sin(t * 1.1) * 0.05, -3.85 + u * 0.15, 1.68), (-3.75, 0.35, 1.62), 21.0, 6.5)
        elif cur_sid == "C03":
            # Plano medio de Kevin asintiendo con Brian al lado
            key_cam(cams["C03"], f, (-2.85 + u * 0.10, -2.55, 1.62), (-2.65, 0.40, 1.56), 31.0, 5.2)
        elif cur_sid == "C04":
            # Over-the-shoulder de Brian hacia Mike burlandose y señalando hacia el este
            key_cam(cams["C04"], f, (-2.25 + u * 0.18, -2.60, 1.72), (-4.85, 0.30, 1.68), 30.0, 5.4)
        elif cur_sid == "C05":
            # REVEAL BAJO CINEMATOGRAFICO de la Cadillac Escalade negra (parrilla + LEDs) -> Valeria!
            su = smoothstep(u)
            key_cam(cams["C05"], f,
                    (lerp(32.5, 33.4, su), lerp(8.3, 7.2, su), lerp(0.82, 1.78, su)),
                    (lerp(36.2, 35.6, su), lerp(11.3, 13.8, su), lerp(1.08, 1.95, su)),
                    24.0, 6.0)
        elif cur_sid == "C06":
            # Plano medio de Valeria caminando frente a su casa de lujo y su Escalade negra
            su = smoothstep(u)
            key_cam(cams["C06"], f,
                    (lerp(32.8, 33.6, su), lerp(10.3, 9.9, su), 1.74),
                    (lerp(35.3, 35.9, su), lerp(14.5, 13.6, su), 1.72),
                    32.0, 4.8)
        elif cur_sid == "C07":
            # Reaccion de impacto: Signo '!' amarillo sobre Brian + Kevin boquiabierto + Mike riendose
            key_cam(cams["C07"], f, (-3.15, -3.45 + u * 0.12, 1.68), (-3.25, 0.35, 1.74), 24.0, 5.8)
        elif cur_sid == "C08":
            # Plano cerrado de Brian nervioso con GOTA DE SUDOR azul bajando por la sien
            su = smoothstep(u)
            key_cam(cams["C08"], f, (-3.50, lerp(-2.78, -2.55, su), 1.74), (-3.55, 0.25, 1.74), 35.0, 4.5)
        elif cur_sid == "C09":
            # Plano abierto de Callejon del Aguacate: tenis, bache-llanta, graffitis nuevos y fogata
            su = smoothstep(u)
            key_cam(cams["C09"], f, (lerp(-39.2, -38.1, su), lerp(6.2, 7.2, su), 1.92), (-34.2, 15.8, 1.68), 22.0, 6.5)
        elif cur_sid == "C10":
            # Plano medio calido de Don Beto filosofando junto a la fogata parpadeante
            su = smoothstep(u)
            key_cam(cams["C10"], f, (lerp(-35.9, -35.3, su), lerp(11.3, 11.8, su), 1.48), (-34.5, 15.7, 1.38), 32.0, 4.8)
        else:
            # C11: Cierre 4ta pared de Brian con push-in cinematografico y parpadeo lento
            su = smoothstep(u)
            key_cam(cams["C11"], f, (-3.55, lerp(-2.98, -2.68, su), 1.76), (-3.55, 0.25, 1.75), lerp(32.0, 42.0, su), 4.8)

    # 5. Preset oficial anti-flickering + motion blur + compositor activo
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.filter_size = 1.85

    ee = scene.eevee
    ee.taa_render_samples = 18
    if hasattr(ee, "use_overscan"):
        ee.use_overscan = True
        ee.overscan_size = 6.0
    if hasattr(ee, "use_raytracing"):
        ee.use_raytracing = False
    if hasattr(ee, "motion_blur_steps"):
        ee.motion_blur_steps = 4
    if hasattr(ee, "motion_blur_max"):
        ee.motion_blur_max = 24

    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(TMP_DIR / "frame_")
    bpy.ops.render.render(animation=True)
    print(f"OK! {TOTAL} frames del Director's Cut v2 renderizados en {TMP_DIR}")


if __name__ == "__main__":
    main()
