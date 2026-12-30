"""
Validador preventivo de cámaras para la serie "El Brian" (Blender 5.3.1 / EEVEE Next).

Detecta automáticamente antes de renderizar:
  1. CAMERA_INSIDE_SOLID     : Cámara dentro de un edificio, pared u objeto sólido (o más cerca que clip_start).
  2. VIEW_OBSTRUCTED         : Superficie o malla que obstruye el encuadre o bloquea la línea de visión hacia un personaje.
  3. TEXTURE_PLANE_TOO_CLOSE : Plano con textura de imagen (grafiti, rótulo, referencia) demasiado cerca de la lente,
                               visto por su reverso o cubriendo una fracción excesiva del encuadre.
  4. SUBJECT_OUT_OF_FRAME    : Personajes principales fuera del encuadre 9:16 o recortados en los bordes.
  5. CAMERA_MOTION_COLLISION : Intersecciones o atravesamiento de muros/objetos durante movimientos de cámara entre frames.

Uso:
    import validar_camaras as vcam
    rep = vcam.validar_camara_toma(
        scene, cam_obj,
        frames=[1, 12, 24],
        subject_objs=[r_brian["root"]],
        shot_name="E3_cierre",
        strict=True,
    )
"""

from dataclasses import dataclass, field
import math
import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view


class CameraValidationError(RuntimeError):
    """Error lanzado en modo estricto cuando una cámara falla la validación preventiva."""


@dataclass
class CameraValidationReport:
    shot_name: str
    camera_name: str
    frames_checked: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0

    def summary(self) -> str:
        status = "OK" if self.ok else "FAIL"
        lines = [
            f"[CAM-CHECK:{status}] Toma '{self.shot_name}' (Cam '{self.camera_name}', frames={self.frames_checked}): "
            f"{len(self.errors)} errores, {len(self.warnings)} advertencias"
        ]
        for e in self.errors:
            lines.append(f"  ERROR   [{e['code']}] f={e['frame']}: {e['message']}")
        for w in self.warnings:
            lines.append(f"  WARNING [{w['code']}] f={w['frame']}: {w['message']}")
        return "\n".join(lines)


def _collect_hierarchy(root_objs):
    """Devuelve el conjunto de nombres de todos los objetos en las jerarquías de los sujetos."""
    if not root_objs:
        return set()
    roots = set()
    for o in root_objs:
        if isinstance(o, dict) and "root" in o:
            o = o["root"]
        if isinstance(o, str):
            o = bpy.data.objects.get(o)
        if o is not None:
            roots.add(o)

    names = set()
    for obj in bpy.data.objects:
        cur = obj
        while cur is not None:
            if cur in roots:
                names.add(obj.name)
                break
            cur = cur.parent
    return names


def _is_texture_plane(obj) -> bool:
    """Identifica planos con textura de imagen (grafitis, rótulos, imágenes de referencia)."""
    if obj.type != "MESH" or obj.data is None:
        return False
    nm = obj.name
    if nm.startswith(("Graf", "Rot", "Sign", "RefImg")) or nm.endswith("_sgn"):
        return True
    has_img = False
    for mat in obj.data.materials:
        if mat and mat.use_nodes and mat.node_tree:
            for nd in mat.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image is not None:
                    has_img = True
                    break
        if has_img:
            break
    if not has_img:
        return False
    # Plano delgado (pocas caras o una dimensión casi cero)
    dims = obj.dimensions
    min_dim = min(dims.x, dims.y, dims.z)
    return len(obj.data.polygons) <= 8 or min_dim < 0.08


def _is_solid_blocker(obj) -> bool:
    """Filtra mallas sólidas cerradas relevantes (edificios, bardas, vehículos, mobiliario)."""
    if obj.type != "MESH" or obj.data is None:
        return False
    if obj.hide_render or obj.hide_viewport:
        return False
    if len(obj.data.polygons) < 4:
        return False
    nm = obj.name
    # Ignorar suelo plano global, líneas de asfalto, baches y papel picado muy delgado
    if nm.startswith(("suelo_base", "road_", "ln_", "cw_", "cw2_", "Bache_", "Grieta_", "Papel", "cable_")):
        return False
    dims = obj.dimensions
    # Un sólido volumétrico tiene grosor real en los 3 ejes
    return dims.x >= 0.12 and dims.y >= 0.12 and dims.z >= 0.25


