"""
Generador parametrico de personajes incidentales y multitudes sin clones v4.0 para "El Brian".
Soporta 17 roles de un solo episodio:
  vecino, cliente, estudiante, maestro, conductor, reportero, funcionario, manifestante,
  comerciante, oficinista, turista, influencer, deportista, arbitro, trabajador, publico, fotografo.

Todos se construyen sobre bn5.make_person + rig_vivo.py v2.1 (estilo low-poly/mid-poly facetado,
cabello 360, gorras completas, mangas articuladas) evitando clones dentro de una misma toma,
y pueden promoverse a recurrentes con `promover_a_recurrente()`.
"""

import json
import random
from pathlib import Path
import bpy
import build_nuevos_5 as bn5
import rig_vivo
import props_v4

ROLES_INCIDENTALES = {
    "vecino":       {"shirt_pal": [(0.22,0.56,0.78),(0.82,0.34,0.22),(0.30,0.62,0.34),(0.76,0.52,0.18)], "pants": (0.20,0.26,0.40), "scale_r": (0.94, 1.12), "prop": None},
    "cliente":      {"shirt_pal": [(0.74,0.28,0.48),(0.24,0.48,0.74),(0.88,0.66,0.20)], "pants": (0.22,0.24,0.28), "scale_r": (0.92, 1.10), "prop": "bolsa_mandado"},
    "estudiante":   {"shirt_pal": [(0.06,0.32,0.16),(0.20,0.46,0.78),(0.92,0.92,0.90)], "pants": (0.30,0.32,0.36), "scale_r": (0.82, 0.96), "prop": "mochila"},
    "maestro":      {"shirt_pal": [(0.76,0.82,0.90),(0.88,0.84,0.72)], "pants": (0.22,0.22,0.26), "scale_r": (1.02, 1.12), "prop": "carpeta"},
    "conductor":    {"shirt_pal": [(0.34,0.54,0.76),(0.90,0.90,0.88)], "pants": (0.18,0.20,0.24), "scale_r": (1.04, 1.14), "prop": None, "cap": True},
    "reportero":    {"shirt_pal": [(0.16,0.22,0.38),(0.68,0.14,0.20),(0.20,0.46,0.62)], "pants": (0.14,0.15,0.18), "scale_r": (1.00, 1.12), "prop": "microfono"},
    "fotografo":    {"shirt_pal": [(0.24,0.26,0.28),(0.46,0.40,0.28)], "pants": (0.22,0.22,0.24), "scale_r": (1.00, 1.12), "prop": "celular", "cap": True},
    "funcionario":  {"shirt_pal": [(0.12,0.16,0.28),(0.22,0.22,0.26),(0.42,0.14,0.56)], "pants": (0.10,0.12,0.18), "scale_r": (1.04, 1.14), "prop": "carpeta"},
    "manifestante": {"shirt_pal": [(0.86,0.22,0.18),(0.94,0.72,0.14),(0.18,0.58,0.32)], "pants": (0.20,0.28,0.44), "scale_r": (0.94, 1.12), "prop": "cartulina"},
    "comerciante":  {"shirt_pal": [(0.92,0.46,0.16),(0.20,0.62,0.42),(0.86,0.24,0.46)], "pants": (0.24,0.22,0.20), "scale_r": (0.96, 1.12), "prop": None, "cap": True},
    "oficinista":   {"shirt_pal": [(0.82,0.88,0.94),(0.94,0.94,0.92)], "pants": (0.16,0.18,0.22), "scale_r": (0.98, 1.12), "prop": "portafolio"},
    "turista":      {"shirt_pal": [(0.96,0.52,0.22),(0.22,0.76,0.74),(0.96,0.82,0.22)], "pants": (0.72,0.66,0.52), "scale_r": (1.02, 1.15), "prop": "celular"},
    "influencer":   {"shirt_pal": [(0.92,0.38,0.66),(0.14,0.14,0.16),(0.56,0.38,0.86)], "pants": (0.18,0.18,0.22), "scale_r": (0.98, 1.10), "prop": "celular"},
    "deportista":   {"shirt_pal": [(0.14,0.64,0.28),(0.86,0.18,0.18),(0.16,0.42,0.84)], "pants": (0.12,0.12,0.15), "scale_r": (1.00, 1.14), "prop": "botella_agua"},
    "arbitro":      {"shirt_pal": [(0.10,0.10,0.12),(0.96,0.84,0.14)], "pants": (0.08,0.08,0.10), "scale_r": (1.02, 1.12), "prop": "silbato"},
    "trabajador":   {"shirt_pal": [(0.96,0.48,0.08),(0.94,0.82,0.12)], "pants": (0.20,0.28,0.44), "scale_r": (1.02, 1.14), "prop": "escoba", "cap": True},
    "publico":      {"shirt_pal": [(0.82,0.26,0.24),(0.20,0.50,0.82),(0.24,0.66,0.36),(0.88,0.64,0.18),(0.62,0.30,0.72)], "pants": (0.22,0.26,0.36), "scale_r": (0.92, 1.12), "prop": None},
}

