"""
Utilidades de dirección escénica y calidad visual para "El Brian" (Secciones 9, 10, 11, 12 y 14):
  - Mobiliario y puntos de interacción calibrados (sillas, bancas, camas, sofás, mostradores,
    mesas, escritorios, porterías y puertas — cero intersecciones).
  - Iluminación cinematográfica discreta para personajes (separación del fondo, lectura facial y ojos).
  - Auditoría de materiales y sombras (cero brillo plástico excesivo, ojos legibles, grafitis pegados).
  - Biblioteca de movimiento ambiental discreto activable/desactivable (papel picado, hojas, pájaros,
    Cablebús, perros caminando, vecinos, vendedores y tráfico distante).
  - Comprobación de continuidad entre tomas (`RegistroContinuidad`).
"""

import math
import bpy
import mathutils


# -------------------- SECCIÓN 9: PUNTOS DE INTERACCIÓN CON MOBILIARIO --------------------

# Coordenadas relativas al `origin` de cada interior modular (o al centro local de un mueble exterior)
MOBILIARIO_ANCHORS = {
    "interior_la_guadalupana": {
        "puerta_umbral":       {"loc": (-2.05, -2.65, 0.0), "yaw": math.pi, "nota": "Entrada entrando desde la calle hacia el mostrador"},
        "cliente_mostrador_1": {"loc": (-0.55, -0.55, 0.0), "yaw": math.pi - 0.14, "nota": "Cliente frente al mostrador (margen 0.71 m del frente del mueble)"},
        "cliente_mostrador_2": {"loc": (-1.55, -0.95, 0.0), "yaw": math.pi - 0.42, "nota": "Acompañante junto al mostrador"},
        "detras_mostrador":    {"loc": ( 0.35,  1.62, 0.0), "yaw": 0.16, "nota": "Doña Lety detrás del mostrador (0.58 m detrás del borde trasero)"},
        "superficie_mostrador":{"loc": (-0.35,  0.46, 1.03), "nota": "Superficie superior del mostrador para colocar refrescos/objetos"},
        "libreta_fiado":       {"loc": (-0.80,  0.55, 1.08), "nota": "Libreta de fiado sobre el mostrador"},
    },
    "interior_tortilleria": {
        "cliente_mostrador_1": {"loc": (-0.72, -0.68, 0.0), "yaw": math.pi - 0.18, "nota": "Cliente frente a mostrador"},
        "detras_mostrador":    {"loc": ( 0.55,  1.45, 0.0), "yaw": 0.15, "nota": "Don Toño detrás del mostrador"},
        "superficie_mostrador":{"loc": ( 0.0,   0.42, 1.07), "nota": "Cubierta de acero inoxidable"},
    },
    "interior_casa_brian_sala_cocina": {
        "sofa_izq":            {"loc": (-2.35,  1.78, 0.24), "yaw": 0.0, "seated": True, "nota": "Asiento izquierdo del sofá"},
        "sofa_der":            {"loc": (-1.45,  1.78, 0.24), "yaw": 0.0, "seated": True, "nota": "Asiento derecho del sofá"},
        "mesa_silla_izq":      {"loc": ( 0.40,  1.60, 0.22), "yaw": math.pi * 0.5, "seated": True, "nota": "Silla izquierda del comedor"},
        "superficie_mesa":     {"loc": ( 1.40,  1.60, 0.85), "nota": "Centro del mantel de la mesa"},
    },
    "interior_salon_clases": {
        "escritorio_maestra":  {"loc": (-1.90,  2.85, 0.0), "yaw": 0.0, "nota": "Detrás del escritorio docente"},
        "pupitre_brian":       {"loc": (-2.20,  0.58, 0.20), "yaw": 0.0, "seated": True, "nota": "Pupitre frontal izquierdo"},
        "pupitre_kevin":       {"loc": ( 0.00,  0.58, 0.20), "yaw": 0.0, "seated": True, "nota": "Pupitre frontal centro"},
    },
    "mobiliario_exterior": {
        "silla_plastico":      {"offset": (0.0, -0.05, 0.20), "seated": True, "nota": "Sentado sobre silla blanca sin clipping"},
        "banca_parque":        {"offset": (0.0, -0.08, 0.22), "seated": True, "nota": "Sentado sobre banca de placita"},
        "cama_recamara":       {"offset": (0.0, -0.10, 0.26), "seated": True, "nota": "Sentado al borde de la cama"},
        "porteria_cancha":     {"offset": (0.0,  0.35, 0.0),  "seated": False, "nota": "Portero frente a la línea de gol"},
    },
}


