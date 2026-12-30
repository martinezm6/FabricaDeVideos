"""
EPISODIO CORAL: "El Dia Que Se Fue la Luz en la Colonia" (1080x1920 @ 30fps)
Reune a TODOS los personajes de la serie (17 humanos con rig_vivo v2: codos, rodillas,
pupilas moviles y lip-sync 2D Rhubarb + todas las mascotas + los 6 terciarios con vehiculos!)
en 12 planos de direccion de cine con Compositor Blender 5.3 (Bloom + Viñeta + Atardecer CDMX).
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
TMP_DIR = HERE / "_tmp_apagon_frames"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_lineup
import build_nuevos_5
import build_homeless_barrio
import build_perros_y_gatos
import build_terciarios_y_vehiculos
import build_extras_bichos
import colonia_cdmx
import compositor_mx
import fx_comedia
import lipsync_rhubarb
import rig_vivo
import rig_animal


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


def shape_from_rhubarb(ls_data, personaje, t):
    for seg in ls_data.values():
        if seg["personaje"] == personaje and seg["start"] <= t <= seg["end"]:
            return lipsync_rhubarb.mouth_shape_at(seg["cues"], t - seg["start"])
    return "X"


def build_all_cast_and_assets():
    """Construye los 5 personajes nuevos, los 4 adictos detallados, todas las mascotas, fauna y los 6 terciarios."""
    # 1. Los 5 personajes nuevos (build_nuevos_5) con rig_vivo v2 (codos, rodillas, pupilas, boca 2D!)
    new5 = {
        "DonChepe": build_nuevos_5.make_person("DonChepe", (0, 0, 0), 0.98, 1.00,
                                               (0.56, 0.36, 0.23, 1), (0.68, 0.66, 0.64, 1),
                                               (0.36, 0.42, 0.28, 1), (0.28, 0.24, 0.20, 1), (0.26, 0.18, 0.12, 1),
                                               mustache=True, hat_col=(0.56, 0.42, 0.26, 1)),
        "TioBeto": build_nuevos_5.make_person("TioBeto", (0, 0, 0), 1.04, 1.28,
                                              (0.52, 0.34, 0.21, 1), (0.14, 0.10, 0.08, 1),
                                              (0.14, 0.34, 0.72, 1), (0.20, 0.22, 0.26, 1), (0.16, 0.16, 0.18, 1),
                                              mustache=True, belly=True, cap_col=(0.14, 0.34, 0.72, 1)),
        "AbueLupita": build_nuevos_5.make_person("AbueLupita", (0, 0, 0), 0.84, 1.06,
                                                 (0.60, 0.40, 0.26, 1), (0.86, 0.85, 0.82, 1),
                                                 (0.60, 0.44, 0.68, 1), (0.24, 0.22, 0.28, 1), (0.30, 0.22, 0.18, 1),
                                                 bun=True, long_hair=True),
        "ElSanti": build_nuevos_5.make_person("ElSanti", (0, 0, 0), 0.88, 0.92,
                                              (0.88, 0.70, 0.56, 1), (0.36, 0.24, 0.14, 1),
                                              (0.24, 0.52, 0.74, 1), (0.72, 0.64, 0.46, 1), (0.88, 0.86, 0.82, 1),
                                              glasses=True),
        "LaYuli": build_nuevos_5.make_person("LaYuli", (0, 0, 0), 1.00, 0.94,
                                             (0.46, 0.29, 0.18, 1), (0.09, 0.08, 0.08, 1),
                                             (0.12, 0.12, 0.14, 1), (0.48, 0.50, 0.54, 1), (0.92, 0.90, 0.88, 1),
                                             long_hair=True, streak_col=(0.90, 0.26, 0.56, 1)),
    }

    # 2. Los 4 adictos detallados (build_homeless_barrio mejorado -> codos, rodillas 90°, boca 2D, pupilas!)
    mk = build_homeless_barrio.make_mat
    s_m, s_t, s_o = mk("H_SM", (0.52, 0.34, 0.22, 1)), mk("H_ST", (0.66, 0.46, 0.32, 1)), mk("H_SO", (0.42, 0.27, 0.18, 1))
    h_g, h_n, h_c = mk("H_HG", (0.36, 0.34, 0.32, 1)), mk("H_HN", (0.10, 0.09, 0.09, 1)), mk("H_HC", (0.24, 0.16, 0.10, 1))
    sh_d = mk("H_ShD", (0.18, 0.17, 0.16, 1))
    homeless = {
        "DonBeto": build_homeless_barrio.make_homeless("DonBeto", (0, 0, 0), s_m, h_g,
                                                       mk("DB_sh", (0.42, 0.38, 0.28, 1)), mk("DB_pa", (0.24, 0.24, 0.26, 1)), sh_d,
                                                       beard_mat=h_g, hat_mat=mk("DB_ht", (0.30, 0.26, 0.22, 1)), bottle=True, height=0.98),
        "ElFlaco": build_homeless_barrio.make_homeless("ElFlaco", (0, 0, 0), s_o, h_n,
                                                       mk("EF_sh", (0.28, 0.34, 0.30, 1)), mk("EF_pa", (0.20, 0.22, 0.28, 1)), sh_d,
                                                       hat_mat=mk("EF_ht", (0.36, 0.18, 0.18, 1)), torso_w=0.48, height=1.00),
        "ElChuy": build_homeless_barrio.make_homeless("ElChuy", (0, 0, 0), s_t, h_c,
                                                      mk("EC_sh", (0.46, 0.30, 0.22, 1)), mk("EC_pa", (0.26, 0.24, 0.20, 1)), sh_d,
                                                      beard_mat=h_c, cardboard=True, height=0.94),
        "ElGuicho": build_homeless_barrio.make_homeless("ElGuicho", (0, 0, 0), s_m, h_n,
                                                        mk("EG_sh", (0.32, 0.28, 0.40, 1)), mk("EG_pa", (0.22, 0.24, 0.22, 1)), sh_d,
                                                        jacket_mat=mk("EG_jk", (0.34, 0.26, 0.18, 1)), hat_mat=mk("EG_ht", (0.48, 0.18, 0.16, 1)),
                                                        bottle=True, height=0.96),
    }

    # 3. Mascotas y fauna completa (Tyson, Princesa, El Micho, La Manchitas, perros callejeros, rata y moscas!)
    tyson = build_nuevos_5.make_pitbull("Tyson_Pitbull", (-2.75, -0.35, 0.0))
    tyson.rotation_euler = (0.0, 0.0, 0.35)
    princesa = build_nuevos_5.make_chihuahua("Princesa_Chihuahua", (33.7, 14.3, 0.0))
    princesa.rotation_euler = (0.0, 0.0, -0.25)

    pm = build_perros_y_gatos.make_mat
    m_ey, m_ns = pm("PG_Eye", (0.05, 0.05, 0.06, 1)), pm("PG_Nos", (0.08, 0.07, 0.07, 1))
    # El Micho junto a La Guadalupana + La Manchitas junto a La Chayo en la cancha
    el_micho = bpy.data.objects.new("ElMicho_tmp", None)  # placeholder replaced below
    bpy.data.objects.remove(el_micho, do_unlink=True)
    build_perros_y_gatos.make_gato("ElMicho", (-5.5, 14.8, 0.0), pm("MC_B", (0.76, 0.46, 0.16, 1)),
                                   pm("MC_P", (0.42, 0.22, 0.08, 1)), pm("MC_W", (0.94, 0.92, 0.88, 1)), m_ey, m_ns)
    build_perros_y_gatos.make_gato("LaManchitas", (22.6, 16.5, 0.0), pm("MN_W", (0.94, 0.92, 0.88, 1)),
                                   pm("MN_O", (0.86, 0.42, 0.12, 1)), pm("MN_K", (0.12, 0.12, 0.14, 1)), m_ey, m_ns)
    # Perros callejeros en la colonia (junto a la cancha y esquina de los adictos)
    build_perros_y_gatos.make_perro("Perro_Solovino", (20.2, 16.2, 0.0), (0.34, 0.72, 0.32), 0.38,
                                    pm("PS_F", (0.68, 0.50, 0.26, 1)), pm("PS_A", (0.86, 0.76, 0.58, 1)), m_ns, m_ey)
    build_perros_y_gatos.make_perro("Perro_Prieto", (-31.5, 14.5, 0.0), (0.30, 0.62, 0.28), 0.32,
                                    pm("PP_F", (0.12, 0.12, 0.13, 1)), pm("PP_A", (0.64, 0.42, 0.22, 1)), m_ns, m_ey)

    # Rata corriendo cerca de la coladera + 3 moscas sobre el bote/fogata
    rata = build_extras_bichos.make_rata(loc=(-31.8, 12.2, 0.0))
    moscas = [build_extras_bichos.make_mosca(f"Mosca_{i}", (-34.2 + i * 0.2, 15.2, 1.5)) for i in range(3)]
    animal_rigs = {
        "Tyson": rig_animal.rig_animal(tyson),
        "Princesa": rig_animal.rig_animal(princesa),
        "ElMicho": rig_animal.rig_animal(bpy.data.objects["ElMicho"]),
        "LaManchitas": rig_animal.rig_animal(bpy.data.objects["LaManchitas"]),
        "Solovino": rig_animal.rig_animal(bpy.data.objects["Perro_Solovino"]),
        "Prieto": rig_animal.rig_animal(bpy.data.objects["Perro_Prieto"]),
        "Rata": rig_animal.rig_animal(rata),
    }

    # 4. Los 6 trabajadores terciarios + sus vehiculos repartidos por la colonia!
    sk_t = build_terciarios_y_vehiculos.make_mat("T_Sk", (0.56, 0.36, 0.22, 1))
    build_terciarios_y_vehiculos.make_pair_cfe((-10.8, 4.4, -0.14), sk_t)           # CFE rescatando el transformador!
    build_terciarios_y_vehiculos.make_pair_coca((7.2, 10.2, -0.14), sk_t)           # Camion Coca en Av. Insurgentes
    build_terciarios_y_vehiculos.make_pair_rappi((-6.5, 9.8, -0.14), sk_t)          # Moto Rappi en Av. Insurgentes
    build_terciarios_y_vehiculos.make_pair_ml((19.8, 4.4, -0.14), sk_t)             # Camioneta Mercado Libre cerca cancha
    build_terciarios_y_vehiculos.make_pair_gas((29.5, 10.2, -0.14), sk_t)           # Camion Gas LP
    build_terciarios_y_vehiculos.make_pair_camion_basura((-26.8, 4.5, -0.14), sk_t) # Camion Basura en Cuadra 1

    return new5, homeless, tyson, princesa, rata, moscas, animal_rigs


def build_fogata_y_chispazo():
    """Flamas/humo/luz de la fogata de los adictos + chispa electrica del transformador."""
    tambo = bpy.data.objects.get("tambo_esquina")
    fx, fy = -34.2, 15.1
    if tambo:
        tambo.location = (fx, fy, 0.44)

    m_fire1 = build_lineup.make_mat("MX_FireO", (1.0, 0.36, 0.04, 1.0), 0.3)
    m_fire2 = build_lineup.make_mat("MX_FireY", (1.0, 0.85, 0.16, 1.0), 0.3)
    m_smoke = build_lineup.make_mat("MX_Smoke", (0.56, 0.56, 0.58, 1.0), 0.95)
    m_spark = build_lineup.make_mat("MX_Spark", (0.45, 0.88, 1.0, 1.0), 0.1)
    for m, em in ((m_fire1, 4.5), (m_fire2, 6.0), (m_spark, 9.0)):
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Emission Strength"].default_value = em

    flames = [
        colonia_cdmx.add_cone("fog_f1", 0.23, 0.02, 0.58, (fx, fy, 1.06), m_fire1, verts=7),
        colonia_cdmx.add_cone("fog_f2", 0.16, 0.02, 0.44, (fx + 0.08, fy - 0.06, 1.03), m_fire2, verts=7),
        colonia_cdmx.add_cone("fog_f3", 0.12, 0.02, 0.36, (fx - 0.09, fy + 0.05, 1.00), m_fire1, verts=7),
    ]
    smokes = [colonia_cdmx.fast_ico(f"fog_s{i}", 0.16 + i * 0.05, (fx, fy, 1.45 + i * 0.45), m_smoke, subdiv=1) for i in range(4)]

    bpy.ops.object.light_add(type="POINT", location=(fx, fy, 1.38))
    fire_light = bpy.context.object
    fire_light.data.color = (1.0, 0.46, 0.12)
    fire_light.data.energy = 180.0
    fire_light.data.shadow_soft_size = 0.45

    # Chispa electrica del transformador en p_av_c (-7.6, 2.6, 4.85)
    spark_obj = colonia_cdmx.fast_ico("FX_Spark", 0.55, (-7.6, 2.6, 4.85), m_spark, subdiv=1)
    bpy.ops.object.light_add(type="POINT", location=(-7.6, 2.6, 4.85))
    spark_light = bpy.context.object
    spark_light.data.color = (0.45, 0.85, 1.0)
    spark_light.data.energy = 0.0

    return flames, smokes, fire_light, spark_obj, spark_light


def main():
    meta = json.loads((ASSETS / "apagon_tiempos.json").read_text(encoding="utf-8"))
    ls_data = json.loads((ASSETS / "apagon_lipsync.json").read_text(encoding="utf-8"))
    clips = {c["id"]: c for c in meta["clips"]}
    FPS = float(meta["fps"])
    TOTAL = int(meta["total_frames"])

    TMP_DIR.mkdir(exist_ok=True)
    for old in TMP_DIR.glob("*.png"):
        old.unlink()

    # 1. Cargar los 8 principales (TODOS visibles!) + los 5 nuevos + los 4 adictos detallados -> 17 humanos con rig_vivo v2!
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    main8_names = ("ElBrian", "ElKevin", "DonaLety", "Mama", "ElGuero", "ElMike", "LaChayo", "LaValeria")
    rigs = {nm: rig_vivo.rig_vivo(bpy.data.objects[nm]) for nm in main8_names}

    # 2. Construir Colonia San Judas del Sur + LookDev PBR + todo el catalogo 3D + Compositor Atardecer con Viñeta!
    colonia_cdmx.build_colonia_cdmx()
    new5, homeless, tyson, princesa, rata, moscas, animal_rigs = build_all_cast_and_assets()
    for nm, obj in {**new5, **homeless}.items():
        rigs[nm] = rig_vivo.rig_vivo(obj)

    scene = bpy.context.scene
    colonia_cdmx.setup_colonia_lookdev(scene)
    flames, smokes, fire_light, spark_obj, spark_light = build_fogata_y_chispazo()
    compositor_mx.setup_compositor_mx(scene, mood="atardecer_cdmx", bloom_strength=0.28, vignette=0.18)

    # Emision en LEDs de Escalade y faroles de casas pudientes (se apagan durante el apagon y vuelven en C11!)
    m_led = bpy.data.materials.get("MX_LedW")
    led_bsdf = m_led.node_tree.nodes.get("Principled BSDF") if m_led else None

    # Sol calido de atardecer 5:45 PM (cae ligeramente durante el apagon y vuelve luminoso en C11)
    sun_obj = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)

    # FX comicos 3D
    fx_alert = fx_comedia.add_signo_exclamacion("FX_Alert", loc=(-3.55, 0.25, -20.0))
    fx_sudor = fx_comedia.add_gota_sudor("FX_Sudor", loc=(34.8, 14.5, -20.0))

    # Posicionar Motoneta de Brian junto a la banqueta sur
    moto = bpy.data.objects.get("MotonetaBrian")
    if moto:
        moto.location = (-4.55, -1.60, 0.0)
        moto.rotation_euler = (0.0, 0.0, 0.65)

    # 3. 12 PLANOS DE DIRECCION DE CINE (alineados a L01..L12!)
    t_l = lambda lid: clips[lid]["start"]
    SHOTS = [
        ("C01", 0.000,            t_l("L02")),        # Brian + Tyson + Motoneta -> CHISPAZO transformador!
        ("C02", t_l("L02"),       t_l("L03")),        # Doña Lety sale espantada de La Guadalupana + El Micho
        ("C03", t_l("L03"),       t_l("L04")),        # Mama sale de la casa de Brian regañandolo + Kevin
        ("C04", t_l("L04"),       t_l("L05")),        # Zona Pudiente: Valeria + Princesa + Escalade + porton trabado + gota sudor
        ("C05", t_l("L05"),       t_l("L06")),        # El Santi tranquilizando a Valeria frente a las residencias
        ("C06", t_l("L06"),       t_l("L07")),        # Canchita/Tianguis: El Guero + Abue Lupita + Tio Beto + Don Chepe + La Yuli + perros
        ("C07", t_l("L07"),       t_l("L08")),        # La Chayo (con La Manchitas) regañando al Guero + Coca/ML/Rappi al fondo
        ("C08", t_l("L08"),       t_l("L09")),        # Brian presumiendo frente al tecnico de CFE y su camioneta
        ("C09", t_l("L09"),       t_l("L10")),        # Over-the-shoulder hacia Mike burlandose señalando a Brian
        ("C10", t_l("L10"),       t_l("L10") + 1.9),  # Plano abierto Callejon del Aguacate (El Punto, tenis, graffitis, rata, moscas, fogata)
        ("C11", t_l("L10") + 1.9, t_l("L11")),        # Plano medio calido de Don Beto + 3 adictos SENTADOS 90° en la fogata con lip-sync 2D!
        ("C12", t_l("L11"),       t_l("L12")),        # ¡REGRESA LA LUZ! Kevin celebrando con Doña Lety, Brian y Mike
        ("C13", t_l("L12"),       meta["total_dur"]), # Cierre 4ta pared de Brian con pupilas de reojo -> lente + parpadeo lento
    ]
    cams = {sid: make_cam(f"Cam_{sid}") for sid, _, _ in SHOTS}
    scene.camera = cams["C01"]
    scene.timeline_markers.clear()
    for sid, s0, _ in SHOTS:
        mk = scene.timeline_markers.new(sid, frame=max(1, int(round(s0 * FPS)) + 1))
        mk.camera = cams[sid]

    scene.frame_start = 1
    scene.frame_end = TOTAL
    scene.render.fps = int(FPS)

    t_spark = clips["L01"]["end"] - 0.15
    t_power = clips["L11"]["start"] - 0.15

    # 4. Animacion frame por frame de LOS 17 PERSONAJES + MASCOTAS + VEHICULOS + FX + 13 CAMARAS!
    for f in range(1, TOTAL + 1):
        t = (f - 1) / FPS
        cur_sid, s0, s1 = SHOTS[-1]
        for sid, a, b in SHOTS:
            if a <= t < b:
                cur_sid, s0, s1 = sid, a, b
                break
        u = max(0.0, min(1.0, (t - s0) / max(0.05, s1 - s0)))

        # Estado electrico (chispazo al final de L01 -> apagon -> vuelve en L11!)
        is_blackout = (t_spark + 0.10 <= t < t_power)
        if led_bsdf and "Emission Strength" in led_bsdf.inputs:
            led_bsdf.inputs["Emission Strength"].default_value = 0.0 if is_blackout else 3.8
            led_bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=f)
        if sun_obj:
            sun_obj.data.energy = 2.6 if is_blackout else 3.2
            sun_obj.data.keyframe_insert(data_path="energy", frame=f)

        # Chispa electrica del transformador
        if t_spark <= t <= t_spark + 0.35:
            sp_sc = 1.6 * math.sin(((t - t_spark) / 0.35) * math.pi)
            spark_obj.scale = (sp_sc, sp_sc, sp_sc)
            spark_light.data.energy = 600.0 * sp_sc
        else:
            spark_obj.scale = (0.001, 0.001, 0.001)
            spark_light.data.energy = 0.0
        spark_obj.keyframe_insert(data_path="scale", frame=f)
        spark_light.data.keyframe_insert(data_path="energy", frame=f)

        # Fogata viva parpadeando + humo + moscas + rata corriendo!
        for fi, fl in enumerate(flames):
            fl.scale = (1.0, 1.0, 0.80 + 0.38 * abs(math.sin(t * (10.5 + fi * 3.5) + fi)))
            fl.keyframe_insert(data_path="scale", frame=f)
        for si, sm in enumerate(smokes):
            cy = (t * 0.68 + si * 0.25) % 1.0
            sm.location = (-34.2 + math.sin(t * 2.2 + si) * 0.16, 15.1, 1.38 + cy * 1.65)
            sm.scale = (0.55 + cy * 0.95,) * 3
            sm.keyframe_insert(data_path="location", frame=f)
            sm.keyframe_insert(data_path="scale", frame=f)
        fire_light.data.energy = 165.0 + 60.0 * math.sin(t * 15.0)
        fire_light.data.keyframe_insert(data_path="energy", frame=f)

        # Rata corriendo CON PATITAS reales cerca de la esquina de los adictos + moscas orbitando
        rig_animal.apply_animal_walk(
            animal_rigs["Rata"], f,
            (-31.0 - ((t * 1.8) % 8.5), 12.2, 0.0),
            yaw=-math.pi * 0.5, walk_phase=t * 18.0, walking=True,
            stride=0.62, body_bob=0.008, tail_wag=0.45,
        )
        for mi, m_obj in enumerate(moscas):
            ang = t * (6.5 + mi * 1.8) + mi * 2.1
            m_obj.location = (-33.0 + math.cos(ang) * 0.45, 14.8 + math.sin(ang) * 0.45, 1.25 + math.sin(ang * 2) * 0.18)
            m_obj.keyframe_insert(data_path="location", frame=f)

        # TODOS los perros y gatos con caminata cuadrúpeda real (4 patas en diagonal, NO saltando!)
        rig_animal.apply_animal_walk(
            animal_rigs["Tyson"], f, (-2.75, -0.35, 0.0), yaw=0.35,
            walk_phase=t * 3.2, walking=False, stride=0.42, tail_wag=0.25,
        )
        pr_x = 33.7 + math.sin(t * 1.1) * 0.45
        pr_dir = 1.0 if math.cos(t * 1.1) >= 0 else -1.0
        rig_animal.apply_animal_walk(
            animal_rigs["Princesa"], f, (pr_x, 14.3, 0.0),
            yaw=(math.pi * 0.5 if pr_dir > 0 else -math.pi * 0.5),
            walk_phase=t * 11.0, walking=True, stride=0.58, body_bob=0.010, tail_wag=0.42,
        )
        rig_animal.apply_animal_walk(
            animal_rigs["ElMicho"], f, (-5.5 + math.sin(t * 0.5) * 0.35, 14.8, 0.0),
            yaw=(math.pi * 0.5 if math.cos(t * 0.5) >= 0 else -math.pi * 0.5),
            walk_phase=t * 4.5, walking=True, stride=0.40, body_bob=0.008, tail_wag=0.32,
        )
        rig_animal.apply_animal_walk(
            animal_rigs["LaManchitas"], f, (22.6, 16.5, 0.0), yaw=0.2,
            walk_phase=t * 2.5, walking=False, tail_wag=0.28,
        )
        rig_animal.apply_animal_walk(
            animal_rigs["Solovino"], f, (20.2 + math.sin(t * 0.65) * 0.75, 16.2, 0.0),
            yaw=(math.pi * 0.5 if math.cos(t * 0.65) >= 0 else -math.pi * 0.5),
            walk_phase=t * 6.0, walking=True, stride=0.48, body_bob=0.012, tail_wag=0.40,
        )
        rig_animal.apply_animal_walk(
            animal_rigs["Prieto"], f, (-31.5 + math.sin(t * 0.55) * 0.65, 14.5, 0.0),
            yaw=(math.pi * 0.5 if math.cos(t * 0.55) >= 0 else -math.pi * 0.5),
            walk_phase=t * 5.5, walking=True, stride=0.48, body_bob=0.012, tail_wag=0.38,
        )

        # --- FORMAS 2D DE RHUBARB PARA CADA PERSONAJE QUE HABLA ---
        sh = {p: shape_from_rhubarb(ls_data, p, t) for p in ("BRIAN", "LETY", "MAMA", "VALERIA", "SANTI", "GUERO", "CHAYO", "MIKE", "DON_BETO", "KEVIN")}

        # 1. BRIAN (Av. Insurgentes -> mira arriba en chispazo -> presume frente CFE -> 4ta pared con pupilas!)
        b_eye = (0.0, 0.0)
        b_el, b_er = None, None
        if cur_sid == "C01":
            up = smoothstep((t - (t_spark - 0.1)) / 0.25)
            b_yaw, b_head = -0.25, (0.04 + 0.35 * up, 0.0, -0.15)
            b_al, b_ar = (-0.85, -0.15, 0.0), (-0.75, 0.15, 0.0)
            b_el, b_er = (-0.95, 0.0, 0.0), (-0.85, 0.0, 0.0)
            b_eye = (0.0, 0.025 * up)
            b_brow = 0.055 * up
        elif cur_sid == "C08":
            # Presumido doblando codos señalando el poste de CFE
            b_yaw, b_head = -0.30, (0.06, 0.04, -0.12)
            b_al, b_ar = (-1.15, -0.20, 0.0), (-0.75, 0.18, 0.0)
            b_el, b_er = (-1.05, 0.0, 0.0), (-1.15, 0.0, 0.0)
            b_eye = (-0.025, 0.0)
            b_brow = 0.035
        elif cur_sid == "C13":
            # 4ta pared: primero pupilas de reojo -> gira directo a lente + parpadeo lento!
            turn = smoothstep((u - 0.08) / 0.22)
            b_yaw, b_head = lerp(-0.30, -0.03, turn), (-0.05 * turn, 0.04 * turn, lerp(-0.18, 0.02, turn))
            b_al, b_ar = (-0.55 * turn, -0.24 * turn, 0.0), (-0.55 * turn, 0.24 * turn, 0.0)
            b_el, b_er = (-1.15 * turn, 0.0, 0.0), (-1.15 * turn, 0.0, 0.0)
            b_eye = (lerp(0.032, 0.0, turn), 0.0)
            b_brow = -0.025 * turn
        else:
            b_yaw, b_head = -0.30, (0.02, 0.0, -0.18)
            b_al, b_ar, b_brow = (-0.25, 0.05, 0.0), (-0.25, -0.05, 0.0), 0.01
        b_blink = (f % 85 in (28, 29, 30)) or (cur_sid == "C13" and TOTAL - 30 <= f <= TOTAL - 23)
        rig_vivo.apply_living_frame(
            rigs["ElBrian"], f, (-3.60, 0.25, 0.0), b_yaw, breath_t=t, head_rot=b_head,
            arm_l=b_al, arm_r=b_ar, elbow_l=b_el, elbow_r=b_er, eye_look=b_eye,
            blink=b_blink, brow_lift=b_brow, mouth_shape=sh["BRIAN"],
        )

        # 2. MIKE (escucha -> se burla en C09 doblando codo señalando a Brian!)
        m_burl = 1.0 if cur_sid == "C09" else 0.0
        rig_vivo.apply_living_frame(
            rigs["ElMike"], f, (-4.95, 0.30, 0.0), 0.55, breath_t=t + 0.6,
            torso_lean=(-0.07 * m_burl, 0.04 * m_burl, 0.0),
            head_rot=(0.04, 0.0, 0.18),
            arm_l=(-0.35 - 1.05 * m_burl, 0.20 * m_burl, 0.0), elbow_l=(-0.45 - 0.45 * m_burl, 0.0, 0.0),
            arm_r=(-0.30, -0.10, 0.0), elbow_r=(-0.85, 0.0, 0.0),
            eye_look=(0.028 if m_burl else -0.015, 0.0),
            blink=(f % 90 in (18, 19)), brow_lift=0.04 * m_burl, mouth_shape=sh["MIKE"],
        )

        # 3. KEVIN (celebra con brazos arriba y codos doblados en C12 cuando vuelve la luz!)
        k_cel = 1.0 if cur_sid == "C12" else 0.0
        rig_vivo.apply_living_frame(
            rigs["ElKevin"], f, (-2.35, 0.45, 0.0), -0.52, breath_t=t + 1.1,
            head_rot=(0.06 * k_cel, 0.0, -0.15),
            arm_l=(-0.30 - 1.85 * k_cel, -0.25 * k_cel, 0.0), elbow_l=(-0.45 - 0.65 * k_cel, 0.0, 0.0),
            arm_r=(-0.30 - 1.85 * k_cel, 0.25 * k_cel, 0.0), elbow_r=(-0.45 - 0.65 * k_cel, 0.0, 0.0),
            blink=(f % 75 in (40, 41)), brow_lift=0.05 * k_cel, mouth_shape=sh["KEVIN"],
        )

        # 4. DOÑA LETY (frente a La Guadalupana preocupada por sus refrescos en C02)
        l_pan = 1.0 if cur_sid == "C02" else 0.0
        rig_vivo.apply_living_frame(
            rigs["DonaLety"], f, (-4.5, 14.8, 0.0), 0.08, breath_t=t + 0.3,
            head_rot=(0.04 * l_pan, 0.05 * math.sin(t * 7.0) * l_pan, 0.0),
            arm_l=(-0.30 - 1.10 * l_pan, -0.20 * l_pan, 0.0), elbow_l=(-0.95 * l_pan - 0.2, 0.0, 0.0),
            arm_r=(-0.30 - 1.10 * l_pan, 0.20 * l_pan, 0.0), elbow_r=(-0.95 * l_pan - 0.2, 0.0, 0.0),
            blink=(f % 88 in (22, 23)), brow_lift=0.05 * l_pan, mouth_shape=sh["LETY"],
        )

        # 5. MAMA (afuera de la casa de Brian con manos en la cintura regañandolo en C03!)
        ma_act = 1.0 if cur_sid == "C03" else 0.0
        rig_vivo.apply_living_frame(
            rigs["Mama"], f, (-0.6, -3.5, 0.0), math.pi - 0.12, breath_t=t + 0.9,
            torso_lean=(0.08 * ma_act, 0.0, 0.0), head_rot=(-0.05 * ma_act, 0.0, 0.0),
            arm_l=(-0.45, -0.45, 0.0), elbow_l=(-1.25, 0.0, 0.0),
            arm_r=(-0.45 - 0.75 * ma_act, 0.25, 0.0), elbow_r=(-0.55 - 0.45 * ma_act, 0.0, 0.0),
            blink=(f % 82 in (30, 31)), brow_lift=-0.025 * ma_act, mouth_shape=sh["MAMA"],
        )

        # 6. VALERIA + 7. EL SANTI (Zona Pudiente frente a la Escalade y porton electrico trabado!)
        v_act = 1.0 if cur_sid == "C04" else 0.0
        rig_vivo.apply_living_frame(
            rigs["LaValeria"], f, (34.8, 14.6, 0.0), 0.18, breath_t=t + 0.4,
            head_rot=(0.05 * v_act, 0.04 * math.sin(t * 6.0) * v_act, -0.15),
            arm_l=(-0.45 - 0.85 * v_act, -0.25, 0.0), elbow_l=(-1.15, 0.0, 0.0),
            arm_r=(-0.55 - 0.65 * v_act, 0.22, 0.0), elbow_r=(-1.05, 0.0, 0.0),
            eye_look=(-0.03 * v_act, 0.015 * v_act),
            blink=(f % 79 in (15, 16)), brow_lift=0.05 * v_act, mouth_shape=sh["VALERIA"],
        )
        s_act = 1.0 if cur_sid == "C05" else 0.0
        rig_vivo.apply_living_frame(
            rigs["ElSanti"], f, (36.4, 14.7, 0.0), -0.42, breath_t=t + 1.5,
            head_rot=(0.03, 0.0, 0.15),
            arm_l=(-0.35 - 0.65 * s_act, -0.10, 0.0), elbow_l=(-1.05, 0.0, 0.0),
            arm_r=(-0.35 - 0.55 * s_act, 0.12, 0.0), elbow_r=(-1.15, 0.0, 0.0),
            eye_look=(0.025 * s_act, 0.0),
            blink=(f % 84 in (50, 51)), brow_lift=0.03 * s_act, mouth_shape=sh["SANTI"],
        )

        # 8. EL GUERO + 9. LA CHAYO + 10-13. DON CHEPE, TIO BETO, ABUE LUPITA, LA YULI (reunidos en la Canchita!)
        g_act = 1.0 if cur_sid == "C06" else 0.0
        rig_vivo.apply_living_frame(
            rigs["ElGuero"], f, (23.8, 16.4, 0.0), -0.15, breath_t=t + 0.2,
            head_rot=(0.05 * g_act, 0.0, 0.15),
            arm_l=(-0.35 - 0.95 * g_act, -0.22, 0.0), elbow_l=(-0.95, 0.0, 0.0),
            arm_r=(-0.35 - 0.75 * g_act, 0.20, 0.0), elbow_r=(-0.85, 0.0, 0.0),
            blink=(f % 86 in (35, 36)), brow_lift=0.04 * g_act, mouth_shape=sh["GUERO"],
        )
        ch_act = 1.0 if cur_sid == "C07" else 0.0
        rig_vivo.apply_living_frame(
            rigs["LaChayo"], f, (25.1, 16.2, 0.0), 0.35, breath_t=t + 0.8,
            head_rot=(0.04 * ch_act, 0.0, -0.18),
            arm_l=(-0.45 - 0.95 * ch_act, -0.20, 0.0), elbow_l=(-1.05, 0.0, 0.0),
            arm_r=(-0.45 - 0.85 * ch_act, 0.20, 0.0), elbow_r=(-1.15, 0.0, 0.0),
            blink=(f % 72 in (24, 25)), brow_lift=0.04 * ch_act, mouth_shape=sh["CHAYO"],
        )
        # Vecinos del barrio observando y comentando alrededor de la cancha (TODOS articulados!)
        rig_vivo.apply_living_frame(rigs["AbueLupita"], f, (22.3, 17.6, 0.0), -0.35, breath_t=t + 0.5, arm_l=(-0.4, 0.1, 0), elbow_l=(-0.9, 0, 0), blink=(f % 95 in (10, 11)))
        rig_vivo.apply_living_frame(rigs["TioBeto"],    f, (26.5, 17.5, 0.0), 0.45,  breath_t=t + 1.0, arm_r=(-0.5, -0.1, 0), elbow_r=(-1.0, 0, 0), blink=(f % 91 in (45, 46)))
        rig_vivo.apply_living_frame(rigs["DonChepe"],   f, (21.3, 16.9, 0.0), -0.55, breath_t=t + 1.4, arm_l=(-0.3, 0.05, 0), elbow_l=(-0.8, 0, 0), blink=(f % 89 in (60, 61)))
        rig_vivo.apply_living_frame(rigs["LaYuli"],     f, (27.4, 16.6, 0.0), 0.58,  breath_t=t + 1.8, arm_r=(-0.8, 0.15, 0), elbow_r=(-1.2, 0, 0), blink=(f % 78 in (30, 31)))

        # 14-17. LOS 4 ADICTOS DETALLADOS SENTADOS 90° DOBLANDO RODILLAS ALREDEDOR DE LA FOGATA + LIP-SYNC 2D!
        db_talk = 1.0 if (sh["DON_BETO"] != "X") else 0.0
        rig_vivo.apply_living_frame(
            rigs["DonBeto"], f, (-34.8, 16.10, 0.12), 0.35, breath_t=t + 0.2, seated=True,
            head_rot=(0.04 * math.sin(t * 5.0) * db_talk, 0.0, 0.08 * math.sin(t * 2.0)),
            arm_l=(-0.45 - 0.35 * db_talk, -0.12, 0.0), elbow_l=(-0.95 - 0.35 * db_talk, 0.0, 0.0),
            arm_r=(-0.55 - 0.25 * db_talk, 0.12, 0.0), elbow_r=(-1.05, 0.0, 0.0),
            eye_look=(0.02 * math.sin(t * 1.5), 0.0),
            blink=(f % 94 in (20, 21)), brow_lift=0.03 * db_talk, mouth_shape=sh["DON_BETO"],
        )
        rig_vivo.apply_living_frame(
            rigs["ElFlaco"], f, (-33.4, 16.05, 0.10), -0.45, breath_t=t + 0.9, seated=True,
            head_rot=(-0.08 + 0.05 * math.sin(t * 2.5), 0.0, -0.12),
            arm_l=(-0.40, 0.10, 0.0), elbow_l=(-0.90, 0.0, 0.0),
            arm_r=(-0.40, -0.10, 0.0), elbow_r=(-0.90, 0.0, 0.0),
            blink=(f % 65 in (10, 11, 12, 13)),
        )
        rig_vivo.apply_living_frame(
            rigs["ElChuy"], f, (-32.6, 15.15, 0.08), -1.15, breath_t=t + 1.6, seated=True,
            head_rot=(0.02, 0.0, 0.10 * math.sin(t * 1.8)),
            arm_l=(-0.45, 0.08, 0.0), elbow_l=(-0.95, 0.0, 0.0),
            arm_r=(-0.50, -0.10, 0.0), elbow_r=(-1.05, 0.0, 0.0),
            blink=(f % 82 in (35, 36)),
        )
        rig_vivo.apply_living_frame(
            rigs["ElGuicho"], f, (-35.6, 15.15, 0.10), 1.15, breath_t=t + 2.1, seated=True,
            head_rot=(0.04 * math.sin(t * 3.0), 0.0, -0.08),
            arm_l=(-0.55, -0.12, 0.0), elbow_l=(-1.10, 0.0, 0.0),
            arm_r=(-0.60, 0.15, 0.0), elbow_r=(-1.15, 0.0, 0.0),
            blink=(f % 88 in (55, 56)),
        )

        # FX comicos en momentos clave ('!' en el apagon C01 + gota de sudor en Valeria C04)
        if cur_sid == "C01" and t >= t_spark:
            bn = smoothstep((t - t_spark) / 0.18)
            fx_alert.location, fx_alert.scale = (-3.60, 0.25, 2.78 + 0.10 * bn), (bn, bn, bn)
        else:
            fx_alert.location, fx_alert.scale = (-3.60, 0.25, -20.0), (0.001, 0.001, 0.001)
        fx_alert.keyframe_insert(data_path="location", frame=f)
        fx_alert.keyframe_insert(data_path="scale", frame=f)

        if cur_sid == "C04":
            fx_sudor.location = (35.15, 14.32, 2.28 - smoothstep(u) * 0.26)
            fx_sudor.scale = (1.1, 1.1, 1.1)
        else:
            fx_sudor.location, fx_sudor.scale = (35.15, 14.32, -20.0), (0.001, 0.001, 0.001)
        fx_sudor.keyframe_insert(data_path="location", frame=f)
        fx_sudor.keyframe_insert(data_path="scale", frame=f)

        # --- 13 CAMARAS CINEMATOGRAFICAS ---
        su = smoothstep(u)
        if cur_sid == "C01":
            sp_u = smoothstep((t - (t_spark - 0.20)) / 0.35)
            key_cam(cams["C01"], f,
                    (lerp(-4.7, -3.9, su), lerp(-3.6, -3.1, su), lerp(1.05, 1.38, su)),
                    (lerp(-3.65, -4.65, sp_u), lerp(0.0, 0.65, sp_u), lerp(1.45, 2.25, sp_u)),
                    22.0, 6.0)
        elif cur_sid == "C02":
            key_cam(cams["C02"], f, (-4.5 + su * 0.35, 10.6, 1.65), (-4.5, 14.8, 1.65), 26.0, 5.2)
        elif cur_sid == "C03":
            key_cam(cams["C03"], f, (-0.8, 0.25, 1.62), (-0.6, -3.5, 1.55), 26.0, 5.2)
        elif cur_sid == "C04":
            key_cam(cams["C04"], f, (lerp(32.5, 33.4, su), lerp(9.2, 10.0, su), 1.65), (35.3, 14.4, 1.72), 26.0, 5.2)
        elif cur_sid == "C05":
            key_cam(cams["C05"], f, (34.4 + su * 0.3, 10.8, 1.68), (36.2, 14.7, 1.68), 32.0, 4.8)
        elif cur_sid == "C06":
            key_cam(cams["C06"], f, (lerp(22.2, 23.6, su), 10.4, 1.85), (24.5, 16.8, 1.65), 22.0, 6.2)
        elif cur_sid == "C07":
            key_cam(cams["C07"], f, (26.2 - su * 0.4, 11.4, 1.68), (24.8, 16.4, 1.62), 26.0, 5.4)
        elif cur_sid == "C08":
            key_cam(cams["C08"], f, (-2.6 + su * 0.25, -3.2, 1.68), (-4.8, 1.2, 1.68), 22.0, 6.0)
        elif cur_sid == "C09":
            key_cam(cams["C09"], f, (-2.3 + su * 0.2, -2.55, 1.72), (-4.9, 0.30, 1.68), 30.0, 5.2)
        elif cur_sid == "C10":
            key_cam(cams["C10"], f, (lerp(-39.2, -37.8, su), lerp(6.2, 7.6, su), 1.92), (-34.2, 15.6, 1.58), 22.0, 6.5)
        elif cur_sid == "C11":
            key_cam(cams["C11"], f, (lerp(-35.9, -35.1, su), lerp(11.3, 11.9, su), 1.48), (-34.4, 15.8, 1.38), 30.0, 4.8)
        elif cur_sid == "C12":
            key_cam(cams["C12"], f, (-3.4, -3.65 + su * 0.2, 1.68), (-3.3, 0.35, 1.65), 22.0, 6.2)
        else:
            key_cam(cams["C13"], f, (-3.55, lerp(-2.95, -2.65, su), 1.76), (-3.60, 0.25, 1.75), lerp(32.0, 42.0, su), 4.8)

    # 5. Render oficial 1080x1920 @ 30fps con motion blur, anti-flickering y Compositor activo
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.render.filter_size = 1.85

    ee = scene.eevee
    ee.taa_render_samples = 16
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
    print(f"OK! {TOTAL} frames del Episodio Coral renderizados en {TMP_DIR}")


if __name__ == "__main__":
    main()