_SKINS = [
    (0.46, 0.29, 0.18, 1.0), (0.54, 0.35, 0.22, 1.0), (0.60, 0.40, 0.26, 1.0),
    (0.68, 0.48, 0.34, 1.0), (0.76, 0.56, 0.42, 1.0),
]
_HAIRS = [
    (0.08, 0.07, 0.07, 1.0), (0.16, 0.11, 0.08, 1.0), (0.28, 0.18, 0.11, 1.0),
    (0.56, 0.54, 0.52, 1.0), (0.12, 0.10, 0.09, 1.0),
]


def generar_incidental(rol: str = "vecino", idx: int = 1, loc=(0, 0, 0), seed: int = 100, do_rig: bool = True, with_prop: bool = True):
    """Genera un personaje incidental unico (sin clones) y devuelve `(rig_o_root, metadata_spec)`."""
    if rol not in ROLES_INCIDENTALES:
        raise ValueError(f"Rol incidental desconocido: '{rol}'. Opciones: {list(ROLES_INCIDENTALES)}")
    rng = random.Random(seed + idx * 7919)
    cfg = ROLES_INCIDENTALES[rol]
    name = f"Inc_{rol}_{idx:02d}"
    scale = round(rng.uniform(*cfg["scale_r"]), 2)
    wx = round(rng.uniform(0.92, 1.14), 2)
    skin = _SKINS[(idx + rng.randint(0, 4)) % len(_SKINS)]
    hair = _HAIRS[(idx * 2 + rng.randint(0, 4)) % len(_HAIRS)]
    sh_base = cfg["shirt_pal"][idx % len(cfg["shirt_pal"])]
    shirt = (min(1.0, sh_base[0] * rng.uniform(0.88, 1.12)), min(1.0, sh_base[1] * rng.uniform(0.88, 1.12)), min(1.0, sh_base[2] * rng.uniform(0.88, 1.12)), 1.0)
    pa = cfg["pants"]
    pants = (pa[0], pa[1], pa[2], 1.0)
    shoe = (rng.uniform(0.10, 0.35), rng.uniform(0.10, 0.30), rng.uniform(0.10, 0.32), 1.0)

    is_fem = (idx % 2 == 1) and rol not in ("trabajador", "conductor", "arbitro")
    has_cap = bool(cfg.get("cap")) or (not is_fem and rng.random() < 0.25)
    cap_col = (shirt[0] * 0.7, shirt[1] * 0.7, shirt[2] * 0.7, 1.0) if has_cap else None
    glasses = (rol in ("oficinista", "maestro", "funcionario")) or (rng.random() < 0.22)
    mustache = (not is_fem) and (rng.random() < 0.30)
    slv = rng.choice(("short", "long", "rolled"))
    p_st = "skirt" if (is_fem and rng.random() < 0.45) else ("shorts" if rol in ("deportista", "turista") else "long")
    tdet = "collar_buttons" if rol in ("funcionario", "oficinista", "maestro") else rng.choice(("crew_neck", "polo_collar"))

    root = bn5.make_person(
        name, loc, scale, wx,
        skin_col=skin, hair_col=hair, shirt_col=shirt, pants_col=pants, shoe_col=shoe,
        mustache=mustache, glasses=glasses, cap_col=cap_col,
        bun=(is_fem and not has_cap and idx % 4 == 1),
        short_lady=(is_fem and not has_cap and idx % 4 == 3),
        sleeve_style=slv, pants_style=p_st, torso_detail=tdet,
    )
    res = rig_vivo.rig_vivo(root) if do_rig else root
    prop_id = cfg.get("prop") if with_prop else None
    if do_rig and prop_id:
        props_v4.attach_prop_v4(res, prop_id, name=f"{name}_prop_{prop_id}")

    spec = {
        "id": name, "rol": rol, "seed": seed + idx * 7919, "scale": scale, "width_x": wx,
        "skin": list(skin), "hair": list(hair), "shirt": list(shirt), "pants": list(pants),
        "is_fem": is_fem, "has_cap": has_cap, "glasses": glasses, "prop": prop_id,
    }
    return res, spec


def generar_multitud(roles: list[str], positions: list[tuple], seed: int = 200, with_prop: bool = True):
    """Genera una multitud variada (sin clones) en las posiciones dadas."""
    crowd = []
    for i, pos in enumerate(positions):
        rol = roles[i % len(roles)]
        rig, spec = generar_incidental(rol=rol, idx=i + 1, loc=pos, seed=seed, do_rig=True, with_prop=with_prop)
        crowd.append({"rig": rig, "spec": spec, "loc": pos})
    return crowd


def promover_a_recurrente(spec: dict, nombre_nuevo: str, out_json: Path | None = None) -> dict:
    """Guarda el ADN parametrico de un personaje incidental para volverlo recurrente sin cambiar su aspecto."""
    rec = dict(spec)
    rec["id_recurrente"] = nombre_nuevo
    rec["estado"] = "PROMOVIDO_DE_INCIDENTAL"
    if out_json:
        Path(out_json).write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    return rec