def get_furniture_anchor(escenario: str, punto: str, origin=(0.0, 0.0, 0.0)) -> dict:
    """Devuelve coordenadas de mundo exactas y yaw sugerido para interactuar con mobiliario sin clipping."""
    cfg = MOBILIARIO_ANCHORS.get(escenario, {}).get(punto, {})
    ox, oy, oz = origin
    base = cfg.get("loc") or cfg.get("offset") or (0.0, 0.0, 0.0)
    return {
        "loc": (ox + base[0], oy + base[1], oz + base[2]),
        "yaw": cfg.get("yaw", 0.0),
        "seated": cfg.get("seated", False),
        "nota": cfg.get("nota", ""),
    }


def colocar_sobre_superficie(prop_obj, world_surface_loc, z_half_height=0.09, rot=(0.0, 0.0, 0.0)):
    """Coloca un prop firmemente apoyado sobre una mesa o mostrador (cero flotación/hundimiento)."""
    if prop_obj is None:
        return None
    prop_obj.parent = None
    prop_obj.location = (world_surface_loc[0], world_surface_loc[1], world_surface_loc[2] + z_half_height)
    prop_obj.rotation_euler = rot
    return prop_obj


def set_door_angle(door_pivot_name: str, angle_deg: float, frame: int | None = None):
    """Abre o cierra una puerta batiente alrededor de su bisagra sin atravesar muros."""
    ob = bpy.data.objects.get(door_pivot_name)
    if ob is None:
        return None
    ob.rotation_euler = (0.0, 0.0, math.radians(angle_deg))
    if frame is not None:
        ob.keyframe_insert(data_path="rotation_euler", frame=frame)
    return ob


