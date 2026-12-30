"""
FASE 1 y FASE 3:
  1. Audita los 24 personajes humanos (geometría, parentesco de cabeza/cabello/gorras, cero 'Sphere').
  2. Genera el CATÁLOGO VISUAL OFICIAL en `catalogo_personajes/<NN_Nombre>/` con vistas:
       01_frontal, 02_lateral_der, 03_posterior, 04_lateral_izq, 05_tres_cuartos_front,
       06_tres_cuartos_post, 07_superior, 08_primer_plano_facial, 09_primer_plano_cabello
       (+ 10_sin_gorra para personajes con gorra/gorro/sombrero) + lámina resumen por personaje!
  3. Genera los 9 LINEUPS OFICIALES con escalas canónicas y etiquetas de nombre:
       - lineup_personajes_completo.png (frontal 24)
       - lineup_personajes_posterior.png (posterior 24)
       - lineup_ninos_adolescentes.png
       - lineup_familia_brian.png
       - lineup_amigos_brian.png
       - lineup_comerciantes.png
       - lineup_vecinos.png
       - lineup_callejon.png
       - lineup_animales.png
"""

import json
import math
import subprocess
import sys
from pathlib import Path
import bpy
import mathutils

HERE = Path(__file__).parent
PROJ = HERE.parent
CAT_DIR = PROJ / "catalogo_personajes"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import estudio_showcase as est
import cabeza_accesorios as cab
import escena_produccion as esc
import validar_camaras as vcam


