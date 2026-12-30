"""
Biblioteca de actuación cinematográfica v2 para la serie "El Brian".
100% compatible con personajes/rig_vivo.py v2.1 y todos los episodios anteriores.

Incluye:
  - 17 emociones base originales (`ACTUACIONES`).
  - 16 actuaciones cinematográficas completas (`ACTUACIONES_CINE`: presumir, explicar_idea,
    escuchar_atento, dudar_explicacion, intentar_disimular, descubrir_mentira, esperar_respuesta,
    reclamar, celebrar, mostrar_preocupacion, equivocarse, contener_risa, mirar_camara_cine,
    alejarse_decepcionado, saludar_vecino, entregar_objeto) con intensidad y dirección configurables.
  - 7 perfiles de personalidad corporal (`PERFILES_PERSONAJE`: ElBrian, ElKevin, DonaLety,
    DonaRosaura, ElMike, ElGuero, LaChayo) para que cada personaje se mueva distinto.
  - Transiciones suaves con anticipación, sostenido, recuperación y modo `comic_snap`.
  - Reacciones secuenciales intencionadas para personajes oyentes (`apply_listener_reaction`).
"""

import math
import rig_vivo


# -------------------- 17 EMOCIONES BASE ORIGINALES (PRESERVADAS) --------------------

ACTUACIONES = {
    "reposo": {
        "torso_lean": (0.0, 0.0, 0.0),
        "head_rot": (0.0, 0.0, 0.0),
        "arm_l": (-0.08, 0.06, 0.0),  "elbow_l": (-0.22, 0.0, 0.0),
        "arm_r": (-0.08, -0.06, 0.0), "elbow_r": (-0.22, 0.0, 0.0),
        "eye_look": (0.0, 0.0),
        "brow_lift": 0.0,
        "mouth_shape": "X",
    },
    "brazos_cruzados": {
        "torso_lean": (-0.04, 0.0, 0.0),
        "head_rot": (0.02, 0.05, 0.0),
        "arm_l": (-0.62, -0.22, 0.72),  "elbow_l": (-1.15, 0.0, 0.55),
        "arm_r": (-0.56,  0.22, -0.72), "elbow_r": (-1.15, 0.0, -0.55),
        "eye_look": (0.0, 0.0),
        "brow_lift": 0.026,
        "mouth_shape": "X",
    },
    "incredulidad": {
        "torso_lean": (-0.06, 0.05, 0.0),
        "head_rot": (0.04, 0.14, 0.08),
        "arm_l": (-0.42, -0.36, 0.0), "elbow_l": (-1.28, 0.0, 0.0),
        "arm_r": (-0.38, 0.36, 0.0),  "elbow_r": (-1.22, 0.0, 0.0),
        "eye_look": (0.026, 0.010),
        "brow_lift": 0.045,
        "mouth_shape": "A",
    },
    "confusion": {
        "torso_lean": (0.04, -0.05, 0.0),
        "head_rot": (0.06, -0.22, -0.06),
        "arm_l": (-0.25, 0.08, 0.0),  "elbow_l": (-0.35, 0.0, 0.0),
        "arm_r": (-1.45, 0.20, 0.0),  "elbow_r": (-1.55, 0.0, 0.0),
        "eye_look": (-0.022, 0.016),
        "brow_lift": 0.032,
        "mouth_shape": "F",
    },
    "orgullo": {
        "torso_lean": (-0.12, 0.0, 0.0),
        "head_rot": (0.14, 0.04, 0.0),
        "arm_l": (-0.45, -0.45, 0.0), "elbow_l": (-1.30, 0.0, 0.0),
        "arm_r": (-0.45, 0.45, 0.0),  "elbow_r": (-1.30, 0.0, 0.0),
        "eye_look": (0.0, -0.010),
        "brow_lift": 0.030,
        "mouth_shape": "B",
    },
    "sospecha": {
        "torso_lean": (0.08, 0.04, 0.0),
        "head_rot": (-0.08, -0.06, 0.14),
        "arm_l": (-0.60, -0.20, 0.68),  "elbow_l": (-1.12, 0.0, 0.50),
        "arm_r": (-0.54,  0.20, -0.68), "elbow_r": (-1.12, 0.0, -0.50),
        "eye_look": (-0.032, 0.0),
        "brow_lift": -0.032,
        "mouth_shape": "A",
    },
    "curiosidad": {
        "torso_lean": (0.14, 0.0, 0.0),
        "head_rot": (0.05, 0.12, 0.0),
        "arm_l": (-0.35, -0.10, 0.0), "elbow_l": (-0.85, 0.0, 0.0),
        "arm_r": (-0.35, 0.10, 0.0),  "elbow_r": (-0.85, 0.0, 0.0),
        "eye_look": (0.0, 0.015),
        "brow_lift": 0.042,
        "mouth_shape": "E",
    },
    "preocupacion": {
        "torso_lean": (0.07, 0.0, 0.0),
        "head_rot": (-0.12, -0.08, 0.0),
        "arm_l": (-0.68, 0.18, 0.0),  "elbow_l": (-1.20, 0.0, 0.0),
        "arm_r": (-0.68, -0.18, 0.0), "elbow_r": (-1.20, 0.0, 0.0),
        "eye_look": (0.020, -0.014),
        "brow_lift": 0.038,
        "mouth_shape": "G",
    },
    "alegria": {
        "torso_lean": (-0.06, 0.0, 0.0),
        "head_rot": (0.08, 0.06, 0.0),
        "arm_l": (-1.75, -0.30, 0.0), "elbow_l": (-0.55, 0.0, 0.0),
        "arm_r": (-1.75, 0.30, 0.0),  "elbow_r": (-0.55, 0.0, 0.0),
        "eye_look": (0.0, 0.008),
        "brow_lift": 0.048,
        "mouth_shape": "D",
    },
    "enojo": {
        "torso_lean": (0.12, 0.0, 0.0),
        "head_rot": (-0.10, 0.0, 0.0),
        "arm_l": (-0.48, -0.42, 0.0), "elbow_l": (-1.25, 0.0, 0.0),
        "arm_r": (-1.25, 0.14, 0.0),  "elbow_r": (-0.30, 0.0, 0.0),
        "eye_look": (0.0, -0.008),
        "brow_lift": -0.042,
        "mouth_shape": "C",
    },
    "tristeza_moderada": {
        "torso_lean": (0.12, 0.0, 0.0),
        "head_rot": (-0.24, 0.06, 0.0),
        "arm_l": (-0.12, 0.05, 0.0),  "elbow_l": (-0.20, 0.0, 0.0),
        "arm_r": (-0.12, -0.05, 0.0), "elbow_r": (-0.20, 0.0, 0.0),
        "eye_look": (0.0, -0.022),
        "brow_lift": 0.022,
        "mouth_shape": "X",
    },
    "verguenza": {
        "torso_lean": (0.10, 0.08, 0.0),
        "head_rot": (-0.20, 0.14, -0.18),
        "arm_l": (-0.30, 0.18, 0.0),  "elbow_l": (-0.90, 0.0, 0.0),
        "arm_r": (-1.25, -0.18, 0.0), "elbow_r": (-1.45, 0.0, 0.0),
        "eye_look": (-0.030, -0.018),
        "brow_lift": 0.028,
        "mouth_shape": "A",
    },
    "mirada_reojo": {
        "torso_lean": (0.0, 0.0, 0.0),
        "head_rot": (0.0, 0.0, -0.08),
        "arm_l": (-0.20, 0.04, 0.0),  "elbow_l": (-0.35, 0.0, 0.0),
        "arm_r": (-0.20, -0.04, 0.0), "elbow_r": (-0.35, 0.0, 0.0),
        "eye_look": (0.035, 0.0),
        "brow_lift": 0.015,
        "mouth_shape": "X",
    },
    "mirada_camara": {
        "torso_lean": (0.0, 0.0, 0.0),
        "head_rot": (-0.04, 0.05, 0.0),
        "arm_l": (-0.35, -0.16, 0.0), "elbow_l": (-0.95, 0.0, 0.0),
        "arm_r": (-0.35, 0.16, 0.0),  "elbow_r": (-0.95, 0.0, 0.0),
        "eye_look": (0.0, 0.0),
        "brow_lift": -0.015,
        "mouth_shape": "X",
    },
    "silencio_incomodo": {
        "torso_lean": (-0.02, 0.0, 0.0),
        "head_rot": (0.0, 0.0, 0.0),
        "arm_l": (-0.15, 0.02, 0.0),  "elbow_l": (-0.25, 0.0, 0.0),
        "arm_r": (-0.15, -0.02, 0.0), "elbow_r": (-0.25, 0.0, 0.0),
        "eye_look": (0.028, 0.004),
        "brow_lift": 0.005,
        "mouth_shape": "A",
    },
    "parpadeo_lento": {
        "torso_lean": (0.0, 0.0, 0.0),
        "head_rot": (-0.03, 0.0, 0.0),
        "arm_l": (-0.22, 0.04, 0.0),  "elbow_l": (-0.45, 0.0, 0.0),
        "arm_r": (-0.22, -0.04, 0.0), "elbow_r": (-0.45, 0.0, 0.0),
        "eye_look": (0.0, 0.0),
        "brow_lift": -0.012,
        "blink": True,
        "mouth_shape": "X",
    },
    "disimular": {
        "torso_lean": (-0.05, -0.06, 0.0),
        "head_rot": (0.12, -0.10, 0.22),
        "arm_l": (0.28, 0.12, 0.0),   "elbow_l": (-0.95, 0.0, 0.0),
        "arm_r": (0.28, -0.12, 0.0),  "elbow_r": (-0.95, 0.0, 0.0),
        "eye_look": (0.032, 0.022),
        "brow_lift": 0.035,
        "mouth_shape": "F",
    },
    "reaccion_exagerada": {
        "torso_lean": (-0.16, 0.0, 0.0),
        "head_rot": (0.14, 0.0, 0.0),
        "arm_l": (-1.55, -0.45, 0.0), "elbow_l": (-0.95, 0.0, 0.0),
        "arm_r": (-1.55, 0.45, 0.0),  "elbow_r": (-0.95, 0.0, 0.0),
        "eye_look": (0.0, 0.012),
        "brow_lift": 0.060,
        "mouth_shape": "D",
    },
    "sorpresa_contenida": {
        "torso_lean": (-0.06, 0.0, 0.0),
        "head_rot": (0.06, 0.0, 0.0),
        "arm_l": (-0.65, -0.18, 0.0), "elbow_l": (-1.15, 0.0, 0.0),
        "arm_r": (-0.65, 0.18, 0.0),  "elbow_r": (-1.15, 0.0, 0.0),
        "eye_look": (0.0, 0.010),
        "brow_lift": 0.052,
        "mouth_shape": "E",
    },
}