def _world_bbox(obj):
    """Retorna (min_vec, max_vec) del bounding box en coordenadas de mundo."""
    corners = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
    xs = [v.x for v in corners]
    ys = [v.y for v in corners]
    zs = [v.z for v in corners]
    return mathutils.Vector((min(xs), min(ys), min(zs))), mathutils.Vector((max(xs), max(ys), max(zs)))


def _point_inside_mesh(obj, world_pt: mathutils.Vector, margin: float = 0.0) -> bool:
    """
    Comprueba si world_pt está dentro de una malla cerrada (cajas/trapezoides/prismas/edificios)
    usando AABB rápida + paridad de raycast multi-dirección en espacio local del objeto.
    """
    bmin, bmax = _world_bbox(obj)
    if (
        world_pt.x < bmin.x - margin or world_pt.x > bmax.x + margin or
        world_pt.y < bmin.y - margin or world_pt.y > bmax.y + margin or
        world_pt.z < bmin.z - margin or world_pt.z > bmax.z + margin
    ):
        return False

    try:
        inv = obj.matrix_world.inverted()
    except ValueError:
        return False
    local_pt = inv @ world_pt

    # Paridad de intersecciones en 3 ejes distintos para evitar degeneraciones en aristas
    dirs = (
        mathutils.Vector((1.0, 0.137, 0.071)).normalized(),
        mathutils.Vector((-0.093, 1.0, 0.119)).normalized(),
        mathutils.Vector((0.083, -0.111, 1.0)).normalized(),
    )
    inside_votes = 0
    for d in dirs:
        hits = 0
        origin = local_pt
        for _ in range(16):
            ok, loc, _norm, _idx = obj.ray_cast(origin, d)
            if not ok:
                break
            hits += 1
            origin = loc + d * 1e-4
        if hits % 2 == 1:
            inside_votes += 1
    return inside_votes >= 2


def _subject_key_points(root_obj):
    """Calcula puntos clave en mundo (pies, centro, cabeza y 8 esquinas AABB) de un personaje y sus hijos."""
    pts = []
    min_v = mathutils.Vector((1e9, 1e9, 1e9))
    max_v = mathutils.Vector((-1e9, -1e9, -1e9))
    found = False

    def _visit(o):
        nonlocal found
        if o.type == "MESH" and not o.hide_render and o.data and len(o.data.vertices) > 0:
            found = True
            for c in o.bound_box:
                w = o.matrix_world @ mathutils.Vector(c)
                min_v.x = min(min_v.x, w.x); max_v.x = max(max_v.x, w.x)
                min_v.y = min(min_v.y, w.y); max_v.y = max(max_v.y, w.y)
                min_v.z = min(min_v.z, w.z); max_v.z = max(max_v.z, w.z)
        for ch in o.children:
            _visit(ch)

    _visit(root_obj)
    if not found:
        w = root_obj.matrix_world.translation.copy()
        return {"center": w, "head": w + mathutils.Vector((0, 0, 1.45)), "feet": w, "corners": [w]}

    cx = 0.5 * (min_v.x + max_v.x)
    cy = 0.5 * (min_v.y + max_v.y)
    h = max(0.2, max_v.z - min_v.z)
    center = mathutils.Vector((cx, cy, min_v.z + h * 0.55))
    head = mathutils.Vector((cx, cy, min_v.z + h * 0.82))
    feet = mathutils.Vector((cx, cy, min_v.z + 0.08))
    corners = [
        mathutils.Vector((x, y, z))
        for x in (min_v.x, max_v.x)
        for y in (min_v.y, max_v.y)
        for z in (min_v.z, max_v.z)
    ]
    return {"center": center, "head": head, "feet": feet, "corners": corners}


