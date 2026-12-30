"""
Recorrido fotográfico VIVO de toda Colonia San Judas del Sur v3 (6 fotos nuevas *_v5.png):
Puebla las calles, plaza, cancha y el Callejón del Aguacate con:
  - TODOS los personajes humanos (rig_vivo v2 con codos, rodillas 90° en la fogata y poses expresivas)
  - TODAS las mascotas y fauna (Tyson, Princesa, El Micho, La Manchitas, Solovino, Prieto, rata, moscas)
  - Trabajadores terciarios + vehículos (CFE, Coca, Rappi, Mercado Libre, Gas LP, Basura) + tráfico
"""

import math
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import colonia_cdmx_v3
import build_lineup
import build_nuevos_5
import build_homeless_barrio
import build_perros_y_gatos
import build_terciarios_y_vehiculos
import build_extras_bichos
import build_trafico_cdmx as traf
import rig_vivo


def load_main8():
    """Importa los 8 personajes principales aprobados ocultando el piso/luces temporales."""
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render
    names = ("ElBrian", "ElKevin", "DonaLety", "Mama", "ElGuero", "ElMike", "LaChayo", "LaValeria")
    return {nm: rig_vivo.rig_vivo(bpy.data.objects[nm]) for nm in names}


def populate_life():
    # 1. Los 5 personajes nuevos
    new5 = {
        "DonChepe":   build_nuevos_5.make_person("DonChepe", (0, 0, 0), 0.98, 1.00,
                                                 (0.56, 0.36, 0.23, 1), (0.68, 0.66, 0.64, 1),
                                                 (0.36, 0.42, 0.28, 1), (0.28, 0.24, 0.20, 1), (0.26, 0.18, 0.12, 1),
                                                 mustache=True, hat_col=(0.56, 0.42, 0.26, 1)),
        "TioBeto":    build_nuevos_5.make_person("TioBeto", (0, 0, 0), 1.04, 1.28,
                                                 (0.52, 0.34, 0.21, 1), (0.14, 0.10, 0.08, 1),
                                                 (0.14, 0.34, 0.72, 1), (0.20, 0.22, 0.26, 1), (0.16, 0.16, 0.18, 1),
                                                 mustache=True, belly=True, cap_col=(0.14, 0.34, 0.72, 1)),
        "AbueLupita": build_nuevos_5.make_person("AbueLupita", (0, 0, 0), 0.84, 1.06,
                                                 (0.60, 0.40, 0.26, 1), (0.86, 0.85, 0.82, 1),
                                                 (0.60, 0.44, 0.68, 1), (0.24, 0.22, 0.28, 1), (0.30, 0.22, 0.18, 1),
                                                 bun=True, long_hair=True),
        "ElSanti":    build_nuevos_5.make_person("ElSanti", (0, 0, 0), 0.88, 0.92,
                                                 (0.88, 0.70, 0.56, 1), (0.36, 0.24, 0.14, 1),
                                                 (0.24, 0.52, 0.74, 1), (0.72, 0.64, 0.46, 1), (0.88, 0.86, 0.82, 1),
                                                 glasses=True),
        "LaYuli":     build_nuevos_5.make_person("LaYuli", (0, 0, 0), 1.00, 0.94,
                                                 (0.46, 0.29, 0.18, 1), (0.09, 0.08, 0.08, 1),
                                                 (0.12, 0.12, 0.14, 1), (0.48, 0.50, 0.54, 1), (0.92, 0.90, 0.88, 1),
                                                 long_hair=True, streak_col=(0.90, 0.26, 0.56, 1)),
    }
    # 2. Los 4 adictos detallados en Callejón del Aguacate
    mk = build_homeless_barrio.make_mat
    s_m, s_t, s_o = mk("H_SM", (0.52, 0.34, 0.22, 1)), mk("H_ST", (0.66, 0.46, 0.32, 1)), mk("H_SO", (0.42, 0.27, 0.18, 1))
    h_g, h_n, h_c = mk("H_HG", (0.36, 0.34, 0.32, 1)), mk("H_HN", (0.10, 0.09, 0.09, 1)), mk("H_HC", (0.24, 0.16, 0.10, 1))
    sh_d = mk("H_ShD", (0.18, 0.17, 0.16, 1))
    homeless = {
        "DonBeto":  build_homeless_barrio.make_homeless("DonBeto", (0, 0, 0), s_m, h_g,
                                                        mk("DB_sh", (0.42, 0.38, 0.28, 1)), mk("DB_pa", (0.24, 0.24, 0.26, 1)), sh_d,
                                                        beard_mat=h_g, hat_mat=mk("DB_ht", (0.30, 0.26, 0.22, 1)), bottle=True, height=0.98),
        "ElFlaco":  build_homeless_barrio.make_homeless("ElFlaco", (0, 0, 0), s_o, h_n,
                                                        mk("EF_sh", (0.28, 0.34, 0.30, 1)), mk("EF_pa", (0.20, 0.22, 0.28, 1)), sh_d,
                                                        hat_mat=mk("EF_ht", (0.36, 0.18, 0.18, 1)), torso_w=0.48, height=1.00),
        "ElChuy":   build_homeless_barrio.make_homeless("ElChuy", (0, 0, 0), s_t, h_c,
                                                        mk("EC_sh", (0.46, 0.30, 0.22, 1)), mk("EC_pa", (0.26, 0.24, 0.20, 1)), sh_d,
                                                        beard_mat=h_c, cardboard=True, height=0.94),
        "ElGuicho": build_homeless_barrio.make_homeless("ElGuicho", (0, 0, 0), s_m, h_n,
                                                        mk("EG_sh", (0.32, 0.28, 0.40, 1)), mk("EG_pa", (0.22, 0.24, 0.22, 1)), sh_d,
                                                        jacket_mat=mk("EG_jk", (0.34, 0.26, 0.18, 1)), hat_mat=mk("EG_ht", (0.48, 0.18, 0.16, 1)),
                                                        bottle=True, height=0.96),
    }

    # 3. Mascotas y fauna distribuidas por toda la colonia
    tyson = build_nuevos_5.make_pitbull("Tyson_Pitbull", (-11.6, 4.9, 0.16))
    tyson.rotation_euler = (0.0, 0.0, 0.45)
    princesa = build_nuevos_5.make_chihuahua("Princesa_Chihuahua", (17.8, 5.0, 0.16))
    princesa.rotation_euler = (0.0, 0.0, -0.35)
    pm = build_perros_y_gatos.make_mat
    m_ey, m_ns = pm("PG_Eye", (0.05, 0.05, 0.06, 1)), pm("PG_Nos", (0.08, 0.07, 0.07, 1))
    build_perros_y_gatos.make_gato("ElMicho", (-7.2, 5.1, 0.16), pm("MC_B", (0.76, 0.46, 0.16, 1)),
                                   pm("MC_P", (0.42, 0.22, 0.08, 1)), pm("MC_W", (0.94, 0.92, 0.88, 1)), m_ey, m_ns)
    build_perros_y_gatos.make_gato("LaManchitas", (23.2, 16.4, 0.08), pm("MN_W", (0.94, 0.92, 0.88, 1)),
                                   pm("MN_O", (0.86, 0.42, 0.12, 1)), pm("MN_K", (0.12, 0.12, 0.14, 1)), m_ey, m_ns)
    build_perros_y_gatos.make_perro("Perro_Solovino", (16.5, 16.2, 0.08), (0.34, 0.72, 0.32), 0.38,
                                    pm("PS_F", (0.68, 0.50, 0.26, 1)), pm("PS_A", (0.86, 0.76, 0.58, 1)), m_ns, m_ey)
    build_perros_y_gatos.make_perro("Perro_Prieto", (-25.2, 12.8, 0.10), (0.30, 0.62, 0.28), 0.32,
                                    pm("PP_F", (0.12, 0.12, 0.13, 1)), pm("PP_A", (0.64, 0.42, 0.22, 1)), m_ns, m_ey)
    rata = build_extras_bichos.make_rata(loc=(-26.4, 13.8, 0.10))
    rata.rotation_euler = (0.0, 0.0, 0.8)
    for i in range(3):
        build_extras_bichos.make_mosca(f"Mosca_{i}", (-25.8 + i * 0.25, 15.6 + i * 0.15, 1.45))

    # 4. Vehículos extra de tráfico y lujo (puros bmesh -> instantáneos!)
    ang_ne = math.radians(26)
    traf.make_vehiculo("march", "Diag_March", loc=(28.0, 46.0, 0.0), rot_z=ang_ne + math.pi * 0.5, seed=91)
    traf.make_vehiculo("moto_deportiva", "Diag_Moto", loc=(36.0, 50.0, 0.0), rot_z=ang_ne - math.pi * 0.5, seed=92)
    traf.make_vehiculo("suburban", "Lux_Suburban", loc=(23.6, 3.65, 0.08), rot_z=math.pi * 0.5, color=(0.06, 0.06, 0.07, 1.0))
    traf.make_vehiculo("crv", "Plaza_CRV", loc=(18.5, -18.5, 0.0), rot_z=0.35, seed=93)
    traf.make_vehiculo("camion_caja", "Cancha_Camion", loc=(25.5, 19.5, 0.0), rot_z=-math.pi * 0.5, seed=94)
    traf.make_vehiculo("moto_cargo", "Av_MotoCargo", loc=(2.0, -1.6, 0.0), rot_z=math.pi * 0.5, seed=95)

    rigs = {nm: rig_vivo.rig_vivo(obj) for nm, obj in {**new5, **homeless}.items()}
    return rigs


