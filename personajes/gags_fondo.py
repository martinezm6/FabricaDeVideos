"""
Sistema de Chistes de Fondo y Continuidad Comica Persistente (`gags_fondo.py`) v4.0.
Registra 13 acontecimientos secundarios que ocurren en segundo plano mientras hablan los
protagonistas (activables y desactivables manualmente para nunca contradecir el guion).
"""

import math
import bpy
import bmesh

GAGS_CATALOGO = {
    "GAG_01_ESTACIONANDO": {
        "id": "GAG_01_ESTACIONANDO", "nombre": "Vecino que nunca termina de estacionarse",
        "ubicacion": "Av. Principal frente a #208", "participantes": ["Inc_conductor_01"],
        "estado_inicial": "maniobra_intento_1", "estado_actual": "maniobra_intento_1",
        "frecuencia": "alta", "evolucion": "Cada episodio termina ligeramente mas chueco.",
        "intensidad": 0.45, "duracion_s": 8.0, "activo": False,
    },
    "GAG_02_ALARMA_AUTO": {
        "id": "GAG_02_ALARMA_AUTO", "nombre": "Automovil con alarma intermitente eterna",
        "ubicacion": "Av. Principal #216", "participantes": [],
        "estado_inicial": "parpadeando", "estado_actual": "parpadeando",
        "frecuencia": "media", "evolucion": "Nadie sale nunca a apagarla.",
        "intensidad": 0.35, "duracion_s": 6.0, "activo": False,
    },
    "GAG_03_PERRO_REPARTIDOR": {
        "id": "GAG_03_PERRO_REPARTIDOR", "nombre": "Perro comunitario persiguiendo al mismo repartidor",
        "ubicacion": "Cruce Av. Principal y Madero", "participantes": ["ElSolovino", "Inc_conductor_02"],
        "estado_inicial": "persecucion_1", "estado_actual": "persecucion_1",
        "frecuencia": "media", "evolucion": "El repartidor cambia de ruta pero Solovino siempre lo espera.",
        "intensidad": 0.60, "duracion_s": 5.0, "activo": False,
    },
    "GAG_04_PINTOR_PARED": {
        "id": "GAG_04_PINTOR_PARED", "nombre": "Trabajador que nunca termina de pintar una pared",
        "ubicacion": "Esquina Calle Zapata", "participantes": ["Inc_trabajador_01"],
        "estado_inicial": "brochazo_eterno", "estado_actual": "brochazo_eterno",
        "frecuencia": "baja", "evolucion": "La pared cambia de color pero nunca pasa del 40%.",
        "intensidad": 0.30, "duracion_s": 10.0, "activo": False,
    },
    "GAG_05_BACHE_CRECIENTE": {
        "id": "GAG_05_BACHE_CRECIENTE", "nombre": "Bache que crece entre episodios pese a ser inaugurado",
        "ubicacion": "Av. Principal frente a #210", "participantes": ["LicTrujillo"],
        "estado_inicial": "nivel_1_circulo_gis", "estado_actual": "nivel_1_circulo_gis",
        "frecuencia": "alta", "evolucion": "Crece 15% por episodio en CONTINUIDAD_TOTAL; aparecen mas lonas.",
        "intensidad": 0.70, "duracion_s": 999.0, "activo": False,
    },
    "GAG_06_OBRA_ABANDONADA": {
        "id": "GAG_06_OBRA_ABANDONADA", "nombre": "Obra publica abandonada con 4 conos y 1 pala",
        "ubicacion": "Calle Hidalgo", "participantes": [],
        "estado_inicial": "sin_trabajadores", "estado_actual": "sin_trabajadores",
        "frecuencia": "media", "evolucion": "Le crecen hierbas alrededor a los conos.",
        "intensidad": 0.25, "duracion_s": 999.0, "activo": False,
    },
    "GAG_07_LOCAL_CAMBIANTE": {
        "id": "GAG_07_LOCAL_CAMBIANTE", "nombre": "Local que cambia de giro en cada episodio",
        "ubicacion": "Av. Principal #218", "participantes": [],
        "estado_inicial": "Taqueria Express", "estado_actual": "Taqueria Express",
        "frecuencia": "media", "evolucion": "Taqueria -> Estetica -> Cibercafe -> Venta de Fundas -> Birria.",
        "intensidad": 0.35, "duracion_s": 999.0, "activo": False,
    },
    "GAG_08_ANUNCIO_POLITICO": {
        "id": "GAG_08_ANUNCIO_POLITICO", "nombre": "Anuncio del Lic. Trujillo que se deteriora",
        "ubicacion": "Barda Madero", "participantes": ["LicTrujillo"],
        "estado_inicial": "nuevo", "estado_actual": "nuevo",
        "frecuencia": "alta", "evolucion": "Le pintan bigotes, se despega una esquina y se cae.",
        "intensidad": 0.30, "duracion_s": 999.0, "activo": False,
    },
    "GAG_09_DONA_CUBETAS": {
        "id": "GAG_09_DONA_CUBETAS", "nombre": "Dona Cubetas apartando cada vez mas lugares",
        "ubicacion": "Av. Principal #209", "participantes": ["DonaCubetas"],
        "estado_inicial": "3_cubetas", "estado_actual": "3_cubetas",
        "frecuencia": "alta", "evolucion": "Agrega una cubeta o silla rota nueva por episodio.",
        "intensidad": 0.55, "duracion_s": 999.0, "activo": False,
    },
    "GAG_10_ANTENA_MOVIL": {
        "id": "GAG_10_ANTENA_MOVIL", "nombre": "Antena de azotea que cambia de angulo cada toma",
        "ubicacion": "Azotea #205", "participantes": [],
        "estado_inicial": "norte", "estado_actual": "norte",
        "frecuencia": "baja", "evolucion": "Gira buscando senal en cada corte.",
        "intensidad": 0.20, "duracion_s": 999.0, "activo": False,
    },
    "GAG_11_VECINO_BARRIENDO": {
        "id": "GAG_11_VECINO_BARRIENDO", "nombre": "Vecino barriendo la misma hoja de ida y vuelta",
        "ubicacion": "Banqueta Madero", "participantes": ["Inc_vecino_01"],
        "estado_inicial": "barriendo", "estado_actual": "barriendo",
        "frecuencia": "alta", "evolucion": "Mueve la basura hacia la banqueta del vecino y viceversa.",
        "intensidad": 0.35, "duracion_s": 12.0, "activo": False,
    },
    "GAG_12_MECANICO_ETERNO": {
        "id": "GAG_12_MECANICO_ETERNO", "nombre": "Senor intentando reparar el mismo auto toda la temporada",
        "ubicacion": "Calle 16 de Septiembre", "participantes": ["Inc_trabajador_02"],
        "estado_inicial": "cofre_abierto", "estado_actual": "cofre_abierto",
        "frecuencia": "media", "evolucion": "Cada episodio el auto tiene menos piezas y mas humo.",
        "intensidad": 0.40, "duracion_s": 999.0, "activo": False,
    },
    "GAG_13_BICI_DESVALIJADA": {
        "id": "GAG_13_BICI_DESVALIJADA", "nombre": "Bicicleta encadenada que pierde piezas gradualmente",
        "ubicacion": "Poste frente a La Guadalupana", "participantes": [],
        "estado_inicial": "completa", "estado_actual": "sin_asiento",
        "frecuencia": "media", "evolucion": "Asiento -> llanta delantera -> manubrio -> solo cadena.",
        "intensidad": 0.25, "duracion_s": 999.0, "activo": False,
    },
}


