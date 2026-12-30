"""
Genera la fuente única de continuidad canónica oficial de la serie "El Brian":
  universo_canon.json (en la raíz del proyecto)

Resuelve explícitamente el inventario completo de las 94 viviendas de Colonia San Judas del Sur v3:
  - 70 inmuebles en cuadras principales (6 pudientes + 51 medias/mixtas + 13 pobres)
  - 24 viviendas en 2 terrazas de ladera norte (LADERA_N1_01..12 y LADERA_N2_01..12)
  = 94 inmuebles totales con ID permanente, número exterior, pisos, uso, familia y estado de interior.

Separa estrictamente:
  1. oficial
  2. propuestas_pendientes
  3. variantes_temporales
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
PROJ = HERE.parent
MAPA_V3 = HERE / "mapa_colonia_cdmx_v3.json"
OUT_JSON = PROJ / "universo_canon.json"

FAMILIAS_FICTICIAS = [
    "Familia Martínez", "Familia Sánchez", "Familia González", "Familia Torres",
    "Familia Flores", "Familia Rivera", "Familia Castillo", "Familia Vargas",
    "Familia Morales", "Familia Delgado", "Familia Navarro", "Familia Domínguez",
    "Familia Aguilar", "Familia Méndez", "Familia Reyes", "Familia Herrera",
    "Familia Medina", "Familia Castro", "Familia Guzmán", "Familia Muñoz",
    "Familia Rojas", "Familia Contreras", "Familia Salazar", "Familia Peña",
    "Familia Cabrera", "Familia Estrada", "Familia Campos", "Familia Fuentes",
    "Familia Vega", "Familia Ibarra", "Familia Sandoval", "Familia Carrillo",
    "Familia Mejía", "Familia Chávez", "Familia Silva", "Familia Lara",
    "Familia Ortega", "Familia Lozano", "Familia Nava", "Familia Espinoza",
    "Familia Guerrero", "Familia Pacheco", "Familia Solís", "Familia Esquivel",
    "Familia Juárez", "Familia Rangel", "Familia Bautista", "Familia Serrano",
    "Familia Bravo", "Familia Tapia", "Familia Cuevas", "Familia Montes",
    "Familia Cortés", "Familia Durán", "Familia Beltrán", "Familia Gallegos",
    "Familia Maldonado", "Familia Pineda", "Familia Téllez", "Familia Zamora",
    "Familia Barrera", "Familia Esquivel-Cruz", "Familia Orozco", "Familia Villalobos",
    "Familia Arellano", "Familia Trejo", "Familia Valencia", "Familia Peralta",
    "Familia Rosas", "Familia Olvera", "Familia Cisneros", "Familia Becerra",
    "Familia Ávila", "Familia Paredes", "Familia León", "Familia Corona",
    "Familia Tapia-Ruiz", "Familia Zárate", "Familia Alarcón", "Familia Camacho",
]

# Asignación canónica sobre los edificios físicos reales de mapa_colonia_cdmx_v3.json
# Respeta TODAS las relaciones espaciales obligatorias:
#   - Brian (#205) y Kevin (#201) viven muy cerca en Av. Principal lado sur
#   - Doña Lety (#204, La Guadalupana) vive justo frente a Brian
#   - Mike (#206, arriba Estética Karen) vive pegado a La Guadalupana
#   - Valeria (#215) y Santi (#217) son vecinos inmediatos (zona pudiente revuelta)
#   - Chayo (#102), Doña Meche (#106), Abue Lupita (#110) y El Güero (#118) viven en la misma calle (Madero/Zapata)
ASIGNACIONES_CLAVE = {
    "AVS_-14":  ("CASA_AV01_205",     "#205", "residencial", 2, "Familia Ramírez López (Brian, Doña Rosaura, Don Ricardo, Ximena, Tyson)", True),
    "AVS_-37":  ("CASA_AV01_201",     "#201", "residencial", 2, "Familia Hernández (Kevin, sus papás; cerca del taller de Tío Rafa)", True),
    "AVN_-14":  ("COMERCIO_AV01_204", "#204", "mixto",       2, "Doña Lety — Abarrotes 'La Guadalupana' (arriba vivienda + El Micho)", True),
    "AVN_10":   ("COMERCIO_AV01_206", "#206", "mixto",       2, "Familia Cruz (Mike, su mamá en Estética Karen y su hermano cumbiero)", True),
    "AVN_19.5": ("CASA_AV01_215",     "#215", "residencial", 3, "Valeria Ortiz (casa pudiente revuelta + La Princesa)", False),
    "AVN_29":   ("CASA_AV01_217",     "#217", "residencial", 2, "Familia de El Santi (vecino inmediato de Valeria)", False),
    "AVN_39":   ("COMERCIO_AV01_210", "#210", "mixto",       2, "La Yuli (departamento arriba de Tlapalería/Papelería)", False),
    "AVN_47":   ("COMERCIO_AV01_212", "#212", "mixto",       2, "Don Toño — Tortillería 'La Espiga'", True),
    "AVS_10":   ("COMERCIO_AV01_214", "#214", "mixto",       2, "Señora Patricia — Papelería 'El Estudiante'", True),
    "AVS_19.5": ("COMERCIO_AV01_222", "#222", "mixto",       2, "Tío Beto (El Pollero) — vivienda junto a la pollería", False),
    "AVS_-47":  ("COMERCIO_AV01_199", "#199", "mixto",       1, "Tío Rafa — Taller de bicicletas 'El Rayo'", True),
    "ZPS_-46":  ("CASA_ZAP_108",      "#108", "residencial", 1, "Don Chepe (cerca de la vulcanizadora)", False),
    "ZPS_-36":  ("CASA_ZAP_124",      "#124", "residencial", 2, "Maestra Vero (Escuela Primaria Rosario Castellanos)", False),
    "ZPN_-46":  ("CASA_MAD_102",      "#102", "residencial", 2, "Familia Mendoza (La Chayo, sus 4 hermanos mayores y La Manchitas)", False),
    "ZPN_-36":  ("CASA_MAD_106",      "#106", "residencial", 2, "Doña Meche (observadora oficial del chisme de la calle)", False),
    "ZPN_-24":  ("CASA_MAD_110",      "#110", "residencial", 2, "Abue Lupita (casa tradicional con macetas)", False),
    "ZPN_-12":  ("CASA_MAD_118",      "#118", "residencial", 2, "Familia Gómez (El Güero, sus papás norteños y el cotorro)", False),
}


def build_inventory():
    mapa = json.loads(MAPA_V3.read_text(encoding="utf-8"))
    inventario = []
    fam_i = 0

    # 1. Los 70 edificios de las cuadras principales
    for idx, c in enumerate(mapa["casas"]):
        raw_name = c["name"]
        tier = c["tier"]
        if raw_name in ASIGNACIONES_CLAVE:
            cid, num, uso, pisos, hab, has_int = ASIGNACIONES_CLAVE[raw_name]
        else:
            prefix = raw_name.split("_")[0]
            cid = f"EDIF_{prefix}_{idx+1:02d}"
            num = f"#{300 + idx * 2}"
            uso = "mixto" if (raw_name.startswith("AV") and tier == "medio" and idx % 3 == 0) else "residencial"
            pisos = 3 if tier == "pudiente" else (1 if tier == "pobre" else 2)
            hab = FAMILIAS_FICTICIAS[fam_i % len(FAMILIAS_FICTICIAS)]
            fam_i += 1
            has_int = False
        inventario.append({
            "id": cid,
            "mesh_ref": raw_name,
            "zona": "cuadras_principales",
            "numero_exterior": num,
            "posicion_xy": c["pos"],
            "rotacion_deg": c["rot_deg"],
            "nivel_arquitectonico": tier,
            "plantas": pisos,
            "uso": uso,
            "viviendas_interiores": 1 if uso != "mixto" else 1,
            "habitantes": hab,
            "interior_animable_disponible": has_int,
        })

    # 2. Las 24 viviendas en las 2 terrazas de ladera norte (resuelve 70 + 24 = 94 exacto!)
    for row_i, (ry, rz) in enumerate([(70.0, 2.8), (83.0, 8.4)], start=1):
        for ci in range(12):
            hx = round(-74.0 + ci * (148.0 / 11.0), 1)
            cid = f"LADERA_N{row_i}_{ci+1:02d}"
            hab = FAMILIAS_FICTICIAS[fam_i % len(FAMILIAS_FICTICIAS)]
            fam_i += 1
            inventario.append({
                "id": cid,
                "mesh_ref": f"lad_{row_i-1}_{ci}",
                "zona": f"ladera_terraza_{row_i}",
                "numero_exterior": f"#L{row_i}-{ci+1:02d}",
                "posicion_xy": [hx, round(ry + 3.4, 1)],
                "elevacion_z": rz,
                "rotacion_deg": 0.0,
                "nivel_arquitectonico": "popular_ladera",
                "plantas": 2,
                "uso": "residencial",
                "viviendas_interiores": 1,
                "habitantes": hab,
                "interior_animable_disponible": False,
            })

    assert len(inventario) == 94, f"Esperado 94 viviendas, obtenido {len(inventario)}"
    return inventario


def main():
    inventario_94 = build_inventory()

    canon = {
        "version": "2.0",
        "serie": "El Brian",
        "principio_estilo": {
            "estetica": "3D low-poly/mid-poly facetada con bevel suave, cabezas grandes, ojos blancos grandes, pupilas negras redondas, chapetes, manos tipo manopla sin dedos articulados",
            "color_y_render": "Colores vivos y calidos mexicanos, AgX - Punchy, compositor atardecer_cdmx (Bloom sutil + vineta ligera), lentes 22-42 mm, motion blur, 9:16 1080x1920 @ 30 fps",
            "rigs_obligatorios": {"humanos": "personajes/rig_vivo.py (v2: codos pEL/pER, rodillas pKL/pKR, pupilas, cejas, parpadeo, sentado 90°, formas A-H/X, anclajes de mano)", "animales": "personajes/rig_animal.py"},
            "duracion_episodios": "Variable (30-65s cortos, 2-3 min medios, 5-10 min largos, especiales o multiparte)",
        },
        "oficial": {
            "colonia": {
                "nombre_visible": "Colonia San Judas del Sur",
                "dimensiones_m": [260, 210],
                "calles": {
                    "av_insurgentes": {"nombre_interno": "av_insurgentes", "alias_visible_propuesto": "Avenida San Judas", "carriles": 2, "ancho_m": 7.8},
                    "calle_zapata":   {"nombre_interno": "calle_zapata",   "alias_visible": "Calle Emiliano Zapata", "carriles": 2, "ancho_m": 6.8},
                    "calle_16sept":   {"nombre_interno": "calle_16sept",   "alias_visible": "Calle 16 de Septiembre", "carriles": 2, "ancho_m": 6.8},
                    "calle_madero":   {"nombre_interno": "calle_madero",   "alias_visible": "Calle Francisco I. Madero", "carriles": 2, "ancho_m": 6.8},
                    "calle_juarez":   {"nombre_interno": "calle_juarez",   "alias_visible": "Calle Benito Juarez", "carriles": 2, "ancho_m": 6.8},
                    "calle_hidalgo":  {"nombre_interno": "calle_hidalgo",  "alias_visible": "Calle Hidalgo", "carriles": 2, "ancho_m": 6.8},
                    "diagonal_san_judas_ne": {"angulo_deg": 26},
                    "calle_del_cerro_sw":    {"angulo_deg": -19},
                    "callejon_del_aguacate": {"x": -26.0, "y_rango": [5.65, 26.8], "ancho_m": 4.0, "fogata": [-26.0, 16.8], "el_punto": [-26.0, 22.4]},
                },
                "hitos": {
                    "placita_monumento": {"centro": [35.8, 41.4], "vertices": [[17.5, 37.1], [50.2, 37.1], [50.2, 52.8]]},
                    "plaza_kiosco": [25.0, -22.0],
                    "cancha_rapida": [19.0, 21.5],
                    "cablebus_norte": {"y": 72.0, "z": 19.0},
                },
                "resumen_94_viviendas": {
                    "total": 94,
                    "cuadras_principales": 70,
                    "desglose_cuadras_principales": {"pudiente": 6, "medio_y_mixto": 51, "pobre": 13},
                    "ladera_norte_terrazas": 24,
                    "nota_aclaratoria": "Los 70 inmuebles de cuadras principales (6+51+13) mas las 24 casas asentadas sobre las 2 terrazas con calle de la ladera norte suman exactamente 94 inmuebles sin doble conteo.",
                },
                "inventario_94_viviendas": inventario_94,
            },
            "escuela": {
                "nombre": "Escuela Primaria Rosario Castellanos",
                "escenario_tipo": "Escenario modular independiente (interiores_modulares.py)",
                "grados_ninos": {"BRIAN": "6to de primaria", "KEVIN": "5to de primaria", "CHAYO": "6to de primaria", "MIKE": "1ro de secundaria", "GUERO": "1ro de secundaria", "XIMENA": "2do de primaria"},
            },
            "personajes_existentes_17": {
                "BRIAN":      {"nombre": "Brian Yael Ramirez Lopez", "edad": 12, "escala": 1.00, "vivienda_id": "CASA_AV01_205", "modelo": "implementado (build_lineup.py)", "equipo": "America", "mascota": "El Tyson"},
                "KEVIN":      {"nombre": "Kevin Mateo Hernandez", "edad": 11, "escala": 0.86, "vivienda_id": "CASA_AV01_201", "modelo": "implementado (build_lineup.py)", "equipo": "Pumas", "familiares": "Padres trabajadores y su tio Rafa (taller de bicis El Rayo)"},
                "LETY":       {"nombre": "Dona Leticia Morales Vazquez", "edad": 50, "escala": 1.06, "vivienda_id": "COMERCIO_AV01_204", "modelo": "implementado (build_lineup.py)", "equipo": "Cruz Azul", "hijos": "Arturo (taxista en Tsuru rosa/blanco) y Lupita hija (puesto en mercado)", "mascota": "El Micho"},
                "MAMA":       {"nombre": "Dona Rosaura Lopez de Ramirez", "edad": 38, "escala": 1.03, "vivienda_id": "CASA_AV01_205", "modelo": "implementado (build_lineup.py)", "equipo": "America"},
                "GUERO":      {"nombre": "Brandon Uriel Gomez", "edad": 13, "escala": 1.10, "vivienda_id": "CASA_MAD_118", "modelo": "implementado (build_lineup.py)", "equipo": "Santos Laguna", "familiares": "Sus papas Hector y Silvia (de Torreon) y un cotorro"},
                "MIKE":       {"nombre": "Michael Josue Cruz", "edad": 13, "escala": 1.12, "vivienda_id": "COMERCIO_AV01_206", "modelo": "implementado (build_lineup.py)", "equipo": "Chivas", "familiares": "Su mama Carmen (trabaja en Estetica Karen) y su hermano mayor Giovani (toca cumbia)"},
                "CHAYO":      {"nombre": "Rosario Itzel Mendoza", "edad": 12, "escala": 0.86, "vivienda_id": "CASA_MAD_102", "modelo": "implementado (build_lineup.py)", "equipo": "Toluca", "familiares": "4 hermanos mayores (Beto, Hugo, Memo y Saul)", "mascota": "La Manchitas"},
                "VALERIA":    {"nombre": "Valeria Regina Ortiz", "edad": 19, "escala": 1.06, "vivienda_id": "CASA_AV01_215", "modelo": "implementado (build_lineup.py)", "ocupacion": "Creadora de contenido / unas y pestanas", "familiares": "Su tia Karen (duena de Estetica Karen)", "mascota": "La Princesa", "nota_convivencia": "Vecina adulta; interaccion vecinal apropiada con los ninos"},
                "EL_SANTI":   {"nombre": "Santiago 'El Santi' Morales", "edad": 14, "escala": 0.88, "vivienda_id": "CASA_AV01_217", "modelo": "implementado (build_nuevos_5.py)", "ocupacion": "Estudiante de secundaria, aficionado a gadgets/internet"},
                "LA_YULI":    {"nombre": "Yuliana 'La Yuli' Paredes", "edad": 18, "escala": 1.00, "vivienda_id": "COMERCIO_AV01_210", "modelo": "implementado (build_nuevos_5.py)", "ocupacion": "Estudiante de prepa/diseno y clienta de musica indie"},
                "TIO_BETO":   {"nombre": "Roberto 'Tio Beto El Pollero' Salas", "edad": 49, "escala": 1.04, "vivienda_id": "COMERCIO_AV01_222", "modelo": "implementado (build_nuevos_5.py)", "diferenciacion": "Siempre llamarlo 'Tio Beto' o 'El Pollero' para distinguirlo claramente de Don Beto del callejon"},
                "ABUE_LUPITA":{"nombre": "Dona Guadalupe 'Abue Lupita' Reyes", "edad": 71, "escala": 0.84, "vivienda_id": "CASA_MAD_110", "modelo": "implementado (build_nuevos_5.py)"},
                "DON_CHEPE":  {"nombre": "Jose 'Don Chepe' Navarro", "edad": 66, "escala": 0.98, "vivienda_id": "CASA_ZAP_108", "modelo": "implementado (build_nuevos_5.py)"},
                "DON_BETO":   {"nombre": "Don Alberto 'Don Beto' (del Callejon)", "edad": 62, "escala": 0.98, "zona": "Callejon del Aguacate", "modelo": "implementado (build_homeless_barrio.py)", "profundidad_narrativa": "Conoce la historia de la colonia desde hace 40 anos y cuenta anecdotas sabias"},
                "EL_FLACO_H": {"nombre": "El Flaco (del Callejon)", "edad": 36, "escala": 1.00, "zona": "Callejon del Aguacate", "modelo": "implementado (build_homeless_barrio.py)", "profundidad_narrativa": "Sabe hacer reparaciones sencillas de cables, radios y bicis"},
                "EL_CHUY":    {"nombre": "El Chuy (del Callejon)", "edad": 48, "escala": 0.94, "zona": "Callejon del Aguacate", "modelo": "implementado (build_homeless_barrio.py)", "profundidad_narrativa": "Muy observador; cuida a las palomas y perros comunitarios del barrio"},
                "EL_GUICHO":  {"nombre": "El Guicho (del Callejon)", "edad": 41, "escala": 0.96, "zona": "Callejon del Aguacate", "modelo": "implementado (build_homeless_barrio.py)", "profundidad_narrativa": "Cuenta anecdotas deportivas exageradas y anima las retas"},
            },
            "personajes_nuevos_7": {
                "DON_RICARDO":      {"nombre": "Don Ricardo Ramirez", "edad": 40, "escala": 1.14, "rol": "Papa de Brian y Ximena, chofer de transporte publico", "vivienda_id": "CASA_AV01_205", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Llavero del transporte; la motoneta familiar esta asociada a el"},
                "XIMENA":           {"nombre": "Ximena Ramirez Lopez", "edad": 7, "escala": 0.69, "rol": "Hermana menor de Brian (2do primaria)", "vivienda_id": "CASA_AV01_205", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Mochila/cuaderno de dibujos y pasadores amarillos"},
                "DON_TONO":         {"nombre": "Don Tono (Antonio Perez)", "edad": 46, "escala": 1.11, "rol": "Dueno de Tortilleria La Espiga", "vivienda_id": "COMERCIO_AV01_212", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Mandil beige de trabajo"},
                "DONA_MECHE":       {"nombre": "Dona Meche (Mercedes Ruiz)", "edad": 64, "escala": 0.96, "rol": "Vecina sociable y cronista del chisme", "vivienda_id": "CASA_MAD_106", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Lentes y bolsa de mandado"},
                "MAESTRA_VERO":     {"nombre": "Maestra Veronica 'Vero' Campos", "edad": 32, "escala": 1.07, "rol": "Maestra de 6to en Primaria Rosario Castellanos", "vivienda_id": "CASA_ZAP_124", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Carpeta de asistencia"},
                "TIO_RAFA":         {"nombre": "Tio Rafael 'Rafa' Hernandez", "edad": 34, "escala": 1.13, "rol": "Tio de Kevin, mecanico en Taller El Rayo", "vivienda_id": "COMERCIO_AV01_199", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Trapo de taller / gorra"},
                "SENORA_PATRICIA":  {"nombre": "Senora Patricia Vega", "edad": 42, "escala": 1.04, "rol": "Duena de Papeleria El Estudiante", "vivienda_id": "COMERCIO_AV01_214", "modelo": "implementado (build_nuevos_7_canon.py)", "accesorio": "Lentes rectangulares, mandil azul y cuaderno de pedidos"},
            },
            "interiores_implementados": [
                "interior_tortilleria", "interior_casa_brian_sala_cocina", "interior_la_guadalupana",
                "interior_salon_clases", "interior_habitacion_brian", "interior_habitacion_ximena",
                "interior_casa_kevin", "interior_papeleria", "interior_estetica_karen", "interior_taller_bicicletas"
            ],
        },
        "propuestas_pendientes": [
            "Cambio de rotulo visible de Av. Insurgentes del Sur a 'Avenida San Judas' (manteniendo alias interno av_insurgentes)",
            "Arco narrativo futuro: transicion de Brian y Chayo a secundaria",
            "Modelado 3D opcional de familiares mencionados (hermanos de Chayo, papas de Kevin/Guero, tia Karen, hijos de Dona Lety)",
            "Interiores detallados de negocios secundarios (panaderia, purificadora, lavanderia, paleteria, recauderia)",
            "Escenario completo de patio y direccion de Escuela Primaria Rosario Castellanos",
        ],
        "variantes_temporales": {
            "vestimenta": ["base", "uniforme_escolar", "deportivo", "pijama", "invierno", "fiesta", "jersey", "trabajo"],
            "horarios": ["manana", "mediodia", "tarde", "atardecer", "noche"],
            "clima_y_temporadas": ["despejado", "lluvia", "nublado", "primavera_jacarandas", "papel_picado", "dia_de_muertos", "navidad"],
            "regla": "Todas las variantes son temporales y restaurables inmediatamente al estado base sin modificar archivos maestros.",
        },
    }

    OUT_JSON.write_text(json.dumps(canon, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK! Canon oficial generado en {OUT_JSON} ({len(inventario_94)} viviendas registradas exactas)")


if __name__ == "__main__":
    main()