def main():
    # 1. Primero crear LOS 17 HUMANOS + MASCOTAS + FAUNA en escena vacia (O(1) super rapido!)
    orig_render = bpy.ops.render.render
    bpy.ops.render.render = lambda *a, **kw: None
    try:
        build_lineup.main()
    finally:
        bpy.ops.render.render = orig_render

    keep_prefixes = ("ElBrian", "ElKevin", "DonaLety", "Mama", "ElGuero", "ElMike", "LaChayo", "LaValeria")
    for obj in list(bpy.data.objects):
        is_keep = any(obj.name.startswith(k) for k in keep_prefixes)
        if not is_keep and obj.parent is None:
            bpy.data.objects.remove(obj, do_unlink=True)
    main8 = {nm: rig_vivo.rig_vivo(bpy.data.objects[nm]) for nm in keep_prefixes}
    extra_rigs = populate_life()

    # Guardar todo el elenco en _tmp_cast_all.blend (se appendea instantaneo sobre Colonia v3!)
    tmp_blend = HERE / "_tmp_cast_all.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend))
    print("OK! Elenco completo guardado en temp blend")

    # 2. Construir la Colonia v3 oficial completa (puros bmesh -> instantaneo!)
    scene = colonia_cdmx_v3.build_colonia_v3()

    # 3. Anexar todo el elenco ya articulado desde _tmp_cast_all.blend
    with bpy.data.libraries.load(str(tmp_blend), link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects]
    for ob in data_to.objects:
        if ob is not None:
            bpy.context.collection.objects.link(ob)
    tmp_blend.unlink(missing_ok=True)
    print("OK! Elenco anexado sobre Colonia v3")

    # Re-obtener referencias a los rigs anexados (solo roots y pivotes ya existen!)
    def _find_rig(nm):
        root = bpy.data.objects[nm]
        return {
            "root": root,
            "name": nm,
            "legs": {
                "L": bpy.data.objects.get(f"{nm}_pLL"),
                "R": bpy.data.objects.get(f"{nm}_pLR"),
            },
            "knees": {
                "L": bpy.data.objects.get(f"{nm}_pKL"),
                "R": bpy.data.objects.get(f"{nm}_pKR"),
            },
            "torso": bpy.data.objects.get(f"{nm}_pT"),
            "head": bpy.data.objects.get(f"{nm}_pH"),
            "arm_l": bpy.data.objects.get(f"{nm}_pAL"),
            "arm_r": bpy.data.objects.get(f"{nm}_pAR"),
            "elbow_l": bpy.data.objects.get(f"{nm}_pEL"),
            "elbow_r": bpy.data.objects.get(f"{nm}_pER"),
            "mouth": bpy.data.objects.get(f"{nm}_m"),
            "pupils": [p for p in (bpy.data.objects.get(f"{nm}_ePL"), bpy.data.objects.get(f"{nm}_ePR")) if p],
            "brows": [b for b in (bpy.data.objects.get(f"{nm}_brL"), bpy.data.objects.get(f"{nm}_brR")) if b],
        }

    # --- POSAR LOS 17 PERSONAJES POR TODA LA COLONIA ---
    def _pose(nm, loc, yaw, seated=False, arm_l=None, elbow_l=None, arm_r=None, elbow_r=None):
        ob = bpy.data.objects.get(nm)
        if not ob:
            return
        ob.location = loc
        ob.rotation_euler = (0.0, 0.0, yaw)
        if seated:
            for side in ("L", "R"):
                pL = bpy.data.objects.get(f"{nm}_pLL" if side == "L" else f"{nm}_pLR")
                pK = bpy.data.objects.get(f"{nm}_pKL" if side == "L" else f"{nm}_pKR")
                if pL:
                    pL.rotation_euler = (-1.42, 0.0, 0.0)
                if pK:
                    pK.rotation_euler = (1.42, 0.0, 0.0)
        pAL = bpy.data.objects.get(f"{nm}_pAL")
        pAR = bpy.data.objects.get(f"{nm}_pAR")
        pEL = bpy.data.objects.get(f"{nm}_pEL")
        pER = bpy.data.objects.get(f"{nm}_pER")
        if pAL and arm_l:
            pAL.rotation_euler = arm_l
        if pAR and arm_r:
            pAR.rotation_euler = arm_r
        if pEL and elbow_l:
            pEL.rotation_euler = elbow_l
        if pER and elbow_r:
            pER.rotation_euler = elbow_r

    # Zona 1: Av. Insurgentes / Tiendita / Puesto de tacos
    _pose("ElBrian",  (-13.0, 4.9, 0.16), -0.35, arm_l=(-0.7, -0.15, 0), elbow_l=(-0.9, 0, 0))
    _pose("ElMike",   (-14.5, 4.95, 0.16), 0.45, arm_r=(-0.6, 0.15, 0), elbow_r=(-0.8, 0, 0))
    _pose("ElKevin",  (-10.4, 4.95, 0.16), -0.55, arm_l=(-0.9, -0.1, 0), elbow_l=(-0.8, 0, 0))
    _pose("DonaLety", (-6.2, 5.1, 0.16), 0.12, arm_l=(-0.45, -0.1, 0), elbow_l=(-1.0, 0, 0))
    _pose("Mama",     (-16.2, -4.9, 0.16), math.pi + 0.15, arm_l=(-0.45, -0.45, 0), elbow_l=(-1.2, 0, 0))

    # Zona 2: Callejón del Aguacate (4 adictos SENTADOS 90° en la fogata!)
    ax = -26.0
    _pose("DonBeto",  (ax - 0.72, 17.65, 0.22), 0.42, seated=True, arm_l=(-0.6, -0.1, 0), elbow_l=(-1.0, 0, 0))
    _pose("ElFlaco",  (ax + 0.72, 17.65, 0.22), -0.48, seated=True, arm_r=(-0.5, 0.1, 0), elbow_r=(-0.9, 0, 0))
    _pose("ElChuy",   (ax + 0.85, 16.35, 0.20), -1.25, seated=True, arm_l=(-0.5, 0.1, 0), elbow_l=(-1.0, 0, 0))
    _pose("ElGuicho", (ax - 0.88, 16.30, 0.22), 1.25, seated=True, arm_r=(-0.6, 0.1, 0), elbow_r=(-1.1, 0, 0))

    # Zona 3: Cancha rápida + vecinos
    _pose("ElGuero",    (18.2, 16.5, 0.08), -0.25, arm_l=(-0.8, -0.2, 0), elbow_l=(-0.9, 0, 0))
    _pose("LaChayo",    (20.2, 16.3, 0.08), 0.35, arm_r=(-0.8, 0.2, 0), elbow_r=(-1.0, 0, 0))
    _pose("AbueLupita", (15.4, 17.2, 0.08), -0.45)
    _pose("TioBeto",    (22.0, 17.2, 0.08), 0.45, arm_r=(-0.5, -0.1, 0), elbow_r=(-1.0, 0, 0))

    # Zona 4: Plaza y Kiosco
    _pose("DonChepe", (22.8, -16.2, 0.14), 0.25)
    _pose("LaYuli",   (26.6, -16.4, 0.14), -0.35, arm_l=(-0.7, -0.1, 0), elbow_l=(-1.1, 0, 0))

    # Zona 5: Casa Pudiente revuelta en Av. Insurgentes (Valeria + Santi + Princesa)
    _pose("LaValeria", (18.8, 5.0, 0.16), 0.15, arm_l=(-0.6, -0.2, 0), elbow_l=(-1.1, 0, 0))
    _pose("ElSanti",   (20.4, 5.1, 0.16), -0.35, arm_r=(-0.5, 0.1, 0), elbow_r=(-1.0, 0, 0))

    # --- RENDERIZAR 6 FOTOS NUEVAS DEL RECORRIDO (*_v5.png) ---
    scene.eevee.taa_render_samples = 24
    bpy.ops.object.camera_add(location=(0, 0, 5))
    cam = bpy.context.object
    scene.camera = cam
    cam.data.clip_start = 0.25
    cam.data.clip_end = 480.0

    shots = [
        ("tour_03_cancha_y_vecinos_v6.png",       (1080, 1920), (19.0, 13.8, 1.95),  (19.0, 18.2, 1.55), 22),
        ("tour_04_plaza_y_kiosco_v6.png",         (1080, 1920), (20.2, -13.2, 2.15), (25.0, -21.5, 1.65), 22),
        ("tour_05_casa_pudiente_contraste_v6.png",(1080, 1920), (16.4, -2.4, 2.05),  (20.0, 6.2, 2.35), 22),
    ]
    for fname, (rx, ry), loc, tgt, lens in shots:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        cam.location = mathutils.Vector(loc)
        cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        out = HERE / fname
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print(f"OK! {out}")


if __name__ == "__main__":
    main()