def activar_gag(gag_id: str, activo: bool = True):
    if gag_id not in GAGS_CATALOGO:
        raise ValueError(f"Gag desconocido: {gag_id}")
    GAGS_CATALOGO[gag_id]["activo"] = bool(activo)
    return GAGS_CATALOGO[gag_id]


def spawn_gag_visual(gag_id: str, loc=(0.0, 0.0, 0.0), nivel: int = 1, parent=None):
    """Instancia la geometria de soporte del gag en la colonia (cubetas, obra abandonada, bache pintado, alarma)."""
    if gag_id not in GAGS_CATALOGO:
        raise ValueError(f"Gag desconocido: {gag_id}")
    GAGS_CATALOGO[gag_id]["activo"] = True
    root = bpy.data.objects.new(f"Gag_{gag_id}", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent

    def _m(nm, col, em=0.0):
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = col
        if em > 0 and "Emission Strength" in b.inputs:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = em
        return m

    if gag_id == "GAG_09_DONA_CUBETAS":
        m_c = _m("GAG_Cub", (0.94, 0.44, 0.08, 1.0))
        for i in range(2 + max(1, nivel)):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.17, radius2=0.22, depth=0.36)
            me = bpy.data.meshes.new(f"gag_cub_{i}"); bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"gag_cub_{i}", me); bpy.context.collection.objects.link(ob)
            ob.location = (i * 0.95, 0.0, 0.18); ob.data.materials.append(m_c); ob.parent = root
    elif gag_id == "GAG_05_BACHE_CRECIENTE":
        sc = 1.0 + (nivel - 1) * 0.15
        for nm, r, h, z, m in (
            ("gis", 1.15 * sc, 0.02, 0.015, _m("GAG_Gis", (0.96, 0.96, 0.94, 1.0), em=0.1)),
            ("hole", 0.88 * sc, 0.03, 0.022, _m("GAG_Hole", (0.05, 0.05, 0.06, 1.0))),
        ):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=h)
            me = bpy.data.meshes.new(f"gag_bache_{nm}"); bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"gag_bache_{nm}", me); bpy.context.collection.objects.link(ob)
            ob.location = (0, 0, z); ob.data.materials.append(m); ob.parent = root
    elif gag_id == "GAG_06_OBRA_ABANDONADA":
        m_con = _m("GAG_Cono", (0.96, 0.40, 0.06, 1.0))
        for cx, cy in ((-0.9, -0.7), (0.9, -0.7), (-0.9, 0.7), (0.9, 0.7)):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.20, radius2=0.05, depth=0.55)
            me = bpy.data.meshes.new(f"gag_ob_{cx}"); bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(f"gag_ob_{cx}", me); bpy.context.collection.objects.link(ob)
            ob.location = (cx, cy, 0.28); ob.data.materials.append(m_con); ob.parent = root
    return root


def animar_estacionamiento_eterno(veh: dict, frame: int, fps: int = 30, base_loc=(0, 0, 0), base_yaw=0.0):
    """Mueve un vehiculo adelante/atras chueco sin lograr estacionarse jamas (GAG_01)."""
    t = (frame - 1) / float(fps)
    dx = math.sin(t * 1.4) * 1.15
    dy = math.sin(t * 0.7) * 0.22
    dyaw = math.sin(t * 1.4) * 0.14
    veh["root"].location = (base_loc[0] + dx, base_loc[1] + dy, base_loc[2])
    veh["root"].rotation_euler = (0.0, 0.0, base_yaw + dyaw)
    veh["root"].keyframe_insert("location", frame=frame)
    veh["root"].keyframe_insert("rotation_euler", frame=frame)