# -------------------- 16 ACTUACIONES CINEMATOGRÁFICAS COMPLETAS --------------------

ACTUACIONES_CINE = {
    "presumir": {
        "torso_lean": (-0.14, 0.04, 0.0),
        "head_rot": (0.12, -0.06, 0.04),
        "arm_l": (-0.42, -0.46, 0.0), "elbow_l": (-1.28, 0.0, 0.0),  # mano en cintura
        "arm_r": (-1.18, 0.34, 0.0),  "elbow_r": (-0.52, 0.0, 0.0),  # gesto amplio confiado
        "eye_look": (0.0, -0.008),
        "brow_lift": 0.036,
        "mouth_shape": "X",
    },
    "explicar_idea": {
        "torso_lean": (0.08, 0.0, 0.0),
        "head_rot": (0.04, 0.08, 0.0),
        "arm_l": (-0.72, -0.20, 0.0), "elbow_l": (-1.05, 0.0, 0.0),
        "arm_r": (-0.92, 0.24, 0.0),  "elbow_r": (-0.82, 0.0, 0.0),
        "eye_look": (0.0, 0.006),
        "brow_lift": 0.032,
        "mouth_shape": "X",
    },
    "escuchar_atento": {
        "torso_lean": (0.05, 0.0, 0.0),
        "head_rot": (0.03, 0.09, 0.0),
        "arm_l": (-0.16, 0.08, 0.0),  "elbow_l": (-0.40, 0.0, 0.0),
        "arm_r": (-0.16, -0.08, 0.0), "elbow_r": (-0.40, 0.0, 0.0),
        "eye_look": (0.0, 0.004),
        "brow_lift": 0.014,
        "mouth_shape": "X",
    },
    "dudar_explicacion": {
        "torso_lean": (-0.04, -0.04, 0.0),
        "head_rot": (0.03, -0.18, 0.04),
        "arm_l": (-0.48, 0.34, 0.0),  "elbow_l": (-1.28, 0.0, 0.0),
        "arm_r": (-0.88, -0.18, 0.0), "elbow_r": (-1.42, 0.0, 0.0),  # mano al mentón / duda
        "eye_look": (0.018, 0.010),
        "brow_lift": 0.042,
        "mouth_shape": "X",
    },
    "intentar_disimular": {
        "torso_lean": (-0.05, -0.06, 0.0),
        "head_rot": (0.10, -0.10, 0.22),
        "arm_l": (0.26, 0.14, 0.0),   "elbow_l": (-0.92, 0.0, 0.0),
        "arm_r": (0.26, -0.14, 0.0),  "elbow_r": (-0.92, 0.0, 0.0),
        "eye_look": (0.030, 0.018),
        "brow_lift": 0.030,
        "mouth_shape": "X",
    },
    "descubrir_mentira": {
        "torso_lean": (0.06, 0.0, 0.0),
        "head_rot": (-0.04, -0.06, 0.0),
        "arm_l": (-0.64, -0.22, 0.75),  "elbow_l": (-1.18, 0.0, 0.58),  # brazos cruzados firmes sobre pecho
        "arm_r": (-0.58,  0.22, -0.75), "elbow_r": (-1.18, 0.0, -0.58),
        "eye_look": (0.0, -0.004),
        "brow_lift": 0.034,
        "mouth_shape": "X",
    },
    "esperar_respuesta": {
        "torso_lean": (-0.03, 0.04, 0.0),
        "head_rot": (0.05, 0.10, 0.0),
        "arm_l": (-0.42, -0.40, 0.0), "elbow_l": (-1.25, 0.0, 0.0),
        "arm_r": (-0.42, 0.40, 0.0),  "elbow_r": (-1.25, 0.0, 0.0),
        "eye_look": (0.0, 0.005),
        "brow_lift": 0.038,
        "mouth_shape": "X",
    },
    "reclamar": {
        "torso_lean": (0.14, 0.0, 0.0),
        "head_rot": (-0.06, 0.05, 0.0),
        "arm_l": (-0.44, -0.42, 0.0), "elbow_l": (-1.24, 0.0, 0.0),
        "arm_r": (-1.28, 0.10, 0.0),  "elbow_r": (-0.28, 0.0, 0.0),  # señalando firme
        "eye_look": (0.0, -0.006),
        "brow_lift": -0.038,
        "mouth_shape": "X",
    },
    "celebrar": {
        "torso_lean": (-0.10, 0.0, 0.0),
        "head_rot": (0.12, 0.06, 0.0),
        "arm_l": (-1.85, -0.34, 0.0), "elbow_l": (-0.65, 0.0, 0.0),
        "arm_r": (-1.85, 0.34, 0.0),  "elbow_r": (-0.65, 0.0, 0.0),
        "eye_look": (0.0, 0.010),
        "brow_lift": 0.052,
        "mouth_shape": "X",
    },
    "mostrar_preocupacion": {
        "torso_lean": (0.08, -0.03, 0.0),
        "head_rot": (-0.10, -0.10, 0.0),
        "arm_l": (-0.62, 0.16, 0.0),  "elbow_l": (-1.18, 0.0, 0.0),
        "arm_r": (-0.62, -0.16, 0.0), "elbow_r": (-1.18, 0.0, 0.0),
        "eye_look": (0.018, -0.012),
        "brow_lift": 0.042,
        "mouth_shape": "X",
    },
    "equivocarse": {
        "torso_lean": (0.08, 0.06, 0.0),
        "head_rot": (-0.16, 0.14, -0.10),
        "arm_l": (-0.24, 0.12, 0.0),  "elbow_l": (-0.62, 0.0, 0.0),
        "arm_r": (-1.42, 0.16, 0.0),  "elbow_r": (-1.52, 0.0, 0.0),  # mano a la nuca/cabeza
        "eye_look": (-0.024, -0.014),
        "brow_lift": 0.035,
        "mouth_shape": "X",
    },
    "contener_risa": {
        "torso_lean": (0.06, -0.04, 0.0),
        "head_rot": (-0.10, 0.10, -0.08),
        "arm_l": (-0.42, 0.22, 0.0),  "elbow_l": (-1.12, 0.0, 0.0),
        "arm_r": (-1.02, -0.22, 0.0), "elbow_r": (-1.48, 0.0, 0.0),  # mano cerca de boca
        "eye_look": (0.022, 0.010),
        "brow_lift": 0.030,
        "mouth_shape": "A",
    },
    "mirar_camara_cine": {
        "torso_lean": (-0.03, 0.04, 0.0),
        "head_rot": (0.02, 0.08, 0.0),
        "arm_l": (-0.28, -0.10, 0.0), "elbow_l": (-0.68, 0.0, 0.0),
        "arm_r": (-0.28, 0.10, 0.0),  "elbow_r": (-0.68, 0.0, 0.0),
        "eye_look": (0.0, 0.005),
        "brow_lift": 0.034,
        "mouth_shape": "X",
    },
    "alejarse_decepcionado": {
        "torso_lean": (0.14, 0.0, 0.0),
        "head_rot": (-0.26, 0.04, 0.0),
        "arm_l": (-0.08, 0.06, 0.0),  "elbow_l": (-0.18, 0.0, 0.0),
        "arm_r": (-0.08, -0.06, 0.0), "elbow_r": (-0.18, 0.0, 0.0),
        "eye_look": (0.0, -0.020),
        "brow_lift": 0.018,
        "mouth_shape": "X",
    },
    "saludar_vecino": {
        "torso_lean": (-0.04, -0.04, 0.0),
        "head_rot": (0.06, 0.08, 0.0),
        "arm_l": (-0.15, 0.08, 0.0),  "elbow_l": (-0.30, 0.0, 0.0),
        "arm_r": (-1.78, 0.36, 0.0),  "elbow_r": (-0.75, 0.0, 0.0),  # mano arriba saludando
        "eye_look": (0.0, 0.006),
        "brow_lift": 0.032,
        "mouth_shape": "X",
    },
    "entregar_objeto": {
        "torso_lean": (0.10, 0.0, 0.0),
        "head_rot": (0.02, 0.04, 0.0),
        "arm_l": (-0.20, 0.06, 0.0),  "elbow_l": (-0.38, 0.0, 0.0),
        "arm_r": (-1.05, -0.08, 0.0), "elbow_r": (-0.36, 0.0, 0.0),  # brazo extendido ofreciendo
        "eye_look": (0.0, -0.004),
        "brow_lift": 0.016,
        "mouth_shape": "X",
    },
}

# -------------------- 48 NUEVAS ACTUACIONES NARRATIVAS V3.0 (Sección 9) --------------------

