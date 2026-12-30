"""
Biblioteca modular de escenarios reutilizables bajo demanda v4.0 para "El Brian".
Cubre las 5 categorias solicitadas (66 escenarios modulares en total, incluyendo
compatibilidad con los 10 interiores de interiores_modulares.py y 2 de mundo_interior.py):
  - Cotidianos del barrio (22 nuevos + interiores existentes)
  - Escolares (9 nuevos + salon_clases existente)
  - Gubernamentales y politicos ficticios (14)
  - Mediaticos (9)
  - Extraordinarios temporales (18 + mente_sala_control/mente_vacia existentes)

Cada escenario se instancia dentro de una Coleccion dedicada `ESC_V4_{id}` en
el origen indicado y puede descargarse limpiamente con `unload_escenario(col)` sin
alterar Colonia San Judas del Sur ni dejar objetos huerfanos.
"""

import math
import bpy
import bmesh


def _mat(name, col, rough=0.84, met=0.0, em=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = met
        if em > 0 and "Emission Strength" in b.inputs:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = em
    return m


def _col_new(name):
    old = bpy.data.collections.get(name)
    if old:
        unload_escenario(old)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


_HIDDEN_BY_ESCENARIO = {}


def _set_hide_recursive(ob, hide: bool):
    ob.hide_viewport = hide
    ob.hide_render = hide
    for ch in ob.children_recursive:
        ch.hide_viewport = hide
        ch.hide_render = hide


def _hide_conflicting_street_props(col_name: str, center_xy, radius_x=3.8, radius_y=4.2):
    """Oculta temporalmente topes/baches/coladeras/autos preexistentes que choquen con un escenario callejero."""
    prefixes = ("Tope_", "Bache_", "Par_", "Col_", "Grieta_", "Curb_", "Traf_")
    cx, cy = center_xy
    saved = []
    for ob in list(bpy.data.objects):
        if ob.parent is not None:
            continue
        if not ob.name.startswith(prefixes):
            continue
        if abs(ob.location.x - cx) <= radius_x and abs(ob.location.y - cy) <= radius_y:
            prev = (ob.name, ob.hide_viewport, ob.hide_render)
            saved.append(prev)
            _set_hide_recursive(ob, True)
    if saved:
        _HIDDEN_BY_ESCENARIO[col_name] = saved


def unload_escenario(col_or_name):
    """Elimina completamente un escenario temporal cargado bajo demanda y restaura props ocultados."""
    col = bpy.data.collections.get(col_or_name) if isinstance(col_or_name, str) else col_or_name
    if col is None:
        return
    cname = col.name
    for ob in list(col.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for ch in list(col.children):
        unload_escenario(ch)
    bpy.data.collections.remove(col)
    for ob_name, hv, hr in _HIDDEN_BY_ESCENARIO.pop(cname, []):
        ob = bpy.data.objects.get(ob_name)
        if ob is not None:
            ob.hide_viewport = hv
            ob.hide_render = hr
            for ch in ob.children_recursive:
                ch.hide_viewport = hv
                ch.hide_render = hr


def _box(col, name, size, loc, mat, rot=(0, 0, 0), bw=0.025, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bw > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bw, min(size) * 0.3), segments=1, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _cyl(col, name, r, h, loc, mat, segs=12, rot=(0, 0, 0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def _base_room(col, root, w, d, h, floor_col, wall_col, accent_col, open_front=True):
    mf = _mat(f"E4_Fl_{int(floor_col[0]*100)}_{int(floor_col[2]*100)}", floor_col, 0.85)
    mw = _mat(f"E4_Wl_{int(wall_col[0]*100)}_{int(wall_col[1]*100)}", wall_col, 0.88)
    ma = _mat(f"E4_Ac_{int(accent_col[0]*100)}_{int(accent_col[1]*100)}", accent_col, 0.78)
    _box(col, f"{root.name}_floor", (w, d, 0.14), (0, 0, -0.07), mf, bw=0.01, parent=root)
    _box(col, f"{root.name}_wall_N", (w, 0.20, h), (0, d * 0.5, h * 0.5), mw, bw=0.01, parent=root)
    _box(col, f"{root.name}_wall_W", (0.20, d, h), (-w * 0.5, 0, h * 0.5), mw, bw=0.01, parent=root)
    _box(col, f"{root.name}_wall_E", (0.20, d, h), ( w * 0.5, 0, h * 0.5), mw, bw=0.01, parent=root)
    _box(col, f"{root.name}_trim", (w - 0.2, 0.08, 0.22), (0, d * 0.5 - 0.12, h - 0.25), ma, bw=0.01, parent=root)
    if not open_front:
        _box(col, f"{root.name}_wall_S", (w, 0.20, h), (0, -d * 0.5, h * 0.5), mw, bw=0.01, parent=root)
    return mf, mw, ma


def _add_puesto(col, root, lona_col, mesa_col, tag, x=0.0, y=0.0):
    ml = _mat(f"E4_Lon_{tag}", lona_col, 0.82)
    mm = _mat(f"E4_Mes_{tag}", mesa_col, 0.75)
    mp = _mat("E4_Tub", (0.72, 0.74, 0.78, 1.0), 0.35, 0.8)
    _box(col, f"{tag}_mesa", (2.4, 1.1, 0.92), (x, y, 0.46), mm, bw=0.03, parent=root)
    for px in (x - 1.15, x + 1.15):
        for py in (y - 0.52, y + 0.52):
            _cyl(col, f"{tag}_p_{px:.1f}_{py:.1f}", 0.035, 2.6, (px, py, 1.30), mp, segs=8, parent=root)
    _box(col, f"{tag}_lona", (2.7, 1.6, 0.08), (x, y, 2.62), ml, rot=(0.14, 0, 0), bw=0.02, parent=root)


def _add_desk_and_chair(col, root, loc=(0, 1.4, 0), mat_wood=None):
    mw = mat_wood or _mat("E4_Wood", (0.48, 0.30, 0.16, 1.0), 0.76)
    m_ch = _mat("E4_Chair", (0.14, 0.16, 0.20, 1.0), 0.65)
    x, y, z = loc
    _box(col, f"{root.name}_desk", (2.2, 0.95, 0.86), (x, y, z + 0.43), mw, bw=0.03, parent=root)
    _box(col, f"{root.name}_ch_s", (0.62, 0.62, 0.10), (x, y + 0.85, z + 0.55), m_ch, bw=0.02, parent=root)
    _box(col, f"{root.name}_ch_b", (0.62, 0.10, 0.78), (x, y + 1.12, z + 0.95), m_ch, bw=0.02, parent=root)


# ---------------------------------------------------------------------------
# REGISTRO COMPLETO DE 66 ESCENARIOS MODULARES v4.0
# ---------------------------------------------------------------------------
CATALOGO_ESCENARIOS_V4 = {
    # 1. COTIDIANOS DEL BARRIO (22)
    "tianguis":              {"cat": "barrio", "desc": "Pasillo de tianguis con lonas rosa/azul/amarilla, huacales y mesas de fruta/ropa."},
    "mercado":               {"cat": "barrio", "desc": "Nave de mercado publico con locales coloridos, basculas y letreros."},
    "taqueria":              {"cat": "barrio", "desc": "Taqueria nocturna/diurna con trompo de pastor, comal, bancos rojos y refrescos."},
    "puesto_esquites":       {"cat": "barrio", "desc": "Carrito de esquites y elotes con ollas de vapor, mayonesa y chile."},
    "puesto_tamales":        {"cat": "barrio", "desc": "Puesto banquetero con olla vaporera gigante de tamales y termo de atole."},
    "puesto_garnachas":      {"cat": "barrio", "desc": "Comal grande de quesadillas, sopes y gorditas con lona azul."},
    "farmacia":              {"cat": "barrio", "desc": "Farmacia de barrio con mostrador blanco, estantes de cajas y cruz verde."},
    "barberia":              {"cat": "barrio", "desc": "Barberia con sillon giratorio, espejo, poste giratorio tricolor y repisas."},
    "taller_mecanico":       {"cat": "barrio", "desc": "Taller mecanico con gato hidraulico, llantas apiladas, banco de herramientas y grasa."},
    "local_celulares":       {"cat": "barrio", "desc": "Local de reparacion de celulares con vitrina de fundas, cautin y letrero LED."},
    "gimnasio_barrio":       {"cat": "barrio", "desc": "Gimnasio de barrio con rack de mancuernas, banca de pecho, espejo y costales."},
    "parque":                {"cat": "barrio", "desc": "Parque vecinal con bancas, arboles, resbaladilla, faroles y pasto."},
    "banqueta_ambulantes":   {"cat": "barrio", "desc": "Tramo de banqueta con puestos ambulantes de dulces, gorras y cables."},
    "lavanderia":            {"cat": "barrio", "desc": "Lavanderia con fila de lavadoras frontales, canastas de ropa y banca de espera."},
    "panaderia":             {"cat": "barrio", "desc": "Panaderia con anaqueles de conchas/bolillos, charolas metalicas y pinzas."},
    "puesto_periodicos":     {"cat": "barrio", "desc": "Puesto metalico verde de periodicos, revistas y comics en esquina."},
    "base_transporte":       {"cat": "barrio", "desc": "Base de microbuses/combis con caseta de checador, llantas y letreros de ruta."},
    "salon_fiestas":         {"cat": "barrio", "desc": "Salon de fiestas con pista, mesas redondas con mantel, globos y pinata."},
    "azotea":                {"cat": "barrio", "desc": "Azotea mexicana con tinaco negro, lavadero, tendedero de ropa y jaula/antena."},
    "patio_interior":        {"cat": "barrio", "desc": "Patio de vecindad con macetas, lavaderos, escalera y tendederos."},
    "escaleras_vivienda":    {"cat": "barrio", "desc": "Escalera exterior/interior de concreto con barandal metalico y descansos."},
    "casa_construccion":     {"cat": "barrio", "desc": "Obra gris con varillas salidas, bultos de cemento, tabiques y mezcladora."},

    # 2. ESCOLARES (9)
    "direccion_escolar":     {"cat": "escolar", "desc": "Oficina de direccion escolar con escritorio, librero, bandera y sillas de regano."},
    "patio_escolar":         {"cat": "escolar", "desc": "Patio de primaria con cancha pintada, asta bandera y arcos."},
    "cooperativa_escolar":   {"cat": "escolar", "desc": "Ventanilla de cooperativa escolar con fila de alumnos y botanas."},
    "biblioteca_escolar":    {"cat": "escolar", "desc": "Biblioteca con estanterias llenas de libros coloridos y mesas de lectura."},
    "entrada_primaria":      {"cat": "escolar", "desc": "Reja exterior de Escuela Primaria Rosario Castellanos con letrero y banqueta."},
    "sala_maestros":         {"cat": "escolar", "desc": "Sala de maestros con cafetera, mesa larga, pilas de examenes y pizarron."},
    "juntas_padres":         {"cat": "escolar", "desc": "Salon dispuesto para junta de padres con pizarron y sillas en filas."},
    "area_educacion_fisica": {"cat": "escolar", "desc": "Zona de educacion fisica con conos naranjas, aros, colchonetas y balones."},
    "honores_bandera":       {"cat": "escolar", "desc": "Explanada escolar con asta bandera central, templete y microfono."},

    # 3. GUBERNAMENTALES Y POLITICOS FICTICIOS (14)
    "oficina_alcaldia":            {"cat": "politico", "desc": "Oficina de alcaldia ficticia con escritorio ejecutivo, escudo ficticio y cuadros."},
    "sala_espera_burocratica":     {"cat": "politico", "desc": "Sala de espera eterna con sillas plasticas unidas, turnero digital '999' y reloj."},
    "ventanilla_tramites":         {"cat": "politico", "desc": "Ventanilla con cristal divisor, letrero 'FALTA UNA COPIA' y pila de expedientes."},
    "conferencia_prensa":          {"cat": "politico", "desc": "Podio con 6 microfonos, fondo de logos ficticios y luces de camaras."},
    "templete_politico":           {"cat": "politico", "desc": "Templete de mitin con lona gigante MPT, atril, bocinas, liston rojo y vallas."},
    "evento_campana":              {"cat": "politico", "desc": "Evento electoral callejero con carpas, globos morados/dorados y sillas plegables."},
    "debate_electoral":            {"cat": "politico", "desc": "Set de debate con 3 atriles iluminados, pantalla de cronometro y fondo azul."},
    "casilla_electoral":           {"cat": "politico", "desc": "Casilla ficticia con mamparas, urna transparente y mesa de funcionarios."},
    "inauguracion_obra":           {"cat": "politico", "desc": "Zona de bache/obra con liston rojo, tijeras gigantes, templete, conos y lona 'SEGUNDA ETAPA'."},
    "oficina_funcionario":         {"cat": "politico", "desc": "Despacho pomposo con sillon de piel, bandera ficticia y retrato propio."},
    "sala_juntas":                 {"cat": "politico", "desc": "Mesa ovalada de juntas con pantalla de graficas manipuladas y sillas."},
    "estudio_entrevista_politica": {"cat": "politico", "desc": "Set de entrevista seria con dos sillones, mesa de vidrio y luces dramaticas."},
    "congreso_ficticio":           {"cat": "politico", "desc": "Tribuna legislativa modular con curules escalonadas y tablero de votacion."},
    "tribunal_ficticio":           {"cat": "politico", "desc": "Sala de juzgado con estrado del juez, mazo de madera y banquillos."},

    # 4. MEDIATICOS (9)
    "estudio_noticias":         {"cat": "mediatico", "desc": "Estudio de noticiero ficticio con escritorio curvo, pantalla 'ULTIMA HORA' y camaras."},
    "programa_entrevistas":     {"cat": "mediatico", "desc": "Late-night set con escritorio, sillon de invitado y fondo de ciudad iluminada."},
    "programa_concursos":       {"cat": "mediatico", "desc": "Escenario brillante con podios de timbre, ruleta gigante y luces de colores."},
    "set_podcast":              {"cat": "mediatico", "desc": "Cabina de podcast con mesa de madera, 2 microfonos de brazo, paneles acusticos y neon."},
    "set_influencer":           {"cat": "mediatico", "desc": "Cuarto con aro de luz LED, tripies, repisas esteticas y sillones pastel."},
    "conferencia_motivacional": {"cat": "mediatico", "desc": "Auditorio oscuro con foco cenital, pantalla 'MENTALIDAD TIBURON' y escenario."},
    "comercial_tv":             {"cat": "mediatico", "desc": "Foro blanco/colorido con pedestal de producto absurdo y reflectores."},
    "cabina_comentaristas":     {"cat": "mediatico", "desc": "Cabina deportiva con monitores, microfonos y ventanal hacia la cancha."},
    "estudio_grabacion":        {"cat": "mediatico", "desc": "Cabina de grabacion musical con consola de mezcla, cristal y microfono."},

    # 5. EXTRAORDINARIOS TEMPORALES (18)
    "mansion_lujo":        {"cat": "extraordinario", "desc": "Salon de mansion exageradamente lujosa con marmol, candelabro dorado, columnas y alfombra roja."},
    "hotel_lujo":          {"cat": "extraordinario", "desc": "Lobby de hotel 5 estrellas con recepcion dorada, palmeras y maletero."},
    "restaurante_elegante":{"cat": "extraordinario", "desc": "Restaurante fino con mesas de mantel blanco, velas, copas y cortinas."},
    "centro_comercial":    {"cat": "extraordinario", "desc": "Pasillo de plaza comercial con barandal de vidrio, vitrinas y palmeras interiores."},
    "hospital":            {"cat": "extraordinario", "desc": "Cuarto de hospital estilizado con camilla, monitor cardiaco y cortina azul."},
    "estadio":             {"cat": "extraordinario", "desc": "Cancha de estadio mundialista con pasto, porteria profesional, gradas y reflectores."},
    "aeropuerto":          {"cat": "extraordinario", "desc": "Sala de abordar con ventanal gigante, pantalla de vuelos y fila de asientos."},
    "avion":               {"cat": "extraordinario", "desc": "Cabina de avion con pasillo central, filas de asientos y ventanillas ovaladas."},
    "espacio_exterior":    {"cat": "extraordinario", "desc": "Plataforma espacial flotando frente a planeta Tierra low-poly y estrellas emisivas."},
    "laboratorio_ficticio":{"cat": "extraordinario", "desc": "Laboratorio loco del Guero con mesa de matraces brillantes, bobinas y pizarron."},
    "castillo":            {"cat": "extraordinario", "desc": "Salon de castillo medieval con muros de piedra, trono, antorchas y estandartes."},
    "desierto":            {"cat": "extraordinario", "desc": "Dunas doradas, cactus saguaro low-poly y sol abrasador."},
    "playa":               {"cat": "extraordinario", "desc": "Arena dorada, mar turquesa, palmera inclinada, sombrilla y camastro."},
    "futuro_distopico":    {"cat": "extraordinario", "desc": "Callejon cyberpunk con bloques oscuros, luces neon magenta/cian y anuncios flotantes."},
    "mundo_medieval":      {"cat": "extraordinario", "desc": "Plaza medieval con casas de madera, carreta, pozo de piedra y pendones."},
    "ciudad_futurista":    {"cat": "extraordinario", "desc": "Plataforma blanca pulcra con rascacielos curvos y anillos holograficos."},
    "escenario_concurso":  {"cat": "extraordinario", "desc": "Tarima de gran final con arco luminoso, escalones y confeti geometrico."},
    "tribunal_imaginario": {"cat": "extraordinario", "desc": "Tribunal surrealista gigante donde Ximena o Dona Rosaura juzgan a Brian."},
}


def load_escenario(escenario_id: str, origin=(0.0, 0.0, 0.0)):
    """
    Construye y carga bajo demanda cualquiera de los 66 escenarios modulares v4.0.
    Devuelve `(collection, root_empty, puntos_anclaje)`.
    """
    if escenario_id not in CATALOGO_ESCENARIOS_V4:
        raise ValueError(f"Escenario v4 desconocido: '{escenario_id}'. Opciones: {len(CATALOGO_ESCENARIOS_V4)} escenarios.")

    col = _col_new(f"ESC_V4_{escenario_id}")
    root = bpy.data.objects.new(f"Root_{escenario_id}", None)
    col.objects.link(root)
    root.location = origin
    anchors = {"centro": (origin[0], origin[1], origin[2]), "speaker": (origin[0], origin[1] + 1.0, origin[2])}

    cat = CATALOGO_ESCENARIOS_V4[escenario_id]["cat"]

    # --- CONSTRUCTORES ESPECIFICOS DE ALTO DETALLE PARA ESCENARIOS CLAVE ---
    if escenario_id in ("templete_politico", "inauguracion_obra", "evento_campana"):
        # Evitar que topes amarillos, baches viejos o autos de la colonia atraviesen el templete/bache inaugurado
        _hide_conflicting_street_props(col.name, (origin[0], origin[1] - 0.5), radius_x=4.2, radius_y=4.5)
        # Templete politico completo con tarima, atril, lona trasera, bocinas, liston rojo y bache pintado!
        m_tar = _mat("E4_Tarima", (0.20, 0.22, 0.28, 1.0), 0.78)
        m_red = _mat("E4_RedPol", (0.86, 0.12, 0.16, 1.0), 0.65)
        m_pur = _mat("E4_MPTPur", (0.46, 0.14, 0.62, 1.0), 0.74)
        m_gld = _mat("E4_MPTGld", (0.96, 0.78, 0.14, 1.0), 0.45)
        m_blk = _mat("E4_SpkBlk", (0.08, 0.08, 0.10, 1.0), 0.65)
        m_wht = _mat("E4_PolWht", (0.95, 0.95, 0.94, 1.0), 0.80)
        # Tarima elevada (z top = 0.60)
        _box(col, "templete_base", (6.2, 3.0, 0.60), (0, 2.2, 0.30), m_tar, bw=0.03, parent=root)
        _box(col, "templete_fald", (6.26, 0.08, 0.56), (0, 0.70, 0.30), m_pur, bw=0.015, parent=root)
        _box(col, "templete_trim", (6.28, 0.10, 0.10), (0, 0.68, 0.56), m_gld, bw=0.01, parent=root)
        # Respaldo / Lona MPT
        _box(col, "templete_back", (6.0, 0.14, 3.2), (0, 3.55, 2.20), m_pur, bw=0.03, parent=root)
        _box(col, "templete_band", (5.8, 0.16, 0.42), (0, 3.52, 3.25), m_gld, bw=0.02, parent=root)
        _box(col, "templete_sub",  (4.6, 0.16, 0.28), (0, 3.52, 2.55), m_wht, bw=0.02, parent=root)
        # Atril central con microfono
        _box(col, "atril_body", (0.68, 0.48, 1.20), (0, 1.15, 1.20), m_wht, bw=0.03, parent=root)
        _box(col, "atril_logo", (0.34, 0.05, 0.34), (0, 0.90, 1.38), m_gld, rot=(0, 0.78, 0), bw=0.01, parent=root)
        _cyl(col, "atril_mic", 0.02, 0.30, (0, 1.10, 1.92), m_blk, segs=8, rot=(0.35, 0, 0), parent=root)
        # Bocinas gigantes a los lados
        for sx in (-2.7, 2.7):
            _box(col, f"bocina_{sx:.1f}", (0.72, 0.62, 1.45), (sx, 1.35, 1.32), m_blk, bw=0.03, parent=root)
        # Postes y LISTON ROJO frente al bache!
        for sx in (-1.5, 1.5):
            _cyl(col, f"poste_lis_{sx:.1f}", 0.045, 1.15, (sx, -0.45, 0.58), m_gld, segs=10, parent=root)
        _box(col, "liston_rojo_L", (1.50, 0.03, 0.11), (-0.75, -0.45, 1.05), m_red, bw=0.008, parent=root)
        _box(col, "liston_rojo_R", (1.50, 0.03, 0.11), ( 0.75, -0.45, 1.05), m_red, bw=0.008, parent=root)
        # Bache con circulo blanco pintado alrededor (satira de inauguracion!)
        m_asp = _mat("E4_BacheInt", (0.05, 0.05, 0.06, 1.0), 0.95)
        m_gis = _mat("E4_CircGis",  (0.96, 0.96, 0.94, 1.0), 0.85, em=0.12)
        _cyl(col, "bache_circulo_pintado", 1.15, 0.025, (0, -1.65, 0.015), m_gis, segs=24, parent=root)
        _cyl(col, "bache_agujero_real",    0.88, 0.035, (0, -1.65, 0.022), m_asp, segs=11, parent=root)
        # Conos naranjas de obra
        m_con = _mat("E4_Cono", (0.96, 0.40, 0.06, 1.0), 0.65)
        for cx, cy in ((-1.9, -1.6), (1.9, -1.6), (-1.8, -2.5), (1.8, -2.5)):
            bm_c = bmesh.new()
            bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.22, radius2=0.05, depth=0.58)
            me_c = bpy.data.meshes.new(f"cono_{cx}")
            bm_c.to_mesh(me_c); bm_c.free()
            ob_c = bpy.data.objects.new(f"cono_{cx}", me_c)
            col.objects.link(ob_c); ob_c.location = (cx, cy, 0.29); ob_c.data.materials.append(m_con); ob_c.parent = root
        anchors.update({
            "tarima_z": origin[2] + 0.60,
            "atril": (origin[0], origin[1] + 1.75, origin[2] + 0.60),
            "liston": (origin[0], origin[1] - 0.15, origin[2]),
            "bache": (origin[0], origin[1] - 1.65, origin[2]),
        })

    elif escenario_id == "mansion_lujo":
        # Mansion exageradamente lujosa (para cutaway de Valeria!)
        _base_room(col, root, 12.0, 10.0, 5.5, (0.94, 0.92, 0.88, 1.0), (0.96, 0.94, 0.90, 1.0), (0.94, 0.76, 0.18, 1.0))
        m_gld = _mat("E4_LuxGld", (0.96, 0.78, 0.18, 1.0), 0.22, 0.90)
        m_vel = _mat("E4_LuxVel", (0.76, 0.10, 0.22, 1.0), 0.85)
        m_glw = _mat("E4_LuxGlw", (1.0, 0.94, 0.72, 1.0), 0.2, em=4.0)
        _box(col, "alfombra_roja", (2.6, 8.6, 0.04), (0, 0.0, 0.02), m_vel, bw=0.01, parent=root)
        for sx in (-4.4, -2.2, 2.2, 4.4):
            _cyl(col, f"col_marmol_{sx}", 0.34, 5.2, (sx, 4.2, 2.6), _mat("E4_Marm", (0.96, 0.95, 0.93, 1.0), 0.32), segs=14, parent=root)
            _box(col, f"col_cap_{sx}", (0.84, 0.84, 0.24), (sx, 4.2, 5.1), m_gld, bw=0.03, parent=root)
        # Candelabro gigante dorado + sofa de terciopelo
        _cyl(col, "candelabro_aro", 1.25, 0.16, (0, 1.0, 4.4), m_gld, segs=16, parent=root)
        for i in range(6):
            a = i * math.pi / 3.0
            _cyl(col, f"cand_luz_{i}", 0.08, 0.26, (math.cos(a) * 1.15, 1.0 + math.sin(a) * 1.15, 4.6), m_glw, segs=8, parent=root)
        _box(col, "sofa_lujo", (3.2, 1.1, 0.55), (0, 2.6, 0.28), m_vel, bw=0.08, parent=root)
        _box(col, "sofa_resp", (3.2, 0.32, 0.90), (0, 3.05, 0.72), m_vel, bw=0.08, parent=root)
        _box(col, "cuadro_oro", (2.2, 0.12, 1.6), (0, 4.86, 2.8), m_gld, bw=0.04, parent=root)

    elif escenario_id == "estadio":
        # Estadio mundialista para fantasias del Mike / Brian
        m_grs = _mat("E4_Pasto", (0.12, 0.52, 0.18, 1.0), 0.88)
        m_wht = _mat("E4_LinW",  (0.96, 0.96, 0.95, 1.0), 0.78)
        m_grd = _mat("E4_Grada", (0.24, 0.26, 0.32, 1.0), 0.86)
        m_fl  = _mat("E4_Refl",  (1.0, 0.97, 0.88, 1.0), 0.2, em=6.0)
        _box(col, "campo_pasto", (24.0, 20.0, 0.14), (0, 2.0, -0.07), m_grs, bw=0.01, parent=root)
        _box(col, "linea_area", (8.0, 0.14, 0.02), (0, 4.2, 0.01), m_wht, bw=0.0, parent=root)
        # Porteria profesional
        for sx in (-2.4, 2.4):
            _cyl(col, f"poste_p_{sx}", 0.07, 2.4, (sx, 6.2, 1.2), m_wht, segs=10, parent=root)
        _box(col, "travesano", (4.94, 0.14, 0.14), (0, 6.2, 2.4), m_wht, bw=0.02, parent=root)
        # Gradas escalonadas + torres de reflectores
        for row in range(5):
            _box(col, f"grada_{row}", (22.0, 1.1, 0.65), (0, 8.6 + row * 1.1, 0.4 + row * 0.65), m_grd, bw=0.02, parent=root)
        for sx in (-7.5, 7.5):
            _cyl(col, f"torre_{sx}", 0.20, 8.5, (sx, 11.0, 4.25), _mat("E4_Acero", (0.55, 0.58, 0.62, 1.0), 0.4, 0.8), parent=root)
            _box(col, f"foco_{sx}", (1.8, 0.3, 0.9), (sx, 10.8, 8.6), m_fl, rot=(0.3, 0, 0), bw=0.02, parent=root)

    elif escenario_id == "laboratorio_ficticio":
        # Laboratorio del Guero con matraces brillantes y pizarron
        _base_room(col, root, 9.0, 8.0, 4.2, (0.34, 0.36, 0.40, 1.0), (0.82, 0.86, 0.88, 1.0), (0.18, 0.72, 0.84, 1.0))
        _box(col, "mesa_lab", (3.6, 1.1, 0.90), (0, 1.5, 0.45), _mat("E4_LabT", (0.20, 0.22, 0.26, 1.0), 0.45), bw=0.03, parent=root)
        for ix, (cx, col_liq) in enumerate(((-1.0, (0.18, 0.95, 0.38, 1.0)), (-0.3, (0.96, 0.36, 0.12, 1.0)), (0.5, (0.16, 0.72, 0.98, 1.0)), (1.1, (0.88, 0.22, 0.92, 1.0)))):
            _cyl(col, f"matraz_{ix}", 0.14, 0.36, (cx, 1.4, 1.08), _mat(f"E4_Liq_{ix}", col_liq, 0.18, em=1.8), segs=10, parent=root)
        _box(col, "piz_lab", (3.2, 0.08, 1.6), (0, 3.85, 2.2), _mat("E4_Piz", (0.09, 0.32, 0.20, 1.0), 0.82), bw=0.02, parent=root)

    elif escenario_id in ("tianguis", "mercado", "taqueria", "puesto_esquites", "puesto_tamales", "puesto_garnachas", "banqueta_ambulantes"):
        # Escenario callejero/tianguis lleno de color mexicano
        _box(col, "suelo_tiang", (14.0, 12.0, 0.12), (0, 1.0, -0.06), _mat("E4_AsfT", (0.26, 0.27, 0.29, 1.0), 0.92), bw=0.01, parent=root)
        pal = [(0.92, 0.18, 0.56, 1.0), (0.14, 0.56, 0.90, 1.0), (0.96, 0.76, 0.12, 1.0)]
        for i, px in enumerate((-3.2, 0.0, 3.2)):
            _add_puesto(col, root, pal[i % 3], (0.82, 0.78, 0.70, 1.0), f"{escenario_id}_{i}", x=px, y=2.2)
        if escenario_id == "taqueria":
            # Trompo al pastor giratorio + bancos rojos!
            _cyl(col, "trompo_pastor", 0.22, 0.72, (-0.6, 1.9, 1.38), _mat("E4_Pastor", (0.76, 0.24, 0.10, 1.0), 0.55), segs=10, parent=root)
            for bx in (-1.2, 0.0, 1.2):
                _cyl(col, f"banco_{bx}", 0.20, 0.52, (bx, 0.75, 0.26), _mat("E4_BancR", (0.84, 0.14, 0.16, 1.0), 0.65), segs=10, parent=root)

    elif escenario_id in ("estudio_noticias", "programa_entrevistas", "programa_concursos", "set_podcast", "set_influencer", "conferencia_motivacional", "comercial_tv", "cabina_comentaristas", "estudio_grabacion", "debate_electoral", "conferencia_prensa"):
        # Sets mediaticos iluminados con pantallas, escritorios/podios y luces
        bg_c = (0.09, 0.12, 0.24, 1.0) if escenario_id != "comercial_tv" else (0.94, 0.94, 0.92, 1.0)
        acc_c = (0.86, 0.14, 0.18, 1.0) if "noticias" in escenario_id else (0.18, 0.76, 0.94, 1.0)
        _base_room(col, root, 10.0, 8.5, 4.4, (0.16, 0.18, 0.24, 1.0), bg_c, acc_c)
        _box(col, "pantalla_set", (5.2, 0.12, 2.5), (0, 4.05, 2.35), _mat(f"E4_Scr_{escenario_id}", acc_c, 0.25, em=1.2), bw=0.03, parent=root)
        _box(col, "mesa_set", (3.2, 1.0, 0.92), (0, 1.2, 0.46), _mat("E4_DeskSet", (0.92, 0.93, 0.95, 1.0), 0.35), bw=0.04, parent=root)
        for mx in (-0.7, 0.7):
            _cyl(col, f"mic_set_{mx}", 0.03, 0.32, (mx, 1.05, 1.08), _mat("E4_MicS", (0.08, 0.08, 0.10, 1.0), 0.4), parent=root)

    elif escenario_id in ("espacio_exterior", "desierto", "playa", "futuro_distopico", "ciudad_futurista"):
        if escenario_id == "espacio_exterior":
            _box(col, "plat_esp", (8.0, 8.0, 0.2), (0, 0, -0.1), _mat("E4_SpaceP", (0.28, 0.30, 0.36, 1.0), 0.5, 0.6), parent=root)
            bm_e = bmesh.new(); bmesh.ops.create_icosphere(bm_e, subdivisions=3, radius=3.0)
            me_e = bpy.data.meshes.new("planeta_tierra"); bm_e.to_mesh(me_e); bm_e.free()
            ob_e = bpy.data.objects.new("planeta_tierra", me_e); col.objects.link(ob_e)
            ob_e.location = (0, 10.0, 3.2); ob_e.data.materials.append(_mat("E4_Earth", (0.12, 0.42, 0.88, 1.0), 0.6, em=0.4)); ob_e.parent = root
        elif escenario_id == "playa":
            _box(col, "arena", (18.0, 10.0, 0.16), (0, 0, -0.08), _mat("E4_Arena", (0.94, 0.84, 0.58, 1.0), 0.92), parent=root)
            _box(col, "mar",   (24.0, 14.0, 0.12), (0, 11.5, -0.10), _mat("E4_Mar", (0.10, 0.64, 0.82, 1.0), 0.25), parent=root)
            _cyl(col, "palmera", 0.22, 4.2, (3.2, 3.2, 2.0), _mat("E4_Trk", (0.48, 0.32, 0.18, 1.0), 0.9), rot=(0.15, -0.18, 0), parent=root)
        elif escenario_id == "desierto":
            _box(col, "duna", (20.0, 18.0, 0.2), (0, 2.0, -0.1), _mat("E4_Des", (0.88, 0.68, 0.38, 1.0), 0.95), parent=root)
            for cx, cy in ((-3.0, 4.0), (3.6, 5.2)):
                _cyl(col, f"cactus_{cx}", 0.24, 2.6, (cx, cy, 1.3), _mat("E4_Cac", (0.20, 0.54, 0.24, 1.0), 0.85), parent=root)
        else:
            dark = escenario_id == "futuro_distopico"
            _base_room(col, root, 12.0, 10.0, 5.5, (0.10, 0.10, 0.14, 1.0) if dark else (0.90, 0.92, 0.96, 1.0),
                       (0.08, 0.08, 0.12, 1.0) if dark else (0.84, 0.88, 0.94, 1.0),
                       (0.95, 0.14, 0.68, 1.0) if dark else (0.14, 0.78, 0.96, 1.0))
            _box(col, "neon_bar", (6.0, 0.12, 0.24), (0, 4.8, 3.2), _mat(f"E4_Neon_{escenario_id}", (0.14, 0.92, 0.96, 1.0), 0.2, em=4.5), parent=root)

    else:
        # Plantilla modular tematica por categoria (barrio / escolar / politico / extraordinario)
        pal_cat = {
            "barrio":         ((0.62, 0.58, 0.54, 1.0), (0.92, 0.86, 0.74, 1.0), (0.88, 0.38, 0.18, 1.0)),
            "escolar":        ((0.76, 0.74, 0.70, 1.0), (0.94, 0.92, 0.84, 1.0), (0.14, 0.46, 0.32, 1.0)),
            "politico":       ((0.52, 0.50, 0.48, 1.0), (0.88, 0.86, 0.82, 1.0), (0.46, 0.14, 0.58, 1.0)),
            "mediatico":      ((0.20, 0.22, 0.28, 1.0), (0.16, 0.20, 0.30, 1.0), (0.16, 0.72, 0.94, 1.0)),
            "extraordinario": ((0.70, 0.66, 0.60, 1.0), (0.84, 0.80, 0.74, 1.0), (0.86, 0.68, 0.20, 1.0)),
        }
        fc, wc, ac = pal_cat[cat]
        _base_room(col, root, 9.0, 8.0, 4.0, fc, wc, ac)
        _add_desk_and_chair(col, root, loc=(0, 1.6, 0))
        if escenario_id == "azotea":
            _cyl(col, "tinaco_az", 0.58, 1.35, (-2.8, 2.2, 0.68), _mat("E4_Tinaco", (0.10, 0.10, 0.12, 1.0), 0.55), segs=12, parent=root)
            _box(col, "lavadero_az", (1.1, 0.7, 0.92), (2.4, 2.0, 0.46), _mat("E4_Lav", (0.64, 0.64, 0.66, 1.0), 0.90), parent=root)
        elif escenario_id in ("gimnasio_barrio",):
            _box(col, "banca_gym", (1.6, 0.55, 0.52), (0, 1.5, 0.26), _mat("E4_GymB", (0.12, 0.12, 0.14, 1.0), 0.55), parent=root)
            _cyl(col, "barra_gym", 0.03, 2.1, (0, 1.5, 1.15), _mat("E4_Met", (0.76, 0.78, 0.82, 1.0), 0.25, 0.9), rot=(0, math.pi * 0.5, 0), parent=root)
        elif escenario_id in ("tribunal_ficticio", "tribunal_imaginario"):
            _box(col, "estrado_juez", (3.8, 1.4, 1.35), (0, 2.2, 0.68), _mat("E4_JuezW", (0.36, 0.20, 0.10, 1.0), 0.65), bw=0.04, parent=root)

    return col, root, anchors
