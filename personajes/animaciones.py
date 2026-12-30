"""
Modulo reutilizable de animacion procedural para Blender 5.3.1.
Lee personajes/perfiles_movimiento.json y aplica caminatas, idle y acciones firma
diferenciadas para cada personaje de la serie "El Brian".
"""

import json
import math
from pathlib import Path

PERFILES_PATH = Path(__file__).parent / "perfiles_movimiento.json"


def cargar_perfiles():
    with open(PERFILES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def animar_caminata(root, clave, f_ini, f_fin, desplazamiento=(0.0, 0.0, 0.0), paso_frames=2):
    """Genera keyframes de caminata unica usando el perfil fisico del personaje."""
    perfiles = cargar_perfiles()
    p = perfiles.get(clave, perfiles["BRIAN"])

    sx, sy, sz = root.location.x, root.location.y, root.location.z
    dx, dy, dz = desplazamiento
    total = max(1, f_fin - f_ini)
    freq = p["paso_freq"]
    bob = p["bob"]
    lean = p["lean"]
    sway = p["sway"]
    head_bob = p["head_bob"]

    for f in range(f_ini, f_fin + 1, paso_frames):
        t = (f - f_ini) / total
        fase = (f - f_ini) * (2.0 * math.pi / 30.0) * freq

        root.location.x = sx + dx * t
        root.location.y = sy + dy * t
        root.location.z = sz + dz * t + abs(math.sin(fase)) * bob
        root.keyframe_insert(data_path="location", frame=f)

        root.rotation_euler.x = lean + math.sin(fase * 2.0) * head_bob * 0.35
        root.rotation_euler.y = math.sin(fase) * sway
        root.rotation_euler.z = math.cos(fase) * sway * 0.4
        root.keyframe_insert(data_path="rotation_euler", frame=f)


def animar_idle(root, clave, f_ini, f_fin, paso_frames=6):
    """Respiracion y balanceo sutil segun la personalidad del personaje."""
    perfiles = cargar_perfiles()
    p = perfiles.get(clave, perfiles["BRIAN"])

    sz = root.location.z
    sway = p["sway"] * 0.35
    bob = p["bob"] * 0.25

    for f in range(f_ini, f_fin + 1, paso_frames):
        fase = (f - f_ini) * (2.0 * math.pi / 60.0) * max(0.7, p["paso_freq"] * 0.6)
        root.location.z = sz + math.sin(fase) * bob
        root.rotation_euler.y = math.sin(fase * 0.5) * sway
        root.keyframe_insert(data_path="location", frame=f)
        root.keyframe_insert(data_path="rotation_euler", frame=f)


def animar_accion(root, clave, accion, f_ini):
    """Acciones firma rapidas (guiño, tambaleo, encoger hombros, etc.)."""
    if accion == "giro_4ta_pared":
        root.keyframe_insert(data_path="rotation_euler", frame=f_ini)
        root.rotation_euler.z += 0.35
        root.keyframe_insert(data_path="rotation_euler", frame=f_ini + 6)
    elif accion == "tambaleo_largo":
        for i, ang in enumerate((0.28, -0.26, 0.22, -0.18, 0.0)):
            root.rotation_euler.y = ang
            root.keyframe_insert(data_path="rotation_euler", frame=f_ini + i * 8)
    elif accion == "encoger_hombros":
        sz = root.location.z
        root.keyframe_insert(data_path="location", frame=f_ini)
        root.location.z = sz - 0.07
        root.keyframe_insert(data_path="location", frame=f_ini + 6)
        root.location.z = sz
        root.keyframe_insert(data_path="location", frame=f_ini + 14)
    elif accion == "temblor_bravo":
        sx = root.location.x
        for i in range(10):
            root.location.x = sx + (0.03 if i % 2 == 0 else -0.03)
            root.keyframe_insert(data_path="location", frame=f_ini + i * 2)
        root.location.x = sx
        root.keyframe_insert(data_path="location", frame=f_ini + 20)