ACTUACIONES_V3 = {
    "despertar_lento":           {"torso_lean": (-0.06, 0.04, 0.0), "head_rot": (0.10, 0.10, 0.0),  "arm_l": (-1.15, -0.32, 0.0), "elbow_l": (-0.95, 0.0, 0.0), "arm_r": (-1.15, 0.32, 0.0),  "elbow_r": (-0.95, 0.0, 0.0), "eye_look": (0.0, -0.010), "brow_lift": 0.010, "mouth_shape": "E"},
    "despertar_sobresaltado":    {"torso_lean": (-0.22, 0.0, 0.0),  "head_rot": (0.14, 0.0, 0.0),   "arm_l": (-1.40, -0.45, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-1.40, 0.45, 0.0),  "elbow_r": (-1.05, 0.0, 0.0), "eye_look": (0.0, 0.014),  "brow_lift": 0.062, "mouth_shape": "D"},
    "quedarse_dormido":          {"torso_lean": (0.18, 0.08, 0.0),  "head_rot": (-0.34, 0.12, 0.0), "arm_l": (-0.05, 0.04, 0.0),  "elbow_l": (-0.15, 0.0, 0.0), "arm_r": (-0.05, -0.04, 0.0), "elbow_r": (-0.15, 0.0, 0.0), "eye_look": (0.0, -0.020), "brow_lift": -0.015,"blink": True, "mouth_shape": "X"},
    "tener_sueno":               {"torso_lean": (0.12, -0.05, 0.0), "head_rot": (-0.22, -0.10, 0.0),"arm_l": (-0.12, 0.05, 0.0),  "elbow_l": (-0.28, 0.0, 0.0), "arm_r": (-0.95, -0.18, 0.0), "elbow_r": (-1.48, 0.0, 0.0), "eye_look": (0.0, -0.018), "brow_lift": -0.012,"mouth_shape": "F"},
    "bostezar":                  {"torso_lean": (-0.10, 0.0, 0.0),  "head_rot": (0.18, 0.04, 0.0),  "arm_l": (-1.65, -0.40, 0.0), "elbow_l": (-0.70, 0.0, 0.0), "arm_r": (-1.05, -0.15, 0.0), "elbow_r": (-1.45, 0.0, 0.0), "eye_look": (0.0, 0.006),  "brow_lift": 0.030, "mouth_shape": "D"},
    "estirarse":                 {"torso_lean": (-0.16, 0.0, 0.0),  "head_rot": (0.20, 0.0, 0.0),   "arm_l": (-2.15, -0.35, 0.0), "elbow_l": (-0.30, 0.0, 0.0), "arm_r": (-2.15, 0.35, 0.0),  "elbow_r": (-0.30, 0.0, 0.0), "eye_look": (0.0, 0.012),  "brow_lift": 0.024, "mouth_shape": "E"},
    "roncar":                    {"torso_lean": (-0.14, 0.06, 0.0), "head_rot": (0.26, 0.14, 0.0),  "arm_l": (-0.10, 0.12, 0.0),  "elbow_l": (-0.30, 0.0, 0.0), "arm_r": (-0.10, -0.12, 0.0), "elbow_r": (-0.30, 0.0, 0.0), "eye_look": (0.0, 0.0),    "brow_lift": 0.008, "blink": True, "mouth_shape": "E"},
    "fingir_dormido":            {"torso_lean": (0.06, 0.04, 0.0),  "head_rot": (-0.12, 0.18, 0.0), "arm_l": (-0.28, 0.16, 0.0),  "elbow_l": (-0.85, 0.0, 0.0), "arm_r": (-0.28, -0.16, 0.0), "elbow_r": (-0.85, 0.0, 0.0), "eye_look": (0.025, 0.0),  "brow_lift": -0.010,"blink": True, "mouth_shape": "X"},
    "fingir_enfermo":            {"torso_lean": (0.20, 0.08, 0.0),  "head_rot": (-0.26, 0.16, 0.0), "arm_l": (-0.58, 0.25, 0.0),  "elbow_l": (-1.35, 0.0, 0.0), "arm_r": (-1.32, -0.16, 0.0), "elbow_r": (-1.52, 0.0, 0.0), "eye_look": (0.020, -0.014),"brow_lift": 0.036, "mouth_shape": "G"},
    "pensar_intenso":            {"torso_lean": (0.08, -0.05, 0.0), "head_rot": (-0.10, -0.14, 0.0),"arm_l": (-0.55, 0.22, 0.0),  "elbow_l": (-1.28, 0.0, 0.0), "arm_r": (-1.02, -0.18, 0.0), "elbow_r": (-1.52, 0.0, 0.0), "eye_look": (-0.024, 0.018),"brow_lift": -0.026,"mouth_shape": "A"},
    "tener_idea":                {"torso_lean": (-0.12, 0.0, 0.0),  "head_rot": (0.12, -0.04, 0.0), "arm_l": (-0.30, -0.15, 0.0), "elbow_l": (-0.80, 0.0, 0.0), "arm_r": (-1.88, 0.12, 0.0),  "elbow_r": (-0.35, 0.0, 0.0), "eye_look": (0.0, 0.016),  "brow_lift": 0.058, "mouth_shape": "D"},
    "recordar_repentino":        {"torso_lean": (-0.10, 0.04, 0.0), "head_rot": (0.14, 0.08, 0.0),  "arm_l": (-0.75, -0.18, 0.0), "elbow_l": (-1.20, 0.0, 0.0), "arm_r": (-1.45, 0.18, 0.0),  "elbow_r": (-1.15, 0.0, 0.0), "eye_look": (0.0, 0.018),  "brow_lift": 0.056, "mouth_shape": "E"},
    "inventar_excusa":           {"torso_lean": (-0.04, 0.06, 0.0), "head_rot": (0.08, -0.12, 0.14),"arm_l": (-0.62, -0.22, 0.0), "elbow_l": (-0.98, 0.0, 0.0), "arm_r": (-0.86, 0.28, 0.0),  "elbow_r": (-0.84, 0.0, 0.0), "eye_look": (0.030, 0.020), "brow_lift": 0.034, "mouth_shape": "C"},
    "mentir_nervioso":           {"torso_lean": (0.06, 0.08, 0.0),  "head_rot": (-0.06, 0.12, -0.14),"arm_l": (-0.42, 0.22, 0.0), "elbow_l": (-1.18, 0.0, 0.0), "arm_r": (-1.24, 0.14, 0.0),  "elbow_r": (-1.50, 0.0, 0.0), "eye_look": (-0.032, 0.008),"brow_lift": 0.040, "mouth_shape": "B"},
    "mentir_confiado":           {"torso_lean": (-0.12, -0.04, 0.0),"head_rot": (0.10, -0.06, 0.04),"arm_l": (-0.42, -0.42, 0.0), "elbow_l": (-1.25, 0.0, 0.0), "arm_r": (-0.95, 0.28, 0.0),  "elbow_r": (-0.65, 0.0, 0.0), "eye_look": (0.012, 0.006), "brow_lift": 0.028, "mouth_shape": "B"},
    "ser_descubierto":           {"torso_lean": (-0.14, 0.0, 0.0),  "head_rot": (0.08, 0.04, 0.0),  "arm_l": (-1.18, -0.36, 0.0), "elbow_l": (-1.22, 0.0, 0.0), "arm_r": (-1.18, 0.36, 0.0),  "elbow_r": (-1.22, 0.0, 0.0), "eye_look": (0.0, 0.012),  "brow_lift": 0.060, "mouth_shape": "E"},
    "cambiar_tema":              {"torso_lean": (-0.06, -0.10, 0.0),"head_rot": (0.10, 0.16, 0.28), "arm_l": (-0.30, -0.12, 0.0), "elbow_l": (-0.65, 0.0, 0.0), "arm_r": (-1.22, 0.50, 0.0),  "elbow_r": (-0.35, 0.0, 0.0), "eye_look": (0.032, 0.012), "brow_lift": 0.036, "mouth_shape": "C"},
    "hacerse_desentendido":      {"torso_lean": (-0.05, 0.04, 0.0), "head_rot": (0.14, -0.12, 0.30),"arm_l": (0.30, 0.12, 0.0),   "elbow_l": (-0.98, 0.0, 0.0), "arm_r": (0.30, -0.12, 0.0),  "elbow_r": (-0.98, 0.0, 0.0), "eye_look": (0.034, 0.022), "brow_lift": 0.026, "mouth_shape": "F"},
    "mirar_ambos_lados":         {"torso_lean": (0.06, 0.0, 0.0),   "head_rot": (-0.04, 0.0, 0.42), "arm_l": (-0.28, -0.08, 0.0), "elbow_l": (-0.60, 0.0, 0.0), "arm_r": (-0.28, 0.08, 0.0),  "elbow_r": (-0.60, 0.0, 0.0), "eye_look": (0.034, 0.0),  "brow_lift": 0.020, "mouth_shape": "X"},
    "espiar":                    {"torso_lean": (0.24, 0.16, 0.0),  "head_rot": (0.06, -0.14, 0.10),"arm_l": (-0.52, -0.20, 0.0), "elbow_l": (-1.10, 0.0, 0.0), "arm_r": (-0.52, 0.20, 0.0),  "elbow_r": (-1.10, 0.0, 0.0), "eye_look": (0.022, 0.008), "brow_lift": -0.020,"mouth_shape": "X"},
    "esconderse":                {"torso_lean": (0.34, 0.0, 0.0),   "head_rot": (-0.22, 0.0, 0.0),  "arm_l": (-0.95, 0.22, 0.0),  "elbow_l": (-1.45, 0.0, 0.0), "arm_r": (-0.95, -0.22, 0.0), "elbow_r": (-1.45, 0.0, 0.0), "eye_look": (0.0, 0.018),  "brow_lift": 0.044, "mouth_shape": "A"},
    "escuchar_puerta":           {"torso_lean": (0.14, 0.22, 0.0),  "head_rot": (0.02, 0.28, -0.16),"arm_l": (-0.36, -0.12, 0.0), "elbow_l": (-0.85, 0.0, 0.0), "arm_r": (-1.28, 0.18, 0.0),  "elbow_r": (-1.48, 0.0, 0.0), "eye_look": (-0.028, 0.006),"brow_lift": 0.028, "mouth_shape": "X"},
    "aguantar_risa":             {"torso_lean": (0.08, -0.05, 0.0), "head_rot": (-0.12, 0.10, -0.06),"arm_l": (-0.52, 0.24, 0.0), "elbow_l": (-1.25, 0.0, 0.0), "arm_r": (-1.08, -0.20, 0.0), "elbow_r": (-1.52, 0.0, 0.0), "eye_look": (0.024, 0.010), "brow_lift": 0.032, "mouth_shape": "A"},
    "reir_exagerado":            {"torso_lean": (-0.20, 0.0, 0.0),  "head_rot": (0.24, 0.06, 0.0),  "arm_l": (-0.64, 0.26, 0.0),  "elbow_l": (-1.35, 0.0, 0.0), "arm_r": (-1.25, 0.34, 0.0),  "elbow_r": (-0.68, 0.0, 0.0), "eye_look": (0.0, 0.010),  "brow_lift": 0.052, "mouth_shape": "D"},
    "reir_incomodo":             {"torso_lean": (-0.03, 0.06, 0.0), "head_rot": (-0.06, 0.14, 0.06),"arm_l": (-0.26, 0.08, 0.0),  "elbow_l": (-0.62, 0.0, 0.0), "arm_r": (-1.36, 0.18, 0.0),  "elbow_r": (-1.52, 0.0, 0.0), "eye_look": (0.026, -0.008),"brow_lift": 0.034, "mouth_shape": "C"},
    "sentirse_ofendido":         {"torso_lean": (-0.14, 0.06, 0.0), "head_rot": (0.14, -0.10, -0.22),"arm_l": (-0.62, -0.22, 0.72),"elbow_l": (-1.18, 0.0, 0.54), "arm_r": (-0.58, 0.22, -0.72),"elbow_r": (-1.18, 0.0, -0.54),"eye_look": (-0.030, 0.006),"brow_lift": -0.032,"mouth_shape": "A"},
    "verguenza_ajena":           {"torso_lean": (0.08, -0.08, 0.0), "head_rot": (-0.16, -0.14, -0.14),"arm_l": (-0.30, 0.10, 0.0), "elbow_l": (-0.70, 0.0, 0.0), "arm_r": (-1.38, -0.18, 0.0), "elbow_r": (-1.56, 0.0, 0.0), "eye_look": (-0.026, -0.016),"brow_lift": 0.028,"mouth_shape": "G"},
    "pedir_permiso":             {"torso_lean": (0.12, 0.0, 0.0),   "head_rot": (0.08, 0.10, 0.0),  "arm_l": (-0.68, 0.24, 0.0),  "elbow_l": (-1.30, 0.0, 0.0), "arm_r": (-0.68, -0.24, 0.0), "elbow_r": (-1.30, 0.0, 0.0), "eye_look": (0.0, 0.014),  "brow_lift": 0.044, "mouth_shape": "B"},
    "suplicar":                  {"torso_lean": (0.20, 0.0, 0.0),   "head_rot": (0.16, 0.12, 0.0),  "arm_l": (-0.98, 0.30, 0.0),  "elbow_l": (-1.45, 0.0, 0.0), "arm_r": (-0.98, -0.30, 0.0), "elbow_r": (-1.45, 0.0, 0.0), "eye_look": (0.0, 0.020),  "brow_lift": 0.056, "mouth_shape": "E"},
    "negociar":                  {"torso_lean": (0.10, 0.04, 0.0),  "head_rot": (0.04, -0.08, 0.0), "arm_l": (-0.72, -0.24, 0.0), "elbow_l": (-0.88, 0.0, 0.0), "arm_r": (-0.84, 0.24, 0.0),  "elbow_r": (-0.82, 0.0, 0.0), "eye_look": (0.0, 0.004),  "brow_lift": 0.026, "mouth_shape": "C"},
    "arrepentirse":              {"torso_lean": (0.18, 0.0, 0.0),   "head_rot": (-0.28, 0.08, 0.0), "arm_l": (-1.18, 0.14, 0.0),  "elbow_l": (-1.50, 0.0, 0.0), "arm_r": (-1.18, -0.14, 0.0), "elbow_r": (-1.50, 0.0, 0.0), "eye_look": (0.0, -0.020), "brow_lift": 0.040, "mouth_shape": "G"},
    "aceptar_derrota":           {"torso_lean": (0.16, 0.0, 0.0),   "head_rot": (-0.30, 0.0, 0.0),  "arm_l": (-0.04, 0.08, 0.0),  "elbow_l": (-0.12, 0.0, 0.0), "arm_r": (-0.04, -0.08, 0.0), "elbow_r": (-0.12, 0.0, 0.0), "eye_look": (0.0, -0.024), "brow_lift": -0.010,"mouth_shape": "X"},
    "presumir_dinero":           {"torso_lean": (-0.14, 0.05, 0.0), "head_rot": (0.12, -0.08, 0.04),"arm_l": (-0.42, -0.44, 0.0), "elbow_l": (-1.28, 0.0, 0.0), "arm_r": (-1.08, 0.22, 0.0),  "elbow_r": (-0.95, 0.0, 0.0), "eye_look": (0.010, -0.008),"brow_lift": 0.036, "mouth_shape": "B"},
    "contar_monedas":            {"torso_lean": (0.14, 0.0, 0.0),   "head_rot": (-0.28, 0.04, 0.0), "arm_l": (-0.64, 0.22, 0.0),  "elbow_l": (-1.25, 0.0, 0.0), "arm_r": (-0.72, -0.22, 0.0), "elbow_r": (-1.30, 0.0, 0.0), "eye_look": (0.0, -0.024), "brow_lift": 0.012, "mouth_shape": "A"},
    "revisar_bolsillos":         {"torso_lean": (0.10, -0.04, 0.0), "head_rot": (-0.20, -0.10, 0.0),"arm_l": (-0.26, -0.16, 0.0), "elbow_l": (-0.88, 0.0, 0.0), "arm_r": (-0.26, 0.16, 0.0),  "elbow_r": (-0.88, 0.0, 0.0), "eye_look": (0.0, -0.020), "brow_lift": 0.032, "mouth_shape": "F"},
    "buscar_perdido":            {"torso_lean": (0.26, 0.0, 0.0),   "head_rot": (-0.18, 0.10, 0.22),"arm_l": (-0.60, -0.18, 0.0), "elbow_l": (-0.70, 0.0, 0.0), "arm_r": (-0.98, 0.12, 0.0),  "elbow_r": (-1.20, 0.0, 0.0), "eye_look": (0.024, -0.018),"brow_lift": 0.028, "mouth_shape": "X"},
    "encontrar_inesperado":      {"torso_lean": (-0.08, 0.0, 0.0),  "head_rot": (-0.06, 0.08, 0.0), "arm_l": (-0.65, -0.20, 0.0), "elbow_l": (-0.90, 0.0, 0.0), "arm_r": (-1.15, 0.22, 0.0),  "elbow_r": (-0.55, 0.0, 0.0), "eye_look": (0.0, -0.010), "brow_lift": 0.056, "mouth_shape": "E"},
    "caminar_puntitas":          {"torso_lean": (0.16, 0.0, 0.0),   "head_rot": (0.04, 0.0, 0.14),  "arm_l": (-0.62, -0.34, 0.0), "elbow_l": (-1.18, 0.0, 0.0), "arm_r": (-0.62, 0.34, 0.0),  "elbow_r": (-1.18, 0.0, 0.0), "eye_look": (0.026, -0.008),"brow_lift": 0.024, "mouth_shape": "F"},
    "correr_miedo":              {"torso_lean": (0.28, 0.0, 0.0),   "head_rot": (0.10, 0.0, -0.24), "arm_l": (-1.45, -0.32, 0.0), "elbow_l": (-1.15, 0.0, 0.0), "arm_r": (-1.45, 0.32, 0.0),  "elbow_r": (-1.15, 0.0, 0.0), "eye_look": (-0.028, 0.012),"brow_lift": 0.060, "mouth_shape": "D"},
    "huir_disimulado":           {"torso_lean": (0.12, -0.08, 0.0), "head_rot": (-0.04, -0.08, 0.24),"arm_l": (-0.20, 0.06, 0.0), "elbow_l": (-0.42, 0.0, 0.0), "arm_r": (-0.20, -0.06, 0.0), "elbow_r": (-0.42, 0.0, 0.0), "eye_look": (0.032, 0.0),  "brow_lift": 0.022, "mouth_shape": "A"},
    "correr_sueno":              {"torso_lean": (0.24, 0.0, 0.0),   "head_rot": (0.06, 0.06, 0.0),  "arm_l": (-1.35, -0.24, 0.0), "elbow_l": (-1.10, 0.0, 0.0), "arm_r": (-1.35, 0.24, 0.0),  "elbow_r": (-1.10, 0.0, 0.0), "eye_look": (0.0, 0.010),  "brow_lift": 0.052, "mouth_shape": "D"},
    "celebrar_prematuro":        {"torso_lean": (-0.16, 0.04, 0.0), "head_rot": (0.16, 0.08, 0.0),  "arm_l": (-1.92, -0.38, 0.0), "elbow_l": (-0.50, 0.0, 0.0), "arm_r": (-1.92, 0.38, 0.0),  "elbow_r": (-0.50, 0.0, 0.0), "eye_look": (0.0, 0.014),  "brow_lift": 0.055, "mouth_shape": "D"},
    "posar_heroico":             {"torso_lean": (-0.18, 0.0, 0.0),  "head_rot": (0.14, -0.05, 0.06),"arm_l": (-0.46, -0.48, 0.0), "elbow_l": (-1.32, 0.0, 0.0), "arm_r": (-0.46, 0.48, 0.0),  "elbow_r": (-1.32, 0.0, 0.0), "eye_look": (0.0, 0.008),  "brow_lift": 0.032, "mouth_shape": "X"},
    "explicacion_absurda":       {"torso_lean": (0.10, 0.06, 0.0),  "head_rot": (0.08, 0.14, 0.0),  "arm_l": (-1.12, -0.42, 0.0), "elbow_l": (-0.65, 0.0, 0.0), "arm_r": (-1.28, 0.44, 0.0),  "elbow_r": (-0.55, 0.0, 0.0), "eye_look": (0.0, 0.012),  "brow_lift": 0.046, "mouth_shape": "C"},
    "mirar_camara_ayuda":        {"torso_lean": (0.04, 0.06, 0.0),  "head_rot": (0.04, 0.14, 0.0),  "arm_l": (-0.56, -0.26, 0.0), "elbow_l": (-0.85, 0.0, 0.0), "arm_r": (-0.56, 0.26, 0.0),  "elbow_r": (-0.85, 0.0, 0.0), "eye_look": (0.0, 0.012),  "brow_lift": 0.050, "mouth_shape": "G"},
    "mirar_camara_decepcionado": {"torso_lean": (0.05, 0.0, 0.0),   "head_rot": (-0.08, 0.04, 0.0), "arm_l": (-0.12, 0.04, 0.0),  "elbow_l": (-0.22, 0.0, 0.0), "arm_r": (-0.12, -0.04, 0.0), "elbow_r": (-0.22, 0.0, 0.0), "eye_look": (0.0, -0.008), "brow_lift": -0.022,"mouth_shape": "X"},
    "mirar_camara_mentira":      {"torso_lean": (-0.04, -0.06, 0.0),"head_rot": (0.02, -0.14, 0.0), "arm_l": (-0.60, -0.22, 0.72),"elbow_l": (-1.15, 0.0, 0.54), "arm_r": (-0.56, 0.22, -0.72),"elbow_r": (-1.15, 0.0, -0.54),"eye_look": (0.0, 0.004),  "brow_lift": 0.044, "mouth_shape": "A"},
    "inmovil_sorpresa":          {"torso_lean": (-0.08, 0.0, 0.0),  "head_rot": (0.05, 0.0, 0.0),   "arm_l": (-0.75, -0.22, 0.0), "elbow_l": (-1.15, 0.0, 0.0), "arm_r": (-0.75, 0.22, 0.0),  "elbow_r": (-1.15, 0.0, 0.0), "eye_look": (0.0, 0.012),  "brow_lift": 0.058, "mouth_shape": "E"},
}

