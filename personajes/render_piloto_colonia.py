"""
Render 3D del Episodio Piloto: "La Escalade de la Valeria" (~33s | 1080x1920 @ 30fps)
Sincronizado al frame exacto con assets/piloto_tiempos.json.
Incluye:
  - 6 tomas con camaras independientes en Timeline Markers (cero blur fantasma en cortes)
  - T1/T2/T4/T6: Av. Insurgentes del Sur (Brian, Kevin, Mike, motoneta, La Guadalupana, Pesero y Taxi)
  - T3: Zona Pudiente (Valeria frente a su casa de 3 pisos + Cadillac Escalade negra brillante)
  - T5: Esquina de los adictos en Callejon del Aguacate (Don Beto, El Flaco, El Chuy, El Guicho
        sentados alrededor de la fogata en el tambo quemando basura + graffitis nuevos + tenis en El Punto)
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
TMP_DIR = HERE / "_tmp_piloto_frames"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_homeless_barrio
import colonia_cdmx
import rig_vivo


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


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


def is_talking(clips, personaje, t):
    for c in clips:
        if c["personaje"] == personaje and c["start"] <= t <= c["end"]:
            return 0.45 + 0.55 * abs(math.sin((t - c["start"]) * 15.5))
    return 0.0


def build_fogata_y_adictos():
    """Ubica a los 4 adictos sentados alrededor del tambo quemando basura con flamas, humo y luz calida."""
    # Reubica el tambo de la esquina al centro del grupo (-34.2, 15.3)
    tambo = bpy.data.objects.get("tambo_esquina")
    fx, fy = -34.2, 15.1
    if tambo:
        tambo.location = (fx, fy, 0.44)

    # Flamas low-poly + humo sutil + luz calida parpadeante dentro del tambo
    m_fire1 = build_lineup.make_mat("MX_FireO", (1.0, 0.36, 0.04, 1.0), 0.3)
    m_fire2 = build_lineup.make_mat("MX_FireY", (1.0, 0.82, 0.12, 1.0), 0.3)
    m_smoke = build_lineup.make_mat("MX_Smoke", (0.52, 0.52, 0.54, 1.0), 0.95)
    for m in (m_fire1, m_fire2):
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Emission Strength"].default_value = 3.5

    flames = [
        colonia_cdmx.add_cone("fog_f1", 0.22, 0.02, 0.55, (fx, fy, 1.05), m_fire1, verts=7),
        colonia_cdmx.add_cone("fog_f2", 0.15, 0.02, 0.42, (fx + 0.08, fy - 0.06, 1.02), m_fire2, verts=7),
    ]
    smokes = [
        colonia_cdmx.fast_ico(f"fog_s{i}", 0.16 + i * 0.05, (fx, fy, 1.45 + i * 0.45), m_smoke, subdiv=1)
        for i in range(3)
    ]
    bpy.ops.object.light_add(type="POINT", location=(fx, fy, 1.35))
    fire_light = bpy.context.object
    fire_light.data.color = (1.0, 0.48, 0.14)
    fire_light.data.energy = 120.0
    fire_light.data.shadow_soft_size = 0.45

    # Los 4 adictos sentados en semicirculo alrededor de la fogata (sillon, huacal, cartones)
    mk = build_homeless_barrio.make_mat
    s_m = mk("H_SM", (0.52, 0.34, 0.22, 1))
    s_t = mk("H_ST", (0.66, 0.46, 0.32, 1))
    s_o = mk("H_SO", (0.42, 0.27, 0.18, 1))
    h_g = mk("H_HG", (0.36, 0.34, 0.32, 1))
    h_n = mk("H_HN", (0.10, 0.09, 0.09, 1))
    h_c = mk("H_HC", (0.24, 0.16, 0.10, 1))
    sh_d = mk("H_ShD", (0.18, 0.17, 0.16, 1))

    # Sentados (z=-0.26 para simular piernas dobladas/sentados en sillon/huacal/cartones mirando la fogata)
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
    clips = meta["clips"]
    tomas = meta["tomas"]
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

    # 2. Construir la Colonia San Judas del Sur + LookDev PBR vivo + Fogata con adictos
    colonia_cdmx.build_colonia_cdmx()
    scene = bpy.context.scene
    colonia_cdmx.setup_colonia_lookdev(scene)
    flames, smokes, fire_light = build_fogata_y_adictos()

    pesero = bpy.data.objects.get("PeseroCDMX")
    taxi = bpy.data.objects.get("TaxiCDMX")
    paloma = bpy.data.objects.get("Paloma")
    don_beto = bpy.data.objects.get("DonBeto")

    # 3. 6 Camaras independientes vinculadas a Timeline Markers (cero blur fantasma en cortes)
    cams = {k: make_cam(f"Cam_{k}") for k in ("T1", "T2", "T3", "T4", "T5", "T6")}
    scene.camera = cams["T1"]
    scene.timeline_markers.clear()
    for tname in ("T1", "T2", "T3", "T4", "T5", "T6"):
        sf = max(1, int(round(tomas[tname]["start"] * FPS)) + 1)
        mk = scene.timeline_markers.new(tname, frame=sf)
        mk.camera = cams[tname]

    scene.frame_start = 1
    scene.frame_end = TOTAL
    scene.render.fps = int(FPS)

    # 4. Animar frame por frame
    for f in range(1, TOTAL + 1):
        t = (f - 1) / FPS

        # --- FONDO VIVO ---
        if pesero:
            pesero.location = (18.0 - ((t * 2.6) % 52.0), 10.1, -0.14)
            pesero.keyframe_insert(data_path="location", frame=f)
        if taxi:
            taxi.location = (-20.0 + ((t * 3.0) % 56.0), 4.5, -0.12)
            taxi.keyframe_insert(data_path="location", frame=f)
        if paloma:
            peck = max(0.0, math.sin(t * 7.0)) ** 4
            paloma.location = (-2.65 + math.sin(t * 0.8) * 0.12, 1.45, peck * 0.04)
            paloma.rotation_euler = (peck * 0.35, 0.0, 0.4)
            paloma.keyframe_insert(data_path="location", frame=f)
            paloma.keyframe_insert(data_path="rotation_euler", frame=f)

        # Fogata viva parpadeando (flamas, humo subiendo y luz calida)
        for fi, fl in enumerate(flames):
            sc = 0.82 + 0.32 * abs(math.sin(t * (9.0 + fi * 4.0) + fi))
            fl.scale = (1.0, 1.0, sc)
            fl.keyframe_insert(data_path="scale", frame=f)
        for si, sm in enumerate(smokes):
            cy = (t * 0.65 + si * 0.33) % 1.0
            sm.location = (-34.2 + math.sin(t * 2.0 + si) * 0.14, 15.1, 1.35 + cy * 1.45)
            sm.scale = (0.6 + cy * 0.9, 0.6 + cy * 0.9, 0.6 + cy * 0.9)
            sm.keyframe_insert(data_path="location", frame=f)
            sm.keyframe_insert(data_path="scale", frame=f)
        fire_light.data.energy = 105.0 + 45.0 * math.sin(t * 14.0)
        fire_light.data.keyframe_insert(data_path="energy", frame=f)

        # Don Beto gesticulando sentado en T5
        if don_beto:
            db_talk = is_talking(clips, "DON_BETO", t)
            don_beto.rotation_euler = (0.04 * math.sin(t * 5.0) if db_talk > 0 else 0.0, 0.0, 0.35 + (0.08 * math.sin(t * 3.0) if db_talk > 0 else 0.0))
            don_beto.keyframe_insert(data_path="rotation_euler", frame=f)

        # --- PERSONAJES PRINCIPALES ---
        b_talk = is_talking(clips, "BRIAN", t)
        k_talk = is_talking(clips, "KEVIN", t)
        m_talk = is_talking(clips, "MIKE", t)
        v_talk = is_talking(clips, "VALERIA", t)

        # Determinar toma actual
        if t < tomas["T2"]["start"]:
            cur_shot = "T1"
        elif t < tomas["T3"]["start"]:
            cur_shot = "T2"
        elif t < tomas["T4"]["start"]:
            cur_shot = "T3"
        elif t < tomas["T5"]["start"]:
            cur_shot = "T4"
        elif t < tomas["T6"]["start"]:
            cur_shot = "T5"
        else:
            cur_shot = "T6"

        # Brian (centro-der en banqueta sur frente a La Guadalupana)
        b_yaw = -0.35
        b_head = (0.03, 0.0, -0.20)
        b_al = (-0.25 - (0.75 * abs(math.sin(t * 4.5)) if b_talk > 0 else 0.0), -0.12, 0.0)
        b_ar = (-0.25 - (0.55 * abs(math.cos(t * 4.0)) if b_talk > 0 else 0.0), 0.12, 0.0)
        b_brow = 0.03 if b_talk > 0 else 0.0
        b_blink = (f % 85 in (28, 29, 30))
        if cur_shot == "T6":
            u6 = smoothstep((t - tomas["T6"]["start"]) / 0.45)
            b_yaw = lerp(-0.35, -0.05, u6)
            b_head = (-0.04 * u6, 0.04 * u6, lerp(-0.20, 0.03, u6))
            b_al = (-0.55 * u6, -0.25 * u6, 0.0)
            b_ar = (-0.55 * u6, 0.25 * u6, 0.0)
            # Parpadeo lento al final de T6
            if TOTAL - 30 <= f <= TOTAL - 24:
                b_blink = True

        rig_vivo.apply_living_frame(
            brian, f, (-3.65, 0.25, 0.0), b_yaw,
            breath_t=t, head_rot=b_head, arm_l=b_al, arm_r=b_ar,
            blink=b_blink, brow_lift=b_brow, talk_open=b_talk,
        )

        # Mike (izquierda en banqueta sur)
        m_point = 1.0 if (cur_shot == "T2" and m_talk > 0) else 0.0
        rig_vivo.apply_living_frame(
            mike, f, (-4.95, 0.30, 0.0), 0.55,
            breath_t=t + 0.7,
            head_rot=(0.03, 0.0, 0.15 + 0.15 * m_point),
            arm_l=(-0.35 - 0.95 * m_point, 0.25 * m_point, 0.0),
            arm_r=(-0.30, -0.10, 0.0),
            blink=(f % 92 in (18, 19, 20)),
            brow_lift=0.03 * m_point,
            talk_open=m_talk,
        )

        # Kevin (atras-derecha en banqueta sur)
        rig_vivo.apply_living_frame(
            kevin, f, (-2.55, 0.45, 0.0), -0.58,
            breath_t=t + 1.3,
            head_rot=(0.02, 0.0, -0.15 + (0.12 * math.sin(t * 5.0) if k_talk > 0 else 0.0)),
            arm_l=(-0.30, 0.08, 0.0), arm_r=(-0.30 - (0.55 if k_talk > 0 else 0.0), -0.08, 0.0),
            blink=(f % 77 in (42, 43)),
            brow_lift=0.025 if k_talk > 0 else 0.0,
            talk_open=k_talk,
        )

        # Valeria (Zona Pudiente, Cuadra 3, frente a su casa de 3 pisos y su Escalade negra!)
        v_pose = 0.25 * math.sin(t * 2.5) if v_talk > 0 else 0.0
        rig_vivo.apply_living_frame(
            valeria, f, (34.8, 14.8, 0.0), 0.15,
            breath_t=t + 0.4,
            head_rot=(0.04, 0.04 * math.sin(t * 2.0), -0.10),
            arm_l=(-0.25 - abs(v_pose), -0.18, 0.0),
            arm_r=(-0.65 if v_talk > 0 else -0.25, 0.22, 0.0),
            blink=(f % 80 in (22, 23, 24)),
            brow_lift=0.025 if v_talk > 0 else 0.0,
            talk_open=v_talk,
        )

        # --- CAMARAS ABIERTAS POR TOMA ---
        if cur_shot == "T1":
            u = (t - tomas["T1"]["start"]) / max(0.1, tomas["T1"]["end"] - tomas["T1"]["start"])
            key_cam(cams["T1"], f, (-3.75 + math.sin(t * 1.1) * 0.05, -3.90 + u * 0.20, 1.68), (-3.75, 0.35, 1.62), 21.0, 6.5)
        elif cur_shot == "T2":
            u = (t - tomas["T2"]["start"]) / max(0.1, tomas["T2"]["end"] - tomas["T2"]["start"])
            key_cam(cams["T2"], f, (-2.25 + u * 0.15, -2.65, 1.72), (-4.90, 0.30, 1.68), 30.0, 5.6)
        elif cur_shot == "T3":
            u = (t - tomas["T3"]["start"]) / max(0.1, tomas["T3"]["end"] - tomas["T3"]["start"])
            # Zona pudiente: Valeria + casa 3 pisos + Cadillac Escalade negra brillante!
            key_cam(cams["T3"], f, (31.5 + u * 0.85, 3.8, 2.05), (36.4, 15.5, 2.35), 24.0, 6.0)
        elif cur_shot == "T4":
            u = (t - tomas["T4"]["start"]) / max(0.1, tomas["T4"]["end"] - tomas["T4"]["start"])
            key_cam(cams["T4"], f, (-3.35, -3.55 + u * 0.15, 1.66), (-3.35, 0.35, 1.64), 23.0, 6.0)
        elif cur_shot == "T5":
            u = (t - tomas["T5"]["start"]) / max(0.1, tomas["T5"]["end"] - tomas["T5"]["start"])
            # Esquina de los adictos sentados alrededor de la fogata + graffitis nuevos + tenis en El Punto
            key_cam(cams["T5"], f, (-38.2 + u * 0.65, 6.8, 1.85), (-34.2, 15.8, 1.65), 23.0, 6.5)
        else:
            u = (t - tomas["T6"]["start"]) / max(0.1, tomas["T6"]["end"] - tomas["T6"]["start"])
            key_cam(cams["T6"], f, (-3.55, -2.95 + u * 0.22, 1.78), (-3.65, 0.25, 1.76), lerp(34.0, 42.0, smoothstep(u)), 5.0)

    # 5. Preset oficial anti-flickering + motion blur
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
    print(f"OK! {TOTAL} frames del episodio piloto renderizados en {TMP_DIR}")


if __name__ == "__main__":
    main()