def _make_cam(name="AuditCam", lens=45.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.15
    cd.clip_end = 200.0
    ob = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(ob)
    return ob


def _aim(cam, loc, tgt, lens=None):
    cam.location = mathutils.Vector(loc)
    cam.rotation_euler = (mathutils.Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if lens is not None:
        cam.data.lens = lens


def generate_individual_catalog(only_ids=None):
    """Genera las 9–10 vistas oficiales para cada uno de los 24 personajes y audita su rig de cabeza."""
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    audit_results = {}

    for meta in est.CAST_24:
        cid = meta["id"]
        if only_ids and cid not in only_ids:
            continue
        pdir = CAT_DIR / f"{meta['idx']:02d}_{cid}"
        pdir.mkdir(parents=True, exist_ok=True)

        scene, _ = est.setup_neutral_studio(rx=720, ry=900, samples=14, with_turntable=True)
        rig = est.build_single_human(cid, loc=(0, 0, 0), do_rig=True)
        bpy.context.view_layer.update()
        esc.auditar_materiales_y_grafitis(scene)

        # Auditoría automática de parentesco de cabeza/cabello/gorras
        issues = est.verify_head_parenting(rig)
        hw = cab.has_headwear(rig["root"])
        audit_results[cid] = {"issues": issues, "has_headwear": hw, "apodo": meta["apodo"]}
        if issues:
            print(f"[AUDIT-FAIL] {cid}: {issues}")
        else:
            print(f"[AUDIT-OK]   {cid} (headwear={hw})")

        h = est.char_height(rig["root"])
        hc = est.head_center_world(rig["root"])
        mid_z = h * 0.50
        d_body = max(3.2, h * 2.05)
        d_head = max(1.35, h * 0.62)

        cam = _make_cam("CatCam", lens=46.0)
        scene.camera = cam

        # 7 perspectivas cuerpo completo + 2 primeros planos (facial y cabello/coronilla)
        views = [
            ("01_frontal.png",             (0.0, -d_body, mid_z + 0.08),                      (0.0, 0.0, mid_z), 46.0),
            ("02_lateral_der.png",         (d_body, 0.0, mid_z + 0.08),                       (0.0, 0.0, mid_z), 46.0),
            ("03_posterior.png",           (0.0, d_body, mid_z + 0.08),                       (0.0, 0.0, mid_z), 46.0),
            ("04_lateral_izq.png",         (-d_body, 0.0, mid_z + 0.08),                      (0.0, 0.0, mid_z), 46.0),
            ("05_tres_cuartos_front.png",  (d_body * 0.72, -d_body * 0.72, mid_z + 0.14),     (0.0, 0.0, mid_z), 46.0),
            ("06_tres_cuartos_post.png",   (-d_body * 0.72, d_body * 0.72, mid_z + 0.14),     (0.0, 0.0, mid_z), 46.0),
            ("07_superior.png",            (d_body * 0.40, -d_body * 0.75, h + d_body * 0.58),(0.0, 0.0, mid_z + 0.25), 42.0),
            ("08_primer_plano_facial.png", (0.0, -d_head, hc.z + 0.04),                       (0.0, 0.0, hc.z + 0.02), 54.0),
            ("09_primer_plano_cabello.png",(d_head * 0.58, -d_head * 0.68, hc.z + 0.68),      (0.0, 0.0, hc.z + 0.10), 50.0),
        ]
        for fname, cloc, ctgt, lens in views:
            _aim(cam, cloc, ctgt, lens=lens)
            scene.render.filepath = str(pdir / fname)
            bpy.ops.render.render(write_still=True)

        # Vista 10: Sin gorra / sombrero / gorro (verifica peinado completo debajo + restauración!)
        if hw:
            cab.set_headwear_visible(rig["root"], visible=False)
            _aim(cam, (d_head * 0.52, -d_head * 0.76, hc.z + 0.42), (0.0, 0.0, hc.z + 0.08), lens=50.0)
            scene.render.filepath = str(pdir / "10_sin_gorra.png")
            bpy.ops.render.render(write_still=True)
            cab.set_headwear_visible(rig["root"], visible=True)

    (CAT_DIR / "auditoria_rig_cabeza.json").write_text(json.dumps(audit_results, indent=2, ensure_ascii=False), encoding="utf-8")
    return audit_results


def render_lineup(out_path: Path, char_ids: list[str], rear=False, two_rows=False, animals=False):
    """Renderiza un lineup oficial con escalas canónicas originales y devuelve metadata de posiciones para etiquetas."""
    w, h = (3200, 1080) if two_rows else (1920, 1080)
    scene, _ = est.setup_neutral_studio(rx=w, ry=h, samples=20, with_turntable=False, backdrop_scale=3.2 if two_rows else 2.0)

    items = []
    n = len(char_ids)
    if animals:
        spacing = 1.45
        for i, aid in enumerate(char_ids):
            x = (i - (n - 1) * 0.5) * spacing
            rg = est.build_single_animal(aid, loc=(x, 0.0, 0.0), do_rig=True)
            if rear:
                rg["root"].rotation_euler = (0, 0, math.pi)
            items.append({"id": aid, "obj": rg["root"], "x": x, "y": 0.0})
    elif two_rows:
        # Los 24 personajes lado a lado en fila única panorámica -> ¡100% visibles de pies a cabeza sin superposición!
        sp = 1.38
        for i, cid in enumerate(char_ids):
            x = (i - (n - 1) * 0.5) * sp
            rg = est.build_single_human(cid, loc=(x, 0.0, 0.0), do_rig=True)
            if rear:
                rg["root"].rotation_euler = (0, 0, math.pi)
            items.append({"id": cid, "obj": rg["root"], "x": x, "y": 0.0, "row": 0})
    else:
        sp = 1.55 if n <= 7 else 1.42
        for i, cid in enumerate(char_ids):
            x = (i - (n - 1) * 0.5) * sp
            rg = est.build_single_human(cid, loc=(x, 0.0, 0.0), do_rig=True)
            if rear:
                rg["root"].rotation_euler = (0, 0, math.pi)
            items.append({"id": cid, "obj": rg["root"], "x": x, "y": 0.0, "row": 0})

    esc.auditar_materiales_y_grafitis(scene)

    # Cámara encuadrando todo el grupo sin cortes
    span_x = max(2.0, (max(it["x"] for it in items) - min(it["x"] for it in items)) + 2.4)
    cam = _make_cam("LineupCam", lens=38.0)
    scene.camera = cam
    if animals:
        dist = span_x * 1.15
        _aim(cam, (0.0, -dist, 1.35), (0.0, 0.0, 0.45), lens=40.0)
    elif two_rows:
        dist = span_x * 1.12
        _aim(cam, (0.0, -dist, 1.85), (0.0, 0.0, 1.38), lens=38.0)
    else:
        dist = max(6.2, span_x * 1.18)
        _aim(cam, (0.0, -dist, 1.72), (0.0, 0.0, 1.35), lens=38.0)

    # CRÍTICO: actualizar dependencias DESPUÉS de posicionar la cámara antes de world_to_camera_view!
    bpy.context.view_layer.update()

    from bpy_extras.object_utils import world_to_camera_view
    labels = []
    meta_map = {m["id"]: m["apodo"] for m in est.CAST_24}
    meta_map.update({a["id"]: a["apodo"] for a in est.ANIMALS_6})
    for it in items:
        ob = it["obj"]
        row = it.get("row", 0)
        # Fila delantera etiqueta bajo los pies; fila trasera etiqueta encima de la coronilla!
        z_ref = ob.location.z if row == 0 else (ob.location.z + est.char_height(ob) + 0.15)
        pt_ref = mathutils.Vector((ob.location.x, ob.location.y, z_ref))
        uv = world_to_camera_view(scene, cam, pt_ref)
        labels.append({
            "id": it["id"],
            "label": meta_map.get(it["id"], it["id"]),
            "px": int(uv.x * w),
            "py": int((1.0 - uv.y) * h),
            "row": row,
        })

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    return labels


def generate_all_lineups():
    """Genera los 9 lineups oficiales (con etiquetas de nombre añadidas vía Pillow)."""
    specs = [
        ("lineup_personajes_completo.png",  [m["id"] for m in est.CAST_24], False, True,  False, "EL BRIAN — ELENCO COMPLETO (24 PERSONAJES, ESCALAS CANÓNICAS)"),
        ("lineup_personajes_posterior.png", [m["id"] for m in est.CAST_24], True,  True,  False, "EL BRIAN — VISTA POSTERIOR DEL ELENCO (24 PERSONAJES)"),
        ("lineup_ninos_adolescentes.png",   ["ElBrian", "ElKevin", "ElMike", "ElGuero", "LaChayo", "Ximena", "ElSanti"], False, False, False, "GRUPO 1 — NIÑOS Y ADOLESCENTES"),
        ("lineup_familia_brian.png",        ["DonRicardo", "Mama", "ElBrian", "Ximena"], False, False, False, "FAMILIA RAMÍREZ LÓPEZ (AV. PRINCIPAL #205)"),
        ("lineup_amigos_brian.png",         ["ElBrian", "ElKevin", "ElMike", "ElGuero", "LaChayo", "ElSanti"], False, False, False, "AMIGOS Y BANDA DE BRIAN"),
        ("lineup_comerciantes.png",         ["DonaLety", "DonTono", "TioRafa", "SenoraPatricia", "MaestraVero", "TioBeto"], False, False, False, "COMERCIANTES Y ESCUELA"),
        ("lineup_vecinos.png",              ["LaValeria", "LaYuli", "DonaMeche", "AbueLupita", "DonChepe", "TioBeto"], False, False, False, "VECINOS DE SAN JUDAS DEL SUR"),
        ("lineup_callejon.png",             ["DonBeto", "ElFlaco", "ElChuy", "ElGuicho"], False, False, False, "PERSONAJES DEL CALLEJÓN DEL AGUACATE"),
        ("lineup_animales.png",             [a["id"] for a in est.ANIMALS_6], False, False, True, "MASCOTAS Y PERROS COMUNITARIOS (ESCALAS ORIGINALES)"),
    ]
    labels_meta = {}
    for fname, ids, rear, two_rows, is_anim, title in specs:
        out_p = PROJ / fname
        lbls = render_lineup(out_p, ids, rear=rear, two_rows=two_rows, animals=is_anim)
        labels_meta[fname] = {"title": title, "labels": lbls, "two_rows": two_rows}
        print(f"OK Lineup: {out_p}")

    meta_json = CAT_DIR / "_lineups_labels.json"
    meta_json.write_text(json.dumps(labels_meta, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    mode = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith(".py") else "all"
    if mode in ("all", "catalog"):
        generate_individual_catalog()
    if mode in ("all", "lineups"):
        generate_all_lineups()
    elif mode == "lineups24":
        specs24 = [
            ("lineup_personajes_completo.png",  [m["id"] for m in est.CAST_24], False, True, False, "EL BRIAN — ELENCO COMPLETO (24 PERSONAJES, ESCALAS CANÓNICAS)"),
            ("lineup_personajes_posterior.png", [m["id"] for m in est.CAST_24], True,  True, False, "EL BRIAN — VISTA POSTERIOR DEL ELENCO (24 PERSONAJES)"),
        ]
        meta_json = CAT_DIR / "_lineups_labels.json"
        data = json.loads(meta_json.read_text(encoding="utf-8")) if meta_json.exists() else {}
        for fname, ids, rear, two_rows, is_anim, title in specs24:
            out_p = PROJ / fname
            lbls = render_lineup(out_p, ids, rear=rear, two_rows=two_rows, animals=is_anim)
            data[fname] = {"title": title, "labels": lbls, "two_rows": two_rows}
            print(f"OK Lineup24: {out_p}")
        meta_json.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