ALL_ACTUACIONES = {**ACTUACIONES, **ACTUACIONES_CINE, **ACTUACIONES_V3}


# -------------------- 7 PERFILES DE PERSONALIDAD CORPORAL --------------------

PERFILES_PERSONAJE = {
    "ElBrian": {
        "gesto_amp": 1.16,
        "torso_bias": (-0.04, 0.02, 0.0),   # pecho ligeramente erguido, confiado
        "head_bias": (0.03, 0.03, 0.0),
        "idle_intensity": 0.72,
        "idle_speed": 1.12,
        "firma": "manos_cintura_y_cuarta_pared",
    },
    "ElKevin": {
        "gesto_amp": 0.82,
        "torso_bias": (0.04, -0.02, 0.0),   # ligeramente contenido/prudente
        "head_bias": (-0.03, -0.05, 0.0),   # leve ladeo escéptico
        "idle_intensity": 0.58,
        "idle_speed": 0.92,
        "firma": "contenido_y_duda",
    },
    "DonaLety": {
        "gesto_amp": 0.76,
        "torso_bias": (-0.03, 0.0, 0.0),    # postura firme y serena de tendera
        "head_bias": (0.02, 0.02, 0.0),
        "idle_intensity": 0.36,
        "idle_speed": 0.72,
        "firma": "brazos_cruzados_ceja_arriba",
    },
    "DonaRosaura": {
        "gesto_amp": 1.04,
        "torso_bias": (0.02, 0.0, 0.0),     # directa y práctica
        "head_bias": (0.01, -0.03, 0.0),
        "idle_intensity": 0.52,
        "idle_speed": 0.96,
        "firma": "directa_y_sospecha",
    },
    "ElMike": {
        "gesto_amp": 1.20,
        "torso_bias": (-0.02, 0.03, 0.0),   # dinámico y deportivo
        "head_bias": (0.04, 0.04, 0.0),
        "idle_intensity": 0.85,
        "idle_speed": 1.22,
        "firma": "dinamico_deportivo",
    },
    "ElGuero": {
        "gesto_amp": 1.12,
        "torso_bias": (-0.05, 0.0, 0.0),    # competitivo, hombros abiertos
        "head_bias": (0.05, -0.04, 0.0),
        "idle_intensity": 0.70,
        "idle_speed": 1.08,
        "firma": "competitivo_retas",
    },
    "LaChayo": {
        "gesto_amp": 0.95,
        "torso_bias": (-0.04, 0.02, 0.0),   # segura y decidida
        "head_bias": (0.04, 0.05, 0.0),
        "idle_intensity": 0.54,
        "idle_speed": 1.00,
        "firma": "segura_desaprobacion",
    },
    "Ximena": {
        "gesto_amp": 0.84,
        "torso_bias": (-0.03, 0.0, 0.0),    # analitica, erguida
        "head_bias": (0.06, 0.08, 0.0),
        "idle_intensity": 0.42,
        "idle_speed": 0.92,
        "firma": "analitica_libreta",
    },
    "LaValeria": {
        "gesto_amp": 1.08,
        "torso_bias": (-0.05, 0.06, 0.0),   # vanidosa, posada
        "head_bias": (0.08, -0.07, 0.0),
        "idle_intensity": 0.65,
        "idle_speed": 1.08,
        "firma": "fresa_vanidosa",
    },
    "LaYuli": {
        "gesto_amp": 0.96,
        "torso_bias": (0.02, -0.05, 0.0),   # urbana relajada y segura
        "head_bias": (0.03, 0.06, 0.0),
        "idle_intensity": 0.56,
        "idle_speed": 0.98,
        "firma": "urbana_y2k",
    },
}