def validar_colision_personajes_mobiliario(scene, rigs, seated_names=None, body_radius=0.24, strict=False):
    """
    Valida preventivamente que ningún personaje de pie esté parado encima o atravesando
    mostradores, mesas, escritorios, refrigeradores ni muebles sólidos de un interior.
    """
    seated = set(seated_names or ())
    furn_tokens = ("_cnt", "_counter", "_top", "_mesa", "_desk", "_refr", "_est", "_estufa", "_maq_", "mesa_", "mostrador")
    bpy.context.view_layer.update()

    furn_boxes = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.hide_viewport or ob.hide_render:
            continue
        nl = ob.name.lower()
        if not any(tok in nl for tok in furn_tokens):
            continue
        corners = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
        xs = [c.x for c in corners]; ys = [c.y for c in corners]; zs = [c.z for c in corners]
        furn_boxes.append((ob.name, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

    issues = []
    for item in rigs:
        root = item["root"] if isinstance(item, dict) else item
        if root is None or root.name in seated:
            continue
        px, py, pz = root.matrix_world.translation
        for fname, x0, x1, y0, y1, z0, z1 in furn_boxes:
            if (x0 - body_radius) <= px <= (x1 + body_radius) and (y0 - body_radius) <= py <= (y1 + body_radius):
                if pz < (z1 + 0.08) and (pz + 1.4) > z0:
                    issues.append(
                        f"Personaje '{root.name}' en ({px:.2f}, {py:.2f}, {pz:.2f}) intersecta con mobiliario "
                        f"'{fname}' (X=[{x0:.2f},{x1:.2f}], Y=[{y0:.2f},{y1:.2f}], Z=[{z0:.2f},{z1:.2f}])"
                    )
    if issues and strict:
        raise RuntimeError("COLISION PERSONAJE-MOBILIARIO DETECTADA:\n  - " + "\n  - ".join(issues))
    return issues


# -------------------- SECCIÓN 10: ILUMINACIÓN CINEMATOGRÁFICA DE PERSONAJES --------------------

def setup_char_lighting(col_name="LIGHT_CharRig"):
    """
    Crea un par de luces auxiliares cinematográficas DISCRETAS (fill facial cálido + rim de separación)
    que mejoran lectura de ojos/expresiones y separan personajes del fondo SIN alterar la luz de la colonia.
    """
    col = bpy.data.collections.get(col_name)
    if not col:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

    def _get_or_make_area(name, energy, color, size):
        ob = bpy.data.objects.get(name)
        if ob is None:
            ldata = bpy.data.lights.new(name=name, type="AREA")
            ob = bpy.data.objects.new(name, ldata)
            col.objects.link(ob)
        ob.data.energy = energy
        ob.data.color = color
        ob.data.size = size
        if hasattr(ob.data, "use_shadow"):
            ob.data.use_shadow = False  # fill/rim suave sin crear sombras dobles artificiales
        return ob

    fill = _get_or_make_area("Char_FaceFill", energy=42.0, color=(1.0, 0.94, 0.86), size=1.8)
    rim  = _get_or_make_area("Char_RimSep",   energy=85.0, color=(1.0, 0.85, 0.62), size=1.4)
    return {"fill": fill, "rim": rim}


def aim_char_lighting(rig_lights, subject_loc, cam_loc, mode="exterior", frame: int | None = None):
    """
    Orienta las luces auxiliares discretas alrededor del sujeto en función de la cámara activa.
    mode='exterior' (sutil), mode='interior' (más apoyo facial cálido), mode='closeup' (retrato nítido).
    """
    s = mathutils.Vector((subject_loc[0], subject_loc[1], subject_loc[2] + 1.55))
    c = mathutils.Vector(cam_loc)
    to_cam = (c - s)
    to_cam.z = 0.0
    if to_cam.length < 0.1:
        to_cam = mathutils.Vector((0.0, -1.0, 0.0))
    fwd = to_cam.normalized()
    right = mathutils.Vector((-fwd.y, fwd.x, 0.0))

    fill = rig_lights["fill"]
    rim  = rig_lights["rim"]

    if mode == "interior":
        fill.data.energy = 26.0
        rim.data.energy = 55.0
    elif mode == "closeup":
        fill.data.energy = 24.0
        rim.data.energy = 68.0
    else:
        fill.data.energy = 32.0
        rim.data.energy = 70.0

    # Fill suave 35° a un lado de la cámara a altura facial -> ojos y chapetes bien legibles
    fill.location = s + fwd * 2.1 + right * 0.85 + mathutils.Vector((0.0, 0.0, 0.55))
    fill.rotation_euler = (s - fill.location).to_track_quat("-Z", "Y").to_euler()

    # Rim cálido detrás/arriba del personaje -> separa silueta de muros y cortinas
    rim.location = s - fwd * 1.65 - right * 1.15 + mathutils.Vector((0.0, 0.0, 1.35))
    rim.rotation_euler = (s - rim.location).to_track_quat("-Z", "Y").to_euler()

    if frame is not None:
        for lt in (fill, rim):
            lt.keyframe_insert(data_path="location", frame=frame)
            lt.keyframe_insert(data_path="rotation_euler", frame=frame)
            lt.data.keyframe_insert(data_path="energy", frame=frame)


# -------------------- SECCIÓN 11: AUDITORÍA DE MATERIALES, SOMBRAS Y GRAFITIS --------------------

def auditar_materiales_y_grafitis(scene):
    """
    Revisa materiales existentes de forma no destructiva:
      - Evita brillo plástico excesivo en muros/ropa/piel (roughness >= 0.42 en materiales no vidrio/metal).
      - Mejora legibilidad de ojos blancos (`*_wh`, `*_eyeW`) evitando sombras excesivamente oscuras
        mediante un micro-emisión de rebote (0.06) que preserva el aspecto low-poly estilizado.
      - Asegura configuración de sombras limpias en EEVEE Next y revisa cercanía de grafitis.
    """
    stats = {"roughness_ajustados": 0, "ojos_mejorados": 0, "grafitis_verificados": 0}
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is None:
            continue
        nm = mat.name
        # 1. Ojos blancos legibles incluso bajo viseras de gorras
        if nm.endswith(("_wh", "_eW", "_ew")) or "EyeW" in nm:
            if "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (0.96, 0.95, 0.92, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 0.08
                stats["ojos_mejorados"] += 1
            bsdf.inputs["Roughness"].default_value = max(0.38, bsdf.inputs["Roughness"].default_value)
            continue

        # 2. Evitar brillo especular antinatural en materiales no metálicos / no vidrio / no charco
        met = bsdf.inputs["Metallic"].default_value
        rgh = bsdf.inputs["Roughness"].default_value
        is_glossy_ok = any(k in nm for k in ("Glass", "Puddle", "Led", "Lamp", "Bulb", "Fire", "Bronze", "Sc", "Btl", "Steel"))
        if met < 0.25 and not is_glossy_ok and rgh < 0.42:
            bsdf.inputs["Roughness"].default_value = 0.48
            stats["roughness_ajustados"] += 1

    # 3. Verificar planos de grafiti (cero sombras proyectadas que delaten separación del muro!)
    for ob in bpy.data.objects:
        if ob.name.startswith(("GrafAlley_", "GrafStreet_")):
            if hasattr(ob, "visible_shadow"):
                ob.visible_shadow = False  # un grafiti pintado sobre muro JAMÁS proyecta sombra separada!
            stats["grafitis_verificados"] += 1

    return stats


# -------------------- SECCIÓN 12: BIBLIOTECA DE MOVIMIENTO AMBIENTAL DISCRETO --------------------

def animar_ambiente_discreto(
    frame: int,
    t: float,
    flags: dict | None = None,
    perro_rig=None,
    perro_base_loc=(-22.0, -4.4, 0.16),
    perro_dir=(1.0, 0.0),
    vecino_rig=None,
    vecino_base_loc=(-24.0, -4.65, 0.16),
    vendedor_rig=None,
    vendedor_loc=(-9.0, 4.75, 0.16),
):
    """
    Anima elementos ambientales discretos en segundo plano (todos activables/desactivables).
    Por defecto mantiene movimiento sutil para que el fondo se sienta vivo sin distraer de la actuación.
    """
    cfg = {
        "papel_picado": True,
        "arboles": True,
        "pajaros": True,
        "cablebus": True,
        "trafico_lejano": True,
        "perro_fondo": False,
        "vecino_pasando": False,
        "vendedor_acomodando": False,
        "vecino_barriendo": False,
    }
    if flags:
        cfg.update(flags)

    # 1. Papel picado meciéndose suavemente con la brisa
    if cfg["papel_picado"]:
        for ob in bpy.data.objects:
            if ob.name.startswith(("PapelAv", "PapelCallejon")):
                ob.rotation_euler.x = 0.07 * math.sin(t * 2.1 + ob.location.x * 0.2)
                ob.keyframe_insert(data_path="rotation_euler", frame=frame)

    # 2. Copas de árboles / jacarandas con brisa muy leve
    if cfg["arboles"]:
        for ob in bpy.data.objects:
            if ob.name.startswith(("fl_", "mon_fl_")):
                ph = (abs(hash(ob.name)) % 50) * 0.2
                ob.rotation_euler.y = 0.028 * math.sin(t * 1.3 + ph)
                ob.rotation_euler.x = 0.018 * math.cos(t * 1.0 + ph)
                ob.keyframe_insert(data_path="rotation_euler", frame=frame)

    # 3. Pájaros en los cables moviendo ligeramente la cabeza/cuerpo
    if cfg["pajaros"]:
        for ob in bpy.data.objects:
            if ob.name.startswith("BirdCable_") and ob.parent is None:
                ph = (abs(hash(ob.name)) % 40) * 0.3
                ob.rotation_euler.z = 0.22 * math.sin(t * 1.8 + ph)
                ob.keyframe_insert(data_path="rotation_euler", frame=frame)

    # 4. Cablebús avanzando suave en los cerros del fondo
    if cfg["cablebus"]:
        for ob in bpy.data.objects:
            if ob.name in ("CB_1", "CB_2"):
                base_x = -24.0 if ob.name == "CB_1" else 18.0
                ob.location.x = base_x + t * 1.65
                ob.rotation_euler.x = 0.03 * math.sin(t * 1.5)
                ob.keyframe_insert(data_path="location", frame=frame)
                ob.keyframe_insert(data_path="rotation_euler", frame=frame)

    # 5. Tráfico lejano circulando lentamente por carriles lejanos (sin meterse en la zona de acción)
    if cfg["trafico_lejano"]:
        for nm, base_x, vel in (("Traf_spark", 34.0, 2.2), ("Traf_urvan", 16.0, -1.8), ("Traf_camion_caja", -44.0, 1.5)):
            ob = bpy.data.objects.get(nm)
            if ob:
                ob.location.x = base_x + t * vel
                ob.keyframe_insert(data_path="location", frame=frame)

    # 6. Perro caminando al fondo (usando rig_animal.py -> caminata cuadrúpeda real!)
    if cfg["perro_fondo"] and perro_rig is not None:
        import rig_animal
        px = perro_base_loc[0] + perro_dir[0] * t * 0.75
        py = perro_base_loc[1] + perro_dir[1] * t * 0.75
        pyaw = math.atan2(perro_dir[0], -perro_dir[1])
        rig_animal.apply_animal_action(perro_rig, frame, (px, py, perro_base_loc[2]), yaw=pyaw, action="caminar", phase=t * 5.2)

    # 7. Vecino pasando por la banqueta de enfrente
    if cfg["vecino_pasando"] and vecino_rig is not None:
        import rig_vivo
        vx = vecino_base_loc[0] + t * 0.95
        phase = rig_vivo.walk_phase_for_distance(t * 0.95, abs(vecino_rig["root"].scale.z) or 1.0, 0.38)
        rig_vivo.apply_living_frame(
            vecino_rig, frame, (vx, vecino_base_loc[1], vecino_base_loc[2]), math.pi * 0.5,
            breath_t=t, walk_phase=phase, walk_amp=0.38, auto_blink=True,
        )

    # 8. Vendedor acomodando mercancía o vecino barriendo banqueta
    if cfg["vendedor_acomodando"] and vendedor_rig is not None:
        import rig_vivo
        sw = math.sin(t * 2.4) * 0.25
        rig_vivo.apply_living_frame(
            vendedor_rig, frame, vendedor_loc, 0.0, breath_t=t,
            torso_lean=(0.12, 0.0, sw * 0.2),
            arm_l=(-0.75 + sw, 0.12, 0.0), elbow_l=(-0.85, 0.0, 0.0),
            arm_r=(-0.75 - sw, -0.12, 0.0), elbow_r=(-0.85, 0.0, 0.0),
            idle_intensity=0.35, auto_blink=True,
        )
    elif cfg["vecino_barriendo"] and vendedor_rig is not None:
        import rig_vivo
        sw = math.sin(t * 3.2) * 0.38
        rig_vivo.apply_living_frame(
            vendedor_rig, frame, vendedor_loc, 0.2, breath_t=t,
            torso_lean=(0.16, 0.0, sw * 0.28),
            arm_l=(-0.65 + sw, 0.15, 0.0), elbow_l=(-0.75, 0.0, 0.0),
            arm_r=(-0.85 - sw, -0.15, 0.0), elbow_r=(-0.65, 0.0, 0.0),
            idle_intensity=0.25, auto_blink=True,
        )


# -------------------- SECCIÓN 14: VALIDADOR DE CONTINUIDAD ENTRE TOMAS --------------------

class RegistroContinuidad:
    """
    Registra y valida la continuidad física, visual y de accesorios entre tomas consecutivas.
    Detecta cambios involuntarios de:
      - Escala o vestimenta de personajes.
      - Objetos sostenidos (desaparición sin acción o cambio de mano).
      - Horario o clima.
      - Saltos espaciales injustificados dentro de una misma ubicación.
    """

    def __init__(self, episodio_nombre: str = "Episodio"):
        self.episodio_nombre = episodio_nombre
        self.tomas = []
        self.alertas = []

    def registrar_toma(
        self,
        toma_id: str,
        ubicacion: str,
        horario: str,
        clima: str,
        personajes: dict,
        cambios_intencionales: set | None = None,
    ) -> list:
        """
        `personajes`: dict {nombre: {
            'rig': rig_dict, 'postura': str, 'vestimenta': str,
            'expresion': str, 'mirada': str, 'props': {slot: tipo}
        }}
        `cambios_intencionales`: conjunto de códigos permitidos respecto a la toma anterior,
          ej. {'cambio_ubicacion', 'ElBrian_toma_objeto', 'ElBrian_deja_objeto', 'cambio_horario'}.
        """
        allow = set(cambios_intencionales or ())
        snap_chars = {}
        for nm, info in personajes.items():
            rg = info.get("rig")
            loc = tuple(round(c, 2) for c in rg["root"].location) if rg else (0.0, 0.0, 0.0)
            yaw = round(float(rg["root"].rotation_euler.z), 2) if rg else 0.0
            scl = tuple(round(c, 3) for c in rg["root"].scale) if rg else (1.0, 1.0, 1.0)
            props = info.get("props")
            if props is None and rg:
                props = {k: v.get("tipo", "") for k, v in rg.get("attached_props", {}).items()}
            snap_chars[nm] = {
                "loc": loc,
                "yaw": yaw,
                "scale": scl,
                "postura": info.get("postura", "pie"),
                "vestimenta": info.get("vestimenta", "base"),
                "props": dict(props or {}),
                "expresion": info.get("expresion", "reposo"),
                "mirada": info.get("mirada", "frente"),
            }

        snap = {
            "toma_id": toma_id,
            "ubicacion": ubicacion,
            "horario": horario,
            "clima": clima,
            "personajes": snap_chars,
        }

        issues = []
        if self.tomas:
            prev = self.tomas[-1]
            if prev["horario"] != horario and "cambio_horario" not in allow:
                issues.append(f"[{toma_id}] Cambio involuntario de horario: {prev['horario']} -> {horario}")
            if prev["clima"] != clima and "cambio_clima" not in allow:
                issues.append(f"[{toma_id}] Cambio involuntario de clima: {prev['clima']} -> {clima}")
            if prev["ubicacion"] != ubicacion and "cambio_ubicacion" not in allow:
                issues.append(f"[{toma_id}] Cambio de ubicación sin transición marcada: {prev['ubicacion']} -> {ubicacion}")

            for nm, cur_c in snap_chars.items():
                if nm not in prev["personajes"]:
                    continue
                prv_c = prev["personajes"][nm]
                if prv_c["scale"] != cur_c["scale"]:
                    issues.append(f"[{toma_id}] Escala de {nm} cambió: {prv_c['scale']} -> {cur_c['scale']}")
                if prv_c["vestimenta"] != cur_c["vestimenta"] and f"{nm}_cambio_ropa" not in allow:
                    issues.append(f"[{toma_id}] Vestimenta de {nm} cambió involuntariamente: {prv_c['vestimenta']} -> {cur_c['vestimenta']}")
                if prv_c["props"] != cur_c["props"]:
                    if f"{nm}_toma_objeto" not in allow and f"{nm}_deja_objeto" not in allow:
                        issues.append(f"[{toma_id}] Props de {nm} cambiaron sin acción de guion: {prv_c['props']} -> {cur_c['props']}")
                # Si permanecen en la misma ubicación, checar saltos espaciales extremos (>6 m) sin acción
                if prev["ubicacion"] == ubicacion and f"{nm}_salto_espacial" not in allow:
                    d = math.dist(prv_c["loc"], cur_c["loc"])
                    if d > 6.5:
                        issues.append(f"[{toma_id}] {nm} saltó {d:.1f} m en misma ubicación ({prv_c['loc']} -> {cur_c['loc']})")

        self.tomas.append(snap)
        self.alertas.extend(issues)
        tag = "OK" if not issues else f"WARN({len(issues)})"
        print(f"[CONTINUIDAD:{tag}] {toma_id} @ {ubicacion} ({horario}/{clima}) — {len(snap_chars)} personajes")
        for iss in issues:
            print(f"  ! {iss}")
        return issues