def _camera_frustum_rays(scene, cam_obj, nx=5, ny=7):
    """Genera una rejilla (nx x ny) de direcciones unitarias en mundo cubriendo el frustum real de la cámara."""
    frame_local = cam_obj.data.view_frame(scene=scene)
    # Orden en Blender: [top-right, bottom-right, bottom-left, top-left]
    tr, br, bl, tl = [cam_obj.matrix_world @ v for v in frame_local]
    cam_pos = cam_obj.matrix_world.translation.copy()
    rays = []
    for iy in range(ny):
        v = (iy + 0.5) / ny
        left_p = bl.lerp(tl, v)
        right_p = br.lerp(tr, v)
        for ix in range(nx):
            u = (ix + 0.5) / nx
            p = left_p.lerp(right_p, u)
            rays.append((p - cam_pos).normalized())
    return cam_pos, rays


def validar_camara_toma(
    scene,
    cam_obj,
    frames=None,
    subject_objs=None,
    shot_name: str = "Toma",
    min_tex_dist: float = 1.65,
    min_clear_dist: float = 1.50,
    max_obstruct_ratio: float = 0.55,
    strict: bool = True,
    narrative_exceptions: list[str] | None = None,
) -> CameraValidationReport:
    """
    Ejecuta la validación preventiva completa sobre `cam_obj` en todos los `frames` indicados.
    Soporta excepciones narrativas EXPLÍCITAS y auditables (`narrative_exceptions`):
      - 'POV_FIRST_PERSON'      : cámara en primera persona (no exige mostrar al dueño del POV).
      - 'DETAIL_CROP_OK'        : plano detalle de ojos/manos/objetos (recorte de cabeza permitido).
      - 'INTERIOR_ENCLOSURE_OK' : cámara dentro de refrigerador/mochila/auto o detrás de puerta/ventana.
      - 'DREAM_SURREAL_OK'      : distorsión surrealista controlada en sueño/pesadilla.
      - 'CLOSE_EFFECT_OK'       : plano de efecto visual intencional cercano.
    Si `strict=True` y existe al menos un error crítico no exceptuado, lanza `CameraValidationError`.
    """
    exc_set = set(narrative_exceptions or [])
    if exc_set:
        try:
            import universos_temporales as ut
            ut.registrar_excepcion_narrativa("CAM_EXC", f"Excepciones explícitas {sorted(exc_set)}", toma=shot_name)
        except Exception:
            pass
    if frames is None:
        frames = [scene.frame_current]
    frames = sorted(set(int(f) for f in frames))

    subj_roots = []
    for s in (subject_objs or []):
        if isinstance(s, dict) and "root" in s:
            s = s["root"]
        if isinstance(s, str):
            s = bpy.data.objects.get(s)
        if s is not None:
            subj_roots.append(s)

    subj_names = _collect_hierarchy(subj_roots)
    solid_objs = [o for o in bpy.data.objects if _is_solid_blocker(o) and o.name not in subj_names]
    tex_planes = [o for o in bpy.data.objects if _is_texture_plane(o) and not o.hide_render and o.name not in subj_names]

    report = CameraValidationReport(
        shot_name=shot_name,
        camera_name=cam_obj.name,
        frames_checked=frames,
    )

    prev_frame = scene.frame_current
    prev_cam_pos = None

    try:
        for f in frames:
            scene.frame_set(f)
            depsgraph = bpy.context.evaluated_depsgraph_get()
            cam_pos = cam_obj.matrix_world.translation.copy()
            cam_fwd = (cam_obj.matrix_world.to_quaternion() @ mathutils.Vector((0.0, 0.0, -1.0))).normalized()
            clip_start = max(0.05, float(cam_obj.data.clip_start))

            # --- 1. CÁMARA DENTRO DE EDIFICIO / OBJETO SÓLIDO ---
            if "INTERIOR_ENCLOSURE_OK" not in exc_set:
                for obj in solid_objs:
                    if _point_inside_mesh(obj, cam_pos):
                        report.errors.append({
                            "code": "CAMERA_INSIDE_SOLID",
                            "frame": f,
                            "object": obj.name,
                            "message": f"Cámara en {tuple(round(c, 2) for c in cam_pos)} está DENTRO del sólido '{obj.name}'.",
                        })
                        break

            # --- 2. INTERSECCIÓN DURANTE MOVIMIENTO DE CÁMARA ---
            if prev_cam_pos is not None:
                delta = cam_pos - prev_cam_pos
                dist_move = delta.length
                if dist_move > 0.02:
                    hit, hit_loc, _hn, _hi, hit_obj, _hm = scene.ray_cast(
                        depsgraph, prev_cam_pos, delta.normalized(), distance=dist_move
                    )
                    if hit and hit_obj and hit_obj.name not in subj_names:
                        report.errors.append({
                            "code": "CAMERA_MOTION_COLLISION",
                            "frame": f,
                            "object": hit_obj.name,
                            "message": (
                                f"Movimiento de cámara atravesó '{hit_obj.name}' en "
                                f"{tuple(round(c, 2) for c in hit_loc)} (desplazamiento {dist_move:.2f} m)."
                            ),
                        })
            prev_cam_pos = cam_pos.copy()

            # --- 3. PLANOS DE TEXTURAS DEMASIADO CERCANOS / REVERSO EN ENCUADRE ---
            for tp in tex_planes:
                center = tp.matrix_world.translation
                to_tp = center - cam_pos
                dist_tp = to_tp.length
                # Checar también la distancia perpendicular al plano por si es un plano grande
                uv = world_to_camera_view(scene, cam_obj, center)
                in_front = uv.z > 0.0
                if not in_front:
                    continue
                # Proyectar las 4 esquinas del plano de textura para ver si intersecta el cuadro
                corners_uv = [world_to_camera_view(scene, cam_obj, tp.matrix_world @ mathutils.Vector(c)) for c in tp.bound_box]
                xs = [c.x for c in corners_uv if c.z > 0]
                ys = [c.y for c in corners_uv if c.z > 0]
                if not xs or not ys:
                    continue
                ov_x = max(0.0, min(1.0, max(xs)) - max(0.0, min(xs)))
                ov_y = max(0.0, min(1.0, max(ys)) - max(0.0, min(ys)))
                coverage = ov_x * ov_y
                if coverage > 0.02 and dist_tp < min_tex_dist:
                    report.errors.append({
                        "code": "TEXTURE_PLANE_TOO_CLOSE",
                        "frame": f,
                        "object": tp.name,
                        "message": (
                            f"Plano con textura '{tp.name}' demasiado cerca de cámara "
                            f"(dist={dist_tp:.2f} m < {min_tex_dist:.2f} m, cobertura={coverage*100:.0f}%)."
                        ),
                    })
                elif coverage > 0.45 and dist_tp < 3.5:
                    report.errors.append({
                        "code": "TEXTURE_PLANE_DOMINATES_FRAME",
                        "frame": f,
                        "object": tp.name,
                        "message": (
                            f"Plano con textura '{tp.name}' ocupa {coverage*100:.0f}% del encuadre a {dist_tp:.2f} m."
                        ),
                    })

            # --- 4. SUPERFICIES QUE OBSTRUYEN EL ENCUADRE (RAYCAST DE FRUSTUM) ---
            # Distancia de prueba: hasta el sujeto más cercano (menos un margen) o min_clear_dist
            subj_dists = []
            subj_pts_map = {}
            for s in subj_roots:
                pts = _subject_key_points(s)
                subj_pts_map[s.name] = pts
                subj_dists.append((pts["head"] - cam_pos).length)
            check_dist = min(min_clear_dist, min(subj_dists) - 0.35) if subj_dists else min_clear_dist
            check_dist = max(clip_start + 0.10, check_dist)

            _, rays = _camera_frustum_rays(scene, cam_obj, nx=5, ny=7)
            blocked = 0
            blockers = {}
            for rdir in rays:
                hit, hit_loc, _hn, _hi, hit_obj, _hm = scene.ray_cast(
                    depsgraph, cam_pos + rdir * 0.01, rdir, distance=check_dist
                )
                if hit and hit_obj and hit_obj.name not in subj_names:
                    blocked += 1
                    blockers[hit_obj.name] = blockers.get(hit_obj.name, 0) + 1

            ratio = blocked / max(1, len(rays))
            if ratio >= max_obstruct_ratio and ("INTERIOR_ENCLOSURE_OK" not in exc_set) and ("CLOSE_EFFECT_OK" not in exc_set):
                top_blk = sorted(blockers.items(), key=lambda kv: -kv[1])[:3]
                report.errors.append({
                    "code": "VIEW_OBSTRUCTED",
                    "frame": f,
                    "object": top_blk[0][0] if top_blk else "unknown",
                    "message": (
                        f"Encuadre obstruido al {ratio*100:.0f}% dentro de {check_dist:.2f} m "
                        f"por: {', '.join(f'{k} ({v} rayos)' for k, v in top_blk)}."
                    ),
                })

            # --- 5. PERSONAJES FUERA DE ENCUADRE O BLOQUEADOS EN LÍNEA DE VISIÓN ---
            for s in subj_roots:
                if "POV_FIRST_PERSON" in exc_set:
                    continue
                pts = subj_pts_map[s.name]
                head_pt = pts["head"]
                center_pt = pts["center"]
                uv_head = world_to_camera_view(scene, cam_obj, head_pt)
                uv_center = world_to_camera_view(scene, cam_obj, center_pt)

                # ¿Está detrás de la cámara o fuera de los límites [0, 1]?
                head_in = (uv_head.z > clip_start) and (0.02 <= uv_head.x <= 0.98) and (0.05 <= uv_head.y <= 0.96)
                center_in = (uv_center.z > clip_start) and (0.0 <= uv_center.x <= 1.0) and (0.0 <= uv_center.y <= 1.0)
                if not head_in and not center_in:
                    if "DETAIL_CROP_OK" not in exc_set:
                        report.errors.append({
                            "code": "SUBJECT_OUT_OF_FRAME",
                            "frame": f,
                            "object": s.name,
                            "message": (
                                f"Personaje '{s.name}' FUERA DEL ENCUADRE "
                                f"(cabeza uv=({uv_head.x:.2f}, {uv_head.y:.2f}, z={uv_head.z:.2f}))."
                            ),
                        })
                elif not head_in:
                    if "DETAIL_CROP_OK" not in exc_set:
                        report.errors.append({
                            "code": "SUBJECT_HEAD_CLIPPED",
                            "frame": f,
                            "object": s.name,
                            "message": (
                                f"Cabeza de '{s.name}' recortada fuera del encuadre "
                                f"(uv=({uv_head.x:.2f}, {uv_head.y:.2f}, z={uv_head.z:.2f}))."
                            ),
                        })
                else:
                    # Comprobar zona segura vertical 9:16 (>250px arriba -> y<0.87; >400px abajo -> y>0.21)
                    if uv_head.y > 0.89 or uv_head.y < 0.20:
                        report.warnings.append({
                            "code": "SUBJECT_SAFE_MARGIN",
                            "frame": f,
                            "object": s.name,
                            "message": (
                                f"Cabeza de '{s.name}' cerca de zona de subtítulos/UI "
                                f"(uv_y={uv_head.y:.2f}, ideal 0.22–0.86)."
                            ),
                        })

                # Línea de visión directa desde la cámara hasta la cabeza del personaje
                to_head = head_pt - cam_pos
                d_head = to_head.length
                if d_head > clip_start + 0.05:
                    hit, hit_loc, _hn, _hi, hit_obj, _hm = scene.ray_cast(
                        depsgraph, cam_pos + to_head.normalized() * 0.02, to_head.normalized(), distance=max(0.05, d_head - 0.18)
                    )
                    if hit and hit_obj and hit_obj.name not in subj_names:
                        dist_blk = (hit_loc - cam_pos).length
                        report.errors.append({
                            "code": "SUBJECT_LINE_OF_SIGHT_BLOCKED",
                            "frame": f,
                            "object": hit_obj.name,
                            "message": (
                                f"Línea de visión hacia '{s.name}' (dist={d_head:.2f} m) bloqueada por "
                                f"'{hit_obj.name}' a {dist_blk:.2f} m de la cámara."
                            ),
                        })
    finally:
        scene.frame_set(prev_frame)

    print(report.summary())
    if strict and not report.ok:
        raise CameraValidationError(report.summary())
    return report