# -------------------- ACTUACIONES IRREVERENTES Y SATIRA v4.0 (+54 -> 137 TOTALES) --------------------
ACTUACIONES_V4 = {
    # Sarcasmo y desprecio (12)
    "desprecio_absoluto":    {"torso_lean": (0.03, 0.04, 0.0),  "head_rot": (0.04, 0.14, -0.18), "arm_l": (-0.50, 0.45, 0.0), "elbow_l": (-1.35, 0.0, 0.0), "arm_r": (-0.50, -0.45, 0.0), "elbow_r": (-1.35, 0.0, 0.0), "eye_look": (-0.75, -0.25), "brow_lift": -0.42, "mouth_shape": "X"},
    "decepcion_intelectual": {"torso_lean": (0.05, 0.0, 0.0),   "head_rot": (-0.12, 0.10, 0.0),  "arm_l": (-0.28, 0.14, 0.0), "elbow_l": (-0.95, 0.0, 0.0), "arm_r": (-0.62, -0.16, 0.0), "elbow_r": (-1.32, 0.0, 0.0), "eye_look": (0.0, 0.35),    "brow_lift": 0.15,  "mouth_shape": "X"},
    "sonrisa_falsa":         {"torso_lean": (-0.04, 0.0, 0.0),  "head_rot": (0.06, -0.05, 0.0),  "arm_l": (-0.18, 0.12, 0.0), "elbow_l": (-0.45, 0.0, 0.0), "arm_r": (-0.18, -0.12, 0.0), "elbow_r": (-0.45, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.55,  "mouth_shape": "C"},
    "sonrisa_superioridad":  {"torso_lean": (-0.07, 0.05, 0.0), "head_rot": (0.14, -0.12, 0.08), "arm_l": (-0.30, 0.28, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-0.30, -0.28, 0.0), "elbow_r": (-1.05, 0.0, 0.0), "eye_look": (0.20, -0.35),  "brow_lift": 0.28,  "mouth_shape": "B"},
    "ceja_lenta":            {"torso_lean": (0.0, 0.02, 0.0),   "head_rot": (0.05, 0.16, 0.0),   "arm_l": (-0.10, 0.06, 0.0), "elbow_l": (-0.20, 0.0, 0.0), "arm_r": (-0.10, -0.06, 0.0), "elbow_r": (-0.20, 0.0, 0.0), "eye_look": (0.10, 0.15),   "brow_lift": 0.85,  "mouth_shape": "X"},
    "girar_ojos":            {"torso_lean": (0.04, -0.04, 0.0), "head_rot": (0.12, -0.14, 0.05), "arm_l": (-0.45, 0.42, 0.0), "elbow_l": (-1.30, 0.0, 0.0), "arm_r": (-0.45, -0.42, 0.0), "elbow_r": (-1.30, 0.0, 0.0), "eye_look": (0.40, 0.92),   "brow_lift": 0.42,  "mouth_shape": "X"},
    "aplauso_sarcastico":    {"torso_lean": (-0.03, 0.04, 0.0), "head_rot": (0.04, 0.12, 0.0),   "arm_l": (-0.75, 0.36, 0.0), "elbow_l": (-1.15, 0.0, 0.0), "arm_r": (-0.75, -0.36, 0.0), "elbow_r": (-1.15, 0.0, 0.0), "eye_look": (0.0, -0.10),   "brow_lift": -0.25, "mouth_shape": "X"},
    "fingir_interes":        {"torso_lean": (0.09, 0.0, 0.0),   "head_rot": (-0.04, 0.18, 0.0),  "arm_l": (-0.15, 0.08, 0.0), "elbow_l": (-0.30, 0.0, 0.0), "arm_r": (-0.82, -0.18, 0.0), "elbow_r": (-1.45, 0.0, 0.0), "eye_look": (0.35, 0.25),   "brow_lift": 0.20,  "mouth_shape": "X"},
    "mirar_arriba_abajo":    {"torso_lean": (-0.05, 0.06, 0.0), "head_rot": (-0.14, 0.12, -0.06),"arm_l": (-0.28, 0.24, 0.0), "elbow_l": (-0.98, 0.0, 0.0), "arm_r": (-0.28, -0.24, 0.0), "elbow_r": (-0.98, 0.0, 0.0), "eye_look": (0.0, -0.82),   "brow_lift": -0.20, "mouth_shape": "X"},
    "suspender_incredulo":   {"torso_lean": (-0.06, 0.0, 0.0),  "head_rot": (0.02, 0.0, 0.0),    "arm_l": (-0.52, 0.12, 0.0), "elbow_l": (-0.65, 0.0, 0.0), "arm_r": (-0.52, -0.12, 0.0), "elbow_r": (-0.65, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.65,  "mouth_shape": "B"},
    "ignorar_deliberado":    {"torso_lean": (0.02, -0.06, 0.0), "head_rot": (0.04, 0.0, 0.62),   "arm_l": (-0.45, 0.42, 0.0), "elbow_l": (-1.30, 0.0, 0.0), "arm_r": (-0.45, -0.42, 0.0), "elbow_r": (-1.30, 0.0, 0.0), "eye_look": (0.80, 0.0),    "brow_lift": -0.15, "mouth_shape": "X"},
    "camara_post_estupidez": {"torso_lean": (0.0, 0.0, 0.0),    "head_rot": (0.02, 0.08, 0.0),   "arm_l": (-0.08, 0.05, 0.0), "elbow_l": (-0.12, 0.0, 0.0), "arm_r": (-0.08, -0.05, 0.0), "elbow_r": (-0.12, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": -0.35, "mouth_shape": "X"},
    # Discusiones (13)
    "reclamar_exagerado":    {"torso_lean": (0.14, 0.0, 0.0),   "head_rot": (0.12, -0.08, 0.0),  "arm_l": (-1.15, 0.25, 0.0), "elbow_l": (-0.55, 0.0, 0.0), "arm_r": (-1.18, -0.25, 0.0), "elbow_r": (-0.55, 0.0, 0.0), "eye_look": (0.0, 0.15),    "brow_lift": -0.82, "mouth_shape": "D"},
    "interrumpir":           {"torso_lean": (0.10, 0.0, 0.0),   "head_rot": (0.06, 0.0, 0.0),    "arm_l": (-0.25, 0.10, 0.0), "elbow_l": (-0.45, 0.0, 0.0), "arm_r": (-1.30, -0.12, 0.0), "elbow_r": (-0.30, 0.0, 0.0), "eye_look": (0.0, 0.10),    "brow_lift": 0.40,  "mouth_shape": "C"},
    "discutir_manos":        {"torso_lean": (0.08, 0.04, 0.0),  "head_rot": (0.04, 0.10, -0.06), "arm_l": (-0.85, 0.22, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-0.92, -0.22, 0.0), "elbow_r": (-0.95, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": -0.50, "mouth_shape": "C"},
    "senalar_acusatorio":    {"torso_lean": (0.12, 0.0, 0.0),   "head_rot": (-0.04, 0.0, 0.0),   "arm_l": (-0.30, 0.26, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-1.45, -0.06, 0.0), "elbow_r": (-0.08, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": -0.78, "mouth_shape": "D"},
    "defender_mentira":      {"torso_lean": (-0.06, 0.0, 0.0),  "head_rot": (0.10, 0.12, 0.08),  "arm_l": (-0.65, 0.35, 0.0), "elbow_l": (-0.75, 0.0, 0.0), "arm_r": (-0.65, -0.35, 0.0), "elbow_r": (-0.75, 0.0, 0.0), "eye_look": (0.35, 0.20),   "brow_lift": 0.62,  "mouth_shape": "C"},
    "perder_discusion":      {"torso_lean": (0.14, 0.0, 0.0),   "head_rot": (-0.24, 0.12, 0.0),  "arm_l": (-0.06, 0.08, 0.0), "elbow_l": (-0.12, 0.0, 0.0), "arm_r": (-0.06, -0.08, 0.0), "elbow_r": (-0.12, 0.0, 0.0), "eye_look": (0.0, -0.60),   "brow_lift": 0.30,  "mouth_shape": "X"},
    "fingir_indignacion":    {"torso_lean": (-0.10, 0.0, 0.0),  "head_rot": (0.16, -0.14, 0.0),  "arm_l": (-0.78, 0.28, 0.0), "elbow_l": (-1.28, 0.0, 0.0), "arm_r": (-0.88, -0.22, 0.0), "elbow_r": (-0.50, 0.0, 0.0), "eye_look": (-0.20, 0.30),  "brow_lift": 0.72,  "mouth_shape": "E"},
    "hacerse_victima":       {"torso_lean": (0.12, 0.06, 0.0),  "head_rot": (-0.10, 0.22, 0.0),  "arm_l": (-0.75, 0.35, 0.0), "elbow_l": (-1.30, 0.0, 0.0), "arm_r": (-0.75, -0.35, 0.0), "elbow_r": (-1.30, 0.0, 0.0), "eye_look": (0.0, 0.45),    "brow_lift": 0.68,  "mouth_shape": "F"},
    "arrepentimiento_falso": {"torso_lean": (0.08, 0.0, 0.0),   "head_rot": (-0.14, -0.10, 0.0), "arm_l": (-0.55, 0.30, 0.0), "elbow_l": (-1.20, 0.0, 0.0), "arm_r": (-0.55, -0.30, 0.0), "elbow_r": (-1.20, 0.0, 0.0), "eye_look": (0.55, 0.15),   "brow_lift": 0.48,  "mouth_shape": "B"},
    "pedir_explicaciones":   {"torso_lean": (0.06, 0.0, 0.0),   "head_rot": (0.04, 0.12, 0.0),   "arm_l": (-0.58, 0.45, 0.0), "elbow_l": (-0.82, 0.0, 0.0), "arm_r": (-0.58, -0.45, 0.0), "elbow_r": (-0.82, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.50,  "mouth_shape": "C"},
    "alejarse_indignado":    {"torso_lean": (-0.06, 0.0, 0.0),  "head_rot": (0.14, 0.0, -0.40),  "arm_l": (-0.20, 0.14, 0.0), "elbow_l": (-0.40, 0.0, 0.0), "arm_r": (-0.20, -0.14, 0.0), "elbow_r": (-0.40, 0.0, 0.0), "eye_look": (-0.65, 0.10),  "brow_lift": -0.60, "mouth_shape": "X"},
    "regresar_a_discutir":   {"torso_lean": (0.16, 0.0, 0.0),   "head_rot": (0.08, 0.0, 0.25),   "arm_l": (-0.30, 0.15, 0.0), "elbow_l": (-0.40, 0.0, 0.0), "arm_r": (-1.42, -0.10, 0.0), "elbow_r": (-0.12, 0.0, 0.0), "eye_look": (0.20, 0.0),    "brow_lift": -0.80, "mouth_shape": "D"},
    # Humor absurdo (11)
    "inmovil_absoluto":      {"torso_lean": (0.0, 0.0, 0.0),    "head_rot": (0.0, 0.0, 0.0),     "arm_l": (0.0, 0.04, 0.0),   "elbow_l": (0.0, 0.0, 0.0),   "arm_r": (0.0, -0.04, 0.0),   "elbow_r": (0.0, 0.0, 0.0),   "eye_look": (0.0, 0.0),     "brow_lift": 0.0,   "mouth_shape": "X"},
    "reaccion_tardia":       {"torso_lean": (-0.08, 0.0, 0.0),  "head_rot": (0.10, 0.16, 0.0),   "arm_l": (-0.38, 0.20, 0.0), "elbow_l": (-0.70, 0.0, 0.0), "arm_r": (-0.38, -0.20, 0.0), "elbow_r": (-0.70, 0.0, 0.0), "eye_look": (0.0, 0.25),    "brow_lift": 0.85,  "mouth_shape": "E"},
    "ignorar_caos":          {"torso_lean": (0.02, 0.0, 0.0),   "head_rot": (-0.04, 0.04, 0.0),  "arm_l": (-0.20, 0.08, 0.0), "elbow_l": (-0.42, 0.0, 0.0), "arm_r": (-0.20, -0.08, 0.0), "elbow_r": (-0.42, 0.0, 0.0), "eye_look": (0.0, -0.20),   "brow_lift": 0.0,   "mouth_shape": "X"},
    "mirar_objeto_confundido":{"torso_lean": (0.10, 0.0, 0.0),  "head_rot": (-0.18, 0.26, 0.0),  "arm_l": (-0.15, 0.08, 0.0), "elbow_l": (-0.30, 0.0, 0.0), "arm_r": (-0.72, -0.10, 0.0), "elbow_r": (-1.12, 0.0, 0.0), "eye_look": (0.10, -0.55),  "brow_lift": 0.40,  "mouth_shape": "F"},
    "fingir_nada_paso":      {"torso_lean": (-0.02, 0.0, 0.0),  "head_rot": (0.18, 0.10, 0.22),  "arm_l": (0.18, 0.10, 0.0),  "elbow_l": (-0.65, 0.0, 0.0), "arm_r": (0.18, -0.10, 0.0),  "elbow_r": (-0.65, 0.0, 0.0), "eye_look": (0.40, 0.65),   "brow_lift": 0.20,  "mouth_shape": "F"},
    "esconder_objeto_torpe": {"torso_lean": (0.06, -0.08, 0.0), "head_rot": (0.04, 0.12, -0.12), "arm_l": (0.35, 0.18, 0.0),  "elbow_l": (-1.15, 0.0, 0.0), "arm_r": (0.42, -0.18, 0.0),  "elbow_r": (-1.20, 0.0, 0.0), "eye_look": (-0.45, 0.20),  "brow_lift": 0.52,  "mouth_shape": "C"},
    "disimular_mirando_cielo":{"torso_lean": (-0.06, 0.0, 0.0), "head_rot": (0.36, 0.12, 0.0),   "arm_l": (0.12, 0.10, 0.0),  "elbow_l": (-0.50, 0.0, 0.0), "arm_r": (0.12, -0.10, 0.0),  "elbow_r": (-0.50, 0.0, 0.0), "eye_look": (0.0, 0.90),    "brow_lift": 0.28,  "mouth_shape": "F"},
    "recuperar_dignidad":    {"torso_lean": (-0.10, 0.0, 0.0),  "head_rot": (0.14, 0.0, 0.0),    "arm_l": (-0.36, 0.24, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-0.36, -0.24, 0.0), "elbow_r": (-1.05, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.15,  "mouth_shape": "X"},
    "salir_lento_cuadro":    {"torso_lean": (0.04, 0.06, 0.0),  "head_rot": (0.0, 0.06, -0.35),  "arm_l": (-0.12, 0.08, 0.0), "elbow_l": (-0.25, 0.0, 0.0), "arm_r": (-0.12, -0.08, 0.0), "elbow_r": (-0.25, 0.0, 0.0), "eye_look": (-0.50, 0.0),   "brow_lift": 0.20,  "mouth_shape": "X"},
    # Humor fisico caricaturesco (10 — sin gore)
    "tropezar_comico":       {"torso_lean": (0.48, 0.14, 0.0),  "head_rot": (0.20, -0.18, 0.0),  "arm_l": (-1.45, 0.55, 0.0), "elbow_l": (-0.35, 0.0, 0.0), "arm_r": (-1.20, -0.55, 0.0), "elbow_r": (-0.35, 0.0, 0.0), "eye_look": (0.0, -0.60),   "brow_lift": 0.90,  "mouth_shape": "E"},
    "resbalar_comico":       {"torso_lean": (-0.42, -0.15, 0.0),"head_rot": (-0.18, 0.20, 0.0),  "arm_l": (-1.65, 0.65, 0.0), "elbow_l": (-0.25, 0.0, 0.0), "arm_r": (-1.65, -0.65, 0.0), "elbow_r": (-0.25, 0.0, 0.0), "eye_look": (0.0, 0.65),    "brow_lift": 0.95,  "mouth_shape": "D"},
    "caer_estilizado":       {"torso_lean": (-0.75, 0.0, 0.0),  "head_rot": (0.22, 0.24, 0.0),   "arm_l": (-1.20, 0.70, 0.0), "elbow_l": (-0.40, 0.0, 0.0), "arm_r": (-1.20, -0.70, 0.0), "elbow_r": (-0.40, 0.0, 0.0), "eye_look": (0.30, 0.45),   "brow_lift": 0.80,  "mouth_shape": "E"},
    "balonazo_comico":       {"torso_lean": (-0.32, 0.12, 0.0), "head_rot": (0.38, -0.22, 0.18), "arm_l": (-0.95, 0.48, 0.0), "elbow_l": (-0.65, 0.0, 0.0), "arm_r": (-0.95, -0.48, 0.0), "elbow_r": (-0.65, 0.0, 0.0), "eye_look": (0.0, 0.80),    "brow_lift": 0.92,  "mouth_shape": "E"},
    "chocar_puerta":         {"torso_lean": (-0.22, 0.0, 0.0),  "head_rot": (0.28, 0.0, 0.0),    "arm_l": (-1.15, 0.18, 0.0), "elbow_l": (-1.45, 0.0, 0.0), "arm_r": (-1.15, -0.18, 0.0), "elbow_r": (-1.45, 0.0, 0.0), "eye_look": (0.0, 0.50),    "brow_lift": -0.60, "mouth_shape": "F"},
    "esquivar_objeto":       {"torso_lean": (0.28, -0.32, 0.0), "head_rot": (-0.12, -0.26, 0.0), "arm_l": (-1.10, 0.35, 0.0), "elbow_l": (-1.20, 0.0, 0.0), "arm_r": (-1.10, -0.35, 0.0), "elbow_r": (-1.20, 0.0, 0.0), "eye_look": (0.60, 0.35),   "brow_lift": 0.78,  "mouth_shape": "E"},
    "aturdido_comico":       {"torso_lean": (0.08, 0.18, 0.0),  "head_rot": (-0.10, 0.30, 0.0),  "arm_l": (-0.22, 0.22, 0.0), "elbow_l": (-0.45, 0.0, 0.0), "arm_r": (-0.22, -0.22, 0.0), "elbow_r": (-0.45, 0.0, 0.0), "eye_look": (-0.40, 0.50),  "brow_lift": 0.45,  "mouth_shape": "F"},
    "recuperarse_exagerado": {"torso_lean": (-0.14, 0.0, 0.0),  "head_rot": (0.16, 0.0, 0.0),    "arm_l": (-1.85, 0.35, 0.0), "elbow_l": (-0.20, 0.0, 0.0), "arm_r": (-1.85, -0.35, 0.0), "elbow_r": (-0.20, 0.0, 0.0), "eye_look": (0.0, 0.15),    "brow_lift": 0.50,  "mouth_shape": "D"},
    # Especiales de personajes (Mike, Guero, Ximena, Chayo, Valeria, Politico — 8)
    "reclamar_penal":        {"torso_lean": (0.14, 0.0, 0.0),   "head_rot": (0.10, -0.10, 0.0),  "arm_l": (-1.35, 0.42, 0.0), "elbow_l": (-0.40, 0.0, 0.0), "arm_r": (-1.35, -0.42, 0.0), "elbow_r": (-0.40, 0.0, 0.0), "eye_look": (0.0, 0.10),    "brow_lift": -0.85, "mouth_shape": "D"},
    "fingir_lesion":         {"torso_lean": (0.42, 0.12, 0.0),  "head_rot": (0.20, -0.18, 0.0),  "arm_l": (-0.85, 0.18, 0.0), "elbow_l": (-0.85, 0.0, 0.0), "arm_r": (-0.85, -0.18, 0.0), "elbow_r": (-0.85, 0.0, 0.0), "eye_look": (0.0, 0.70),    "brow_lift": 0.85,  "mouth_shape": "D"},
    "reparar_con_cinta":     {"torso_lean": (0.22, 0.0, 0.0),   "head_rot": (-0.18, 0.14, 0.0),  "arm_l": (-0.95, 0.25, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-1.05, -0.25, 0.0), "elbow_r": (-1.15, 0.0, 0.0), "eye_look": (0.0, -0.55),   "brow_lift": -0.15, "mouth_shape": "B"},
    "revisar_libreta":       {"torso_lean": (0.06, 0.0, 0.0),   "head_rot": (-0.16, 0.08, 0.0),  "arm_l": (-0.52, 0.20, 0.0), "elbow_l": (-1.15, 0.0, 0.0), "arm_r": (-0.68, -0.22, 0.0), "elbow_r": (-1.28, 0.0, 0.0), "eye_look": (-0.15, -0.55), "brow_lift": 0.22,  "mouth_shape": "X"},
    "mirar_sobre_lentes":    {"torso_lean": (0.05, 0.0, 0.0),   "head_rot": (-0.22, 0.06, 0.0),  "arm_l": (-0.42, 0.18, 0.0), "elbow_l": (-1.08, 0.0, 0.0), "arm_r": (-0.20, -0.12, 0.0), "elbow_r": (-0.45, 0.0, 0.0), "eye_look": (0.0, 0.65),    "brow_lift": 0.55,  "mouth_shape": "X"},
    "organizar_cooperacion": {"torso_lean": (-0.04, 0.0, 0.0),  "head_rot": (0.06, 0.0, 0.0),    "arm_l": (-0.55, 0.22, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-1.28, -0.18, 0.0), "elbow_r": (-0.42, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.35,  "mouth_shape": "C"},
    "acomodar_cabello_selfie":{"torso_lean": (-0.06, 0.08, 0.0),"head_rot": (0.08, -0.18, 0.06), "arm_l": (-1.45, 0.32, 0.0), "elbow_l": (-1.35, 0.0, 0.0), "arm_r": (-1.25, -0.22, 0.0), "elbow_r": (-0.55, 0.0, 0.0), "eye_look": (0.15, 0.10),   "brow_lift": 0.38,  "mouth_shape": "F"},
    "discurso_politico":     {"torso_lean": (-0.08, 0.0, 0.0),  "head_rot": (0.12, 0.06, 0.0),   "arm_l": (-0.82, 0.38, 0.0), "elbow_l": (-0.78, 0.0, 0.0), "arm_r": (-1.38, -0.28, 0.0), "elbow_r": (-0.35, 0.0, 0.0), "eye_look": (0.0, 0.10),    "brow_lift": 0.55,  "mouth_shape": "D"},
    "posar_foto_politico":   {"torso_lean": (-0.06, 0.04, 0.0), "head_rot": (0.08, -0.06, 0.0),  "arm_l": (-0.32, 0.24, 0.0), "elbow_l": (-1.05, 0.0, 0.0), "arm_r": (-1.52, -0.25, 0.0), "elbow_r": (-0.42, 0.0, 0.0), "eye_look": (0.0, 0.0),     "brow_lift": 0.65,  "mouth_shape": "C"},
}
# Calibrar brow_lift y eye_look de ACTUACIONES_V4 a metros fisicos de rig_vivo (±0.035 m / ±0.030 m)
for _v4_p in ACTUACIONES_V4.values():
    _v4_p["brow_lift"] = round(_v4_p["brow_lift"] * 0.036, 4)
    _v4_p["eye_look"] = (round(_v4_p["eye_look"][0] * 0.030, 4), round(_v4_p["eye_look"][1] * 0.022, 4))
ALL_ACTUACIONES.update(ACTUACIONES_V4)


# -------------------- UTILIDADES DE CURVA Y MEZCLA DE POSES --------------------

def smoothstep(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def _lerp_vec(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))


def get_pose_dict(emocion: str, intensidad: float = 1.0, direccion: float = 0.0, perfil: str | None = None) -> dict:
    """Construye una pose completa aplicando intensidad, dirección (-1..+1) y perfil corporal."""
    base = ALL_ACTUACIONES.get(emocion, ACTUACIONES["mirada_camara"])
    pf = PERFILES_PERSONAJE.get(perfil, {}) if perfil else {}
    if perfil and not pf:
        try:
            import personalidades as _pers
            mods = _pers.get_acting_modifiers(perfil)
            pf = {"gesto_amp": mods.get("intensidad_corporal", 1.0), "idle_intensity": mods.get("idle_intensity", 0.55), "idle_speed": 1.0}
        except Exception:
            pf = {}
    amp = max(0.0, min(1.5, float(intensidad) * pf.get("gesto_amp", 1.0)))
    tb = pf.get("torso_bias", (0.0, 0.0, 0.0))
    hb = pf.get("head_bias", (0.0, 0.0, 0.0))

    def _sc3(v, bias=(0.0, 0.0, 0.0)):
        return (v[0] * amp + bias[0], v[1] * amp + bias[1], v[2] * amp + bias[2])

    hr = list(_sc3(base["head_rot"], hb))
    tl = list(_sc3(base["torso_lean"], tb))
    if direccion != 0.0:
        hr[2] += 0.18 * direccion
        tl[1] += 0.04 * direccion

    return {
        "torso_lean": tuple(tl),
        "head_rot": tuple(hr),
        "arm_l": _sc3(base["arm_l"]),
        "elbow_l": _sc3(base["elbow_l"]),
        "arm_r": _sc3(base["arm_r"]),
        "elbow_r": _sc3(base["elbow_r"]),
        "eye_look": (base["eye_look"][0] * amp, base["eye_look"][1] * amp),
        "brow_lift": base["brow_lift"] * amp,
        "blink": base.get("blink", False),
        "mouth_shape": base.get("mouth_shape", "X"),
        "idle_intensity": pf.get("idle_intensity", 0.55),
        "idle_speed": pf.get("idle_speed", 1.0),
    }


def blend_poses(pose_a: dict, pose_b: dict, u: float, style: str = "smooth") -> dict:
    """
    Mezcla suavemente dos poses corporales.
    style:
      - 'smooth'     : curva cúbica smoothstep (natural, sin rigidez)
      - 'comic_snap' : aceleración rápida al final para remates cómicos
      - 'overshoot'  : ligero rebote orgánico (anticipa y asienta)
    """
    u = max(0.0, min(1.0, float(u)))
    if style == "comic_snap":
        k = u * u * u
    elif style == "overshoot":
        # Pequeño overshoot controlado del 8% cerca de u=0.82
        k = smoothstep(u) + math.sin(u * math.pi) * 0.08 * (u - 0.35)
    else:
        k = smoothstep(u)

    return {
        "torso_lean": _lerp_vec(pose_a["torso_lean"], pose_b["torso_lean"], k),
        "head_rot": _lerp_vec(pose_a["head_rot"], pose_b["head_rot"], k),
        "arm_l": _lerp_vec(pose_a["arm_l"], pose_b["arm_l"], k),
        "elbow_l": _lerp_vec(pose_a["elbow_l"], pose_b["elbow_l"], k),
        "arm_r": _lerp_vec(pose_a["arm_r"], pose_b["arm_r"], k),
        "elbow_r": _lerp_vec(pose_a["elbow_r"], pose_b["elbow_r"], k),
        "eye_look": _lerp_vec(pose_a["eye_look"], pose_b["eye_look"], k),
        "brow_lift": pose_a["brow_lift"] + (pose_b["brow_lift"] - pose_a["brow_lift"]) * k,
        "blink": pose_b.get("blink", False) if u > 0.5 else pose_a.get("blink", False),
        "mouth_shape": pose_b.get("mouth_shape", "X") if u > 0.5 else pose_a.get("mouth_shape", "X"),
        "idle_intensity": pose_a.get("idle_intensity", 0.5) + (pose_b.get("idle_intensity", 0.5) - pose_a.get("idle_intensity", 0.5)) * u,
        "idle_speed": pose_a.get("idle_speed", 1.0),
    }


def gesture_envelope(u: float, anticipation: float = 0.16, hold_end: float = 0.78) -> float:
    """
    Devuelve un factor de envolvente para un gesto con:
      - Anticipación suave negativa en [0, anticipation]
      - Ataque a pico 1.0 y sostenido en [anticipation, hold_end]
      - Recuperación suave en [hold_end, 1.0]
    """
    u = max(0.0, min(1.0, float(u)))
    if u < anticipation and anticipation > 0.0:
        a = u / anticipation
        return -0.14 * math.sin(a * math.pi)
    if u < hold_end:
        atk = min(1.0, (u - anticipation) / max(0.08, (hold_end - anticipation) * 0.45))
        return smoothstep(atk)
    rec = (u - hold_end) / max(0.05, 1.0 - hold_end)
    return 1.0 - 0.35 * smoothstep(rec)


# -------------------- APLICACIÓN DE ACTUACIÓN Y TRANSICIONES --------------------

def apply_acting(rig, frame, loc, yaw, emocion="mirada_camara", breath_t=0.0,
                 seated=False, mouth_override=None, blink_override=None,
                 arm_l_override=None, arm_r_override=None, elbow_l_override=None, elbow_r_override=None,
                 eye_look_override=None, brow_lift_override=None, head_rot_override=None,
                 intensidad=1.0, direccion=0.0, perfil=None,
                 look_target=None, head_follow=0.0,
                 idle_intensity=None, auto_blink=False,
                 walk_phase=0.0, walk_amp=0.0):
    """Aplica cualquiera de las actuaciones (17 base + 16 cinematográficas) con perfil, mirada 3D y reposo orgánico."""
    if perfil is None and rig["root"].name in PERFILES_PERSONAJE:
        perfil_use = None  # mantiene comportamiento exacto en llamadas viejas salvo si se solicita o usa idle
    else:
        perfil_use = perfil

    p = get_pose_dict(emocion, intensidad=intensidad, direccion=direccion, perfil=perfil_use)
    blink = p.get("blink", False) if blink_override is None else blink_override
    mouth = p.get("mouth_shape", "X") if mouth_override is None else mouth_override
    eye_look = p["eye_look"] if eye_look_override is None else eye_look_override
    brow_lift = p["brow_lift"] if brow_lift_override is None else brow_lift_override
    head_rot = p["head_rot"] if head_rot_override is None else head_rot_override
    idl = 0.0 if idle_intensity is None else idle_intensity

    rig_vivo.apply_living_frame(
        rig, frame, loc, yaw,
        breath_t=breath_t,
        torso_lean=p["torso_lean"],
        head_rot=head_rot,
        walk_phase=walk_phase,
        walk_amp=walk_amp,
        arm_l=arm_l_override if arm_l_override is not None else p["arm_l"],
        arm_r=arm_r_override if arm_r_override is not None else p["arm_r"],
        elbow_l=elbow_l_override if elbow_l_override is not None else p["elbow_l"],
        elbow_r=elbow_r_override if elbow_r_override is not None else p["elbow_r"],
        seated=seated,
        eye_look=eye_look,
        look_target=look_target,
        head_follow=head_follow,
        blink=blink,
        auto_blink=auto_blink,
        brow_lift=brow_lift,
        mouth_shape=mouth,
        idle_intensity=idl,
        idle_speed=p.get("idle_speed", 1.0),
    )


def apply_acting_transition(
    rig, frame, loc, yaw,
    emocion_from: str, emocion_to: str, u: float,
    breath_t: float = 0.0, style: str = "smooth",
    perfil: str | None = None, intensidad: float = 1.0, direccion: float = 0.0,
    seated: bool = False, look_target=None, head_follow: float = 0.25,
    idle_intensity: float = 0.55, auto_blink: bool = True,
    blink_override=None, mouth_override="X",
    arm_l_override=None, arm_r_override=None, elbow_l_override=None, elbow_r_override=None,
    walk_phase: float = 0.0, walk_amp: float = 0.0,
):
    """Transiciona suavemente de `emocion_from` a `emocion_to` en u ∈ [0, 1] evitando cambios bruscos."""
    pa = get_pose_dict(emocion_from, intensidad=intensidad, direccion=direccion, perfil=perfil)
    pb = get_pose_dict(emocion_to, intensidad=intensidad, direccion=direccion, perfil=perfil)
    p = blend_poses(pa, pb, u, style=style)
    blink = p.get("blink", False) if blink_override is None else blink_override
    mouth = p.get("mouth_shape", "X") if mouth_override is None else mouth_override

    rig_vivo.apply_living_frame(
        rig, frame, loc, yaw,
        breath_t=breath_t,
        torso_lean=p["torso_lean"],
        head_rot=p["head_rot"],
        walk_phase=walk_phase,
        walk_amp=walk_amp,
        arm_l=arm_l_override if arm_l_override is not None else p["arm_l"],
        arm_r=arm_r_override if arm_r_override is not None else p["arm_r"],
        elbow_l=elbow_l_override if elbow_l_override is not None else p["elbow_l"],
        elbow_r=elbow_r_override if elbow_r_override is not None else p["elbow_r"],
        seated=seated,
        eye_look=p["eye_look"],
        look_target=look_target,
        head_follow=head_follow,
        blink=blink,
        auto_blink=auto_blink,
        brow_lift=p["brow_lift"],
        mouth_shape=mouth,
        idle_intensity=idle_intensity,
        idle_speed=p.get("idle_speed", 1.0),
    )


# -------------------- REACCIONES SECUENCIALES INTENCIONADAS DE OYENTE --------------------

def apply_listener_reaction(
    rig, frame, loc, yaw, t,
    glance_target_x=0.032, seated=False,
    speaker_target=None, object_target=None,
    perfil=None, delay_s: float = 0.0,
    sequence=None, idle_intensity: float = 0.55,
):
    """
    Mantiene vivo al personaje que ESCUCHA con reacciones con intención y retraso individual.

    - Modo simple (compatible con v1): sin `sequence`, realiza escucha + parpadeo + vistazo de reojo.
    - Modo secuencial intencionado: pasar `sequence`, lista ordenada de tuplas
      `(tiempo_s, accion)` donde `accion` puede ser:
        'escuchar', 'levantar_ceja', 'mirar_objeto', 'regresar_mirada',
        'cruzar_brazos', 'incredulidad', 'duda', 'sospecha', 'preocupacion'
      Ejemplo para Kevin escuchando a Brian:
        sequence=[
            (0.0, "escuchar"),
            (0.8, "levantar_ceja"),
            (1.4, "mirar_objeto"),
            (2.2, "regresar_mirada"),
            (2.6, "cruzar_brazos"),
            (3.1, "incredulidad"),
        ]
    """
    if sequence is None:
        cycle = (t % 4.5) / 4.5
        if 0.25 <= cycle <= 0.55:
            ex = glance_target_x
            hz = 0.14 if glance_target_x > 0 else -0.14
            brow = 0.025
        else:
            ex = 0.0
            hz = 0.0
            brow = 0.005
        blink = (frame % 78 in (22, 23, 24))
        rig_vivo.apply_living_frame(
            rig, frame, loc, yaw,
            breath_t=t,
            head_rot=(0.02 * math.sin(t * 1.4), 0.0, hz),
            eye_look=(ex, 0.0),
            look_target=speaker_target if (speaker_target is not None and ex == 0.0) else None,
            head_follow=0.18,
            blink=blink,
            brow_lift=brow,
            seated=seated,
            mouth_shape="X",
            idle_intensity=idle_intensity,
        )
        return

    # Modo secuencial con transiciones suaves de 0.40 s entre etapas y retraso individual `delay_s`
    te = max(0.0, t - delay_s)
    seq = sorted(sequence, key=lambda x: x[0])

    # Mapeo de acción de oyente -> (emocion, objetivo_mirada)
    def _map_step(step_name):
        if step_name == "escuchar":
            return "escuchar_atento", speaker_target
        if step_name == "levantar_ceja":
            return "dudar_explicacion", speaker_target
        if step_name == "mirar_objeto":
            return "escuchar_atento", (object_target if object_target is not None else speaker_target)
        if step_name == "regresar_mirada":
            return "escuchar_atento", speaker_target
        if step_name == "cruzar_brazos":
            return "brazos_cruzados", speaker_target
        if step_name == "duda":
            return "dudar_explicacion", speaker_target
        return step_name, speaker_target

    cur_idx = 0
    for i, (ts, _) in enumerate(seq):
        if te >= ts:
            cur_idx = i

    t_cur, act_cur = seq[cur_idx]
    emo_cur, tgt_cur = _map_step(act_cur)
    if cur_idx > 0:
        _, act_prev = seq[cur_idx - 1]
        emo_prev, tgt_prev = _map_step(act_prev)
        trans_dur = 0.42
        u = min(1.0, (te - t_cur) / trans_dur)
    else:
        emo_prev, tgt_prev = emo_cur, tgt_cur
        u = 1.0

    # Elegir objetivo de mirada coherente
    tgt_use = tgt_cur if u >= 0.35 else tgt_prev

    apply_acting_transition(
        rig, frame, loc, yaw,
        emocion_from=emo_prev, emocion_to=emo_cur, u=u,
        breath_t=t, style="smooth", perfil=perfil,
        seated=seated, look_target=tgt_use, head_follow=0.28,
        idle_intensity=idle_intensity, auto_blink=True,
        mouth_override="X",
    )
