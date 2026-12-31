"""
Deteccion portable de entorno, rutas relativas y herramientas externas (Blender, FFmpeg, Python PIL).
Evita depender de una ruta absoluta fija de Windows y soporta nombres con espacios y acentos.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MOTOR_DIR = Path(__file__).resolve().parent
PERSONAJES_DIR = PROJECT_ROOT / "personajes"
PRODUCCIONES_DIR = PROJECT_ROOT / "producciones"
GUIONES_DIR = PROJECT_ROOT / "guiones"


def ensure_paths_on_syspath() -> None:
    """Asegura que la raiz del proyecto y personajes/ esten en sys.path."""
    for p in (str(PROJECT_ROOT), str(PERSONAJES_DIR)):
        if p not in sys.path:
            sys.path.insert(0, p)


def to_relative_posix(path: str | Path, base: Path | None = None) -> str:
    """Convierte una ruta a relativa con diagonales '/' respecto a base (o PROJECT_ROOT) cuando es posible."""
    p = Path(path).resolve()
    b = (base or PROJECT_ROOT).resolve()
    try:
        return p.relative_to(b).as_posix()
    except ValueError:
        return p.as_posix()


def detect_blender(override: str | Path | None = None) -> Path:
    """Detecta la instalacion local de Blender en orden: override -> env -> PATH -> ubicaciones comunes."""
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override))
    env_b = os.environ.get("EL_BRIAN_BLENDER") or os.environ.get("BLENDER_EXE")
    if env_b:
        candidates.append(Path(env_b))
    w = shutil.which("blender")
    if w:
        candidates.append(Path(w))

    home = Path.home()
    for base in (
        home / ".gemini" / "antigravity" / "scratch",
        Path("C:/Program Files/Blender Foundation"),
        Path("/usr/local/bin"),
        Path("/usr/bin"),
    ):
        if base.exists():
            for exe in sorted(base.glob("blender*/blender.exe"), reverse=True):
                candidates.append(exe)
            for exe in sorted(base.glob("Blender */blender.exe"), reverse=True):
                candidates.append(exe)
            for exe in sorted(base.glob("blender*/blender"), reverse=True):
                candidates.append(exe)

    for c in candidates:
        if c and c.exists() and c.is_file():
            return c.resolve()

    raise FileNotFoundError(
        "No se encontro el ejecutable de Blender. Configura la variable EL_BRIAN_BLENDER "
        "o pasa --blender <ruta_a_blender>."
    )


def detect_ffmpeg(override: str | Path | None = None) -> Path:
    """Detecta FFmpeg de manera portable."""
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override))
    env_f = os.environ.get("EL_BRIAN_FFMPEG") or os.environ.get("FFMPEG_EXE")
    if env_f:
        candidates.append(Path(env_f))
    w = shutil.which("ffmpeg")
    if w:
        candidates.append(Path(w))
    for c in candidates:
        if c and c.exists() and c.is_file():
            return c.resolve()
    raise FileNotFoundError(
        "No se encontro FFmpeg en PATH. Instala FFmpeg, define EL_BRIAN_FFMPEG "
        "o pasa --ffmpeg <ruta_a_ffmpeg>."
    )


def detect_ffprobe(ffmpeg_path: str | Path | None = None) -> Path:
    """Detecta ffprobe junto a ffmpeg o en PATH."""
    if ffmpeg_path:
        fp = Path(ffmpeg_path)
        sib = fp.with_name("ffprobe.exe" if fp.suffix.lower() == ".exe" else "ffprobe")
        if sib.exists():
            return sib.resolve()
    env_p = os.environ.get("EL_BRIAN_FFPROBE")
    if env_p and Path(env_p).exists():
        return Path(env_p).resolve()
    w = shutil.which("ffprobe")
    if w:
        return Path(w).resolve()
    raise FileNotFoundError("No se encontro ffprobe en PATH ni junto a ffmpeg.")


def detect_pil_python(override: str | Path | None = None) -> Path:
    """Detecta un interprete Python con Pillow disponible para overlays/hojas de contacto."""
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override))
    env_p = os.environ.get("EL_BRIAN_PYTHON_PIL")
    if env_p:
        candidates.append(Path(env_p))
    try:
        import PIL  # noqa: F401
        candidates.append(Path(sys.executable))
    except Exception:
        pass
    home = Path.home()
    for p in (
        home / ".gemini" / "antigravity" / "scratch" / "ComfyUI_windows_portable" / "python_embeded" / "python.exe",
    ):
        if p.exists():
            candidates.append(p)
    w = shutil.which("python") or shutil.which("python3")
    if w:
        candidates.append(Path(w))
    for c in candidates:
        if c and c.exists() and c.is_file():
            return c.resolve()
    return Path(sys.executable)


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str | Path, data: Any) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path: str | Path) -> str:
    """Calcula SHA-256 real del contenido de un archivo en disco (lectura por bloques)."""
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


_AST_IMPORT_CACHE: dict[tuple[str, int, int], list[Path]] = {}

# Mapa canonico de personajes -> modulo constructor visual directo (conforme a personajes/estudio_showcase.py)
_LINEUP_CHARS = frozenset({"ElBrian", "ElKevin", "DonaLety", "Mama", "ElGuero", "ElMike", "LaChayo", "LaValeria"})
_NUEVOS5_CHARS = frozenset({"DonChepe", "TioBeto", "AbueLupita", "ElSanti", "LaYuli", "Tyson_Pitbull", "Princesa_Chihuahua"})
_NUEVOS7_CHARS = frozenset({"DonRicardo", "Ximena", "DonTono", "DonaMeche", "MaestraVero", "TioRafa", "SenoraPatricia"})
_SATIRICOS10_CHARS = frozenset({
    "LicTrujillo", "ElMaster", "DonaConchita", "OficialRamirez", "BrandonFitness",
    "DonEustaquio", "DonaCubetas", "ElLicenciado", "ElRegio", "ElNomadaDigital",
})
_HOMELESS_CHARS = frozenset({"DonBeto", "ElFlaco", "ElChuy", "ElGuicho"})
_PERROS_GATOS_CHARS = frozenset({"ElMicho", "LaManchitas", "ElSolovino", "ElPrieto"})
_ALL_ANIMALS = frozenset({"Tyson_Pitbull", "Princesa_Chihuahua", "ElMicho", "LaManchitas", "ElSolovino", "ElPrieto"})

_ALL_CHAR_BUILDER_FILES = (
    PERSONAJES_DIR / "build_lineup.py",
    PERSONAJES_DIR / "build_nuevos_5.py",
    PERSONAJES_DIR / "build_nuevos_7_canon.py",
    PERSONAJES_DIR / "build_satiricos_10.py",
    PERSONAJES_DIR / "build_homeless_barrio.py",
    PERSONAJES_DIR / "build_perros_y_gatos.py",
)

_CORE_MOTOR_FILES = (
    MOTOR_DIR / "__init__.py",
    MOTOR_DIR / "entorno.py",
    MOTOR_DIR / "compilador_guion.py",
    MOTOR_DIR / "planificador_timeline.py",
    MOTOR_DIR / "posicionamiento_automatico.py",
    MOTOR_DIR / "gestor_continuidad.py",
    MOTOR_DIR / "gestor_cache.py",
    MOTOR_DIR / "constructor_escenas.py",
    MOTOR_DIR / "director_actuacion.py",
    MOTOR_DIR / "director_fotografia.py",
    MOTOR_DIR / "ejecutor_efectos.py",
    MOTOR_DIR / "ejecutor_render.py",
    MOTOR_DIR / "ensamblador_episodio.py",
    MOTOR_DIR / "registro_recursos.py",
    MOTOR_DIR / "progreso.py",
    MOTOR_DIR / "director_automatico.py",
)

_CORE_SHARED_VISUAL_FILES = (
    PERSONAJES_DIR / "rig_vivo.py",
    PERSONAJES_DIR / "biblioteca_actuacion.py",
    PERSONAJES_DIR / "personalidades.py",
    PERSONAJES_DIR / "camaras_preset.py",
    PERSONAJES_DIR / "camaras_especiales.py",
    PERSONAJES_DIR / "validar_camaras.py",
    PERSONAJES_DIR / "escena_produccion.py",
    PERSONAJES_DIR / "produccion_larga.py",
    PERSONAJES_DIR / "compositor_mx.py",
    PERSONAJES_DIR / "lookdev_mx.py",
    PERSONAJES_DIR / "estudio_showcase.py",
    PROJECT_ROOT / "PERSONALIDADES_PERSONAJES.json",
    PROJECT_ROOT / "estilos.json",
)

# Estilos que ejecutan `hud_comedia.render_style_overlay_png` en `motor_v5/ejecutor_efectos.py`
_STYLE_OVERLAY_ESTILOS = frozenset({
    "SUENO_LEVE", "SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA", "RECUERDO_INCIERTO",
    "IMAGINACION_CUADERNO", "COMIC", "VIDEOJUEGO_RETRO", "CAMARA_SEGURIDAD",
    "CELULAR", "VIDEO_CASERO", "DOCUMENTAL", "NOTICIERO", "TRANSMISION_DEPORTIVA",
})

# Claves activas de `shot["hud"]` consumidas por `motor_v5/ejecutor_efectos.py`
_HUD_ACTIVE_KEYS = ("stats", "mission", "inventory", "achievement", "phone", "minimap")

# Acciones de logica de suenos que invocan `estilos_narrativos.py` en `motor_v5/director_actuacion.py`
_DREAM_ACTIONS = frozenset({
    "CORRER_SIN_AVANZAR", "DESLIZARSE_SIN_CAMINAR", "FLOTAR_GRAVEDAD_BAJA",
    "SALTO_GRAVEDAD_REDUCIDA", "CAMINAR_EN_EL_AIRE", "CALLE_INTERMINABLE",
})


def _local_module_index() -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for folder, prefix in ((MOTOR_DIR, "motor_v5"), (PERSONAJES_DIR, "personajes")):
        if folder.exists():
            for p in folder.glob("*.py"):
                idx[p.stem] = p
                idx[f"{prefix}.{p.stem}"] = p
    return idx


def _direct_local_imports(path: Path, mod_index: dict[str, Path]) -> list[Path]:
    if not path.exists() or not path.is_file():
        return []
    st = path.stat()
    ckey = (str(path.resolve()), int(st.st_mtime_ns), int(st.st_size))
    cached = _AST_IMPORT_CACHE.get(ckey)
    if cached is not None:
        return cached
    found: set[Path] = set()
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    n = alias.name
                    if n in mod_index:
                        found.add(mod_index[n])
                    elif n.split(".")[0] in mod_index:
                        found.add(mod_index[n.split(".")[0]])
            elif isinstance(node, ast.ImportFrom) and node.module:
                n = node.module
                if n in mod_index:
                    found.add(mod_index[n])
                elif n.split(".")[0] in mod_index:
                    found.add(mod_index[n.split(".")[0]])
    except SyntaxError:
        pass
    res = sorted(found, key=lambda p: to_relative_posix(p))
    _AST_IMPORT_CACHE[ckey] = res
    return res


def _collect_transitive_deps(roots: list[Path], stop_expansion: set[Path] | None = None) -> list[Path]:
    """Recorre dependencias locales transitivas (.py en motor_v5/ y personajes/) de forma determinista."""
    mod_index = _local_module_index()
    stop_res = {p.resolve() for p in (stop_expansion or set())}
    seen: set[Path] = set()
    stack = [p.resolve() for p in roots if p.exists() and p.is_file()]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        if cur in stop_res:
            continue
        if cur.suffix.lower() == ".py":
            for dep in _direct_local_imports(cur, mod_index):
                dr = dep.resolve()
                if dr not in seen:
                    stack.append(dr)
    return sorted(seen, key=lambda p: to_relative_posix(p))


def _rotulos_assets() -> list[Path]:
    rdir = PERSONAJES_DIR / "rotulos"
    if not rdir.exists():
        return []
    return sorted((p for p in rdir.rglob("*") if p.is_file()), key=lambda p: to_relative_posix(p))


def _hash_watched_files(files: list[Path]) -> str:
    unique = sorted({p.resolve() for p in files if p.exists() and p.is_file()}, key=lambda p: to_relative_posix(p))
    h = hashlib.sha256()
    for fp in unique:
        h.update(f"{to_relative_posix(fp)}:{sha256_file(fp)}|".encode("utf-8"))
    return h.hexdigest()[:16]


def listar_dependencias_toma(
    shot: dict[str, Any],
    cont_toma: dict[str, Any] | None = None,
    mode: str | None = None,
    extra_files: list[Path] | None = None,
) -> list[Path]:
    """
    Resuelve la lista exacta de dependencias de codigo y recursos visuales que afectan a `shot`.
    Incluye nucleo compartido del motor + SOLO los constructores de personajes, escenario,
    vestuario, props, vehiculos, gags y efectos realmente empleados por la toma, de modo que
    cambiar una dependencia visual invalide la toma afectada sin perder reutilizacion independiente.
    """
    # `estudio_showcase.py`, `cuarta_pared.py`, `estilos_narrativos.py` y los orquestadores de
    # `motor_v5/` importan despachadores amplios a nivel de modulo: incluimos el archivo propio
    # sin expandir sus imports hacia constructores o efectos no usados por esta toma.
    stop_dispatchers = {
        (PERSONAJES_DIR / "estudio_showcase.py").resolve(),
        (PERSONAJES_DIR / "cuarta_pared.py").resolve(),
        (PERSONAJES_DIR / "estilos_narrativos.py").resolve(),
        (MOTOR_DIR / "constructor_escenas.py").resolve(),
        (MOTOR_DIR / "director_automatico.py").resolve(),
        (MOTOR_DIR / "ejecutor_render.py").resolve(),
        (MOTOR_DIR / "ejecutor_efectos.py").resolve(),
    }
    selected: list[Path] = list(_CORE_MOTOR_FILES) + list(_CORE_SHARED_VISUAL_FILES)

    # 1. Dependencias selectivas por personaje / animal / incidental
    char_roots: list[Path] = []
    for ch in shot.get("personajes", []):
        cid = ch.get("id") if isinstance(ch, dict) else str(ch)
        ent = ch.get("entidad") if isinstance(ch, dict) else None
        if ent == "animal" or cid in _ALL_ANIMALS:
            char_roots.append(PERSONAJES_DIR / "rig_animal.py")
        if ent == "incidental" or (isinstance(cid, str) and cid.startswith("Inc_")):
            char_roots.append(PERSONAJES_DIR / "generador_incidentales.py")
        elif cid in _LINEUP_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_lineup.py")
        elif cid in _NUEVOS5_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_nuevos_5.py")
        elif cid in _NUEVOS7_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_nuevos_7_canon.py")
        elif cid in _SATIRICOS10_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_satiricos_10.py")
        elif cid in _HOMELESS_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_homeless_barrio.py")
        elif cid in _PERROS_GATOS_CHARS:
            char_roots.append(PERSONAJES_DIR / "build_perros_y_gatos.py")
        else:
            # Fail-safe para cualquier personaje nuevo no clasificado
            char_roots.extend(_ALL_CHAR_BUILDER_FILES)
            char_roots.append(PERSONAJES_DIR / "generador_incidentales.py")
            char_roots.append(PERSONAJES_DIR / "rig_animal.py")

    selected.extend(_collect_transitive_deps(char_roots, stop_expansion=stop_dispatchers))

    # 2. Dependencias selectivas por escenario
    esc_id = shot.get("escenario", "")
    subtipo = "escenario_v4"
    try:
        from motor_v5.registro_recursos import get_registro
        subtipo = get_registro().categoria("escenarios").get(esc_id, {}).get("subtipo", "escenario_v4")
    except Exception:
        if esc_id == "ESTUDIO_NEUTRO":
            subtipo = "estudio_neutro"
        elif str(esc_id).startswith("COLONIA_"):
            subtipo = "colonia_zone"
        elif str(esc_id).startswith("interior_"):
            subtipo = "interior_modular"
        elif str(esc_id).startswith("mente_"):
            subtipo = "mente_interior"

    esc_roots: list[Path] = []
    if subtipo == "colonia_zone":
        esc_roots.extend([PERSONAJES_DIR / "colonia_cdmx_v3.py", PERSONAJES_DIR / "ambiente_modular.py"])
        selected.extend(_rotulos_assets())
    elif subtipo == "colonia_overlay":
        esc_roots.extend([
            PERSONAJES_DIR / "colonia_cdmx_v3.py",
            PERSONAJES_DIR / "escenarios_v4.py",
            PERSONAJES_DIR / "ambiente_modular.py",
        ])
        selected.extend(_rotulos_assets())
    elif subtipo == "interior_modular":
        esc_roots.extend([PERSONAJES_DIR / "interiores_modulares.py", PERSONAJES_DIR / "ambiente_modular.py"])
    elif subtipo == "mente_interior":
        esc_roots.append(PERSONAJES_DIR / "mundo_interior.py")
    elif subtipo == "estudio_neutro":
        esc_roots.append(PERSONAJES_DIR / "estudio_showcase.py")
    else:
        esc_roots.extend([PERSONAJES_DIR / "escenarios_v4.py", PERSONAJES_DIR / "ambiente_modular.py"])
    selected.extend(_collect_transitive_deps(esc_roots, stop_expansion=stop_dispatchers))

    # 3. Dependencias opcionales activas en esta toma (alineadas 1:1 con campos reales de
    #    compilador_guion.py y consumidores en constructor_escenas / director_actuacion / ejecutor_efectos)
    opt_roots: list[Path] = []
    vest_map = (cont_toma or {}).get("vestuarios_efectivos") or shot.get("vestuario") or {}
    if any(v and v != "base" for v in vest_map.values()):
        opt_roots.extend([PERSONAJES_DIR / "variantes_ropa.py", PERSONAJES_DIR / "vestuario_v4.py"])
        selected.append(PROJECT_ROOT / "CATALOGO_VESTUARIO.json")

    props_eff = (cont_toma or {}).get("props_efectivos_inicio") or shot.get("props") or []
    if props_eff or shot.get("transferencias_props"):
        opt_roots.append(PERSONAJES_DIR / "props_v4.py")
    if shot.get("vehiculos"):
        opt_roots.append(PERSONAJES_DIR / "transporte_v4.py")
    if shot.get("gags_fondo"):
        opt_roots.append(PERSONAJES_DIR / "gags_fondo.py")

    # Efectos comicos 3D (`fx_comedia` -> `ejecutor_efectos.py:100` -> `personajes/fx_comedia.py`)
    if shot.get("fx_comedia"):
        opt_roots.append(PERSONAJES_DIR / "fx_comedia.py")

    # Efectos temporales en postproceso (`efectos_temporales` -> `ejecutor_efectos.py:324` -> `personajes/fx_narrativos.py`)
    if shot.get("efectos_temporales"):
        opt_roots.append(PERSONAJES_DIR / "fx_narrativos.py")

    # Efectos de cuarta pared 3D / senalar UI (`cuarta_pared` -> `ejecutor_efectos.py:165` y `director_actuacion.py:345`)
    if shot.get("cuarta_pared"):
        opt_roots.append(PERSONAJES_DIR / "cuarta_pared.py")

    # HUD comico y overlays de estilo (`shot["hud"]` o los 14 estilos con `render_style_overlay_png`)
    estilo = str(shot.get("estilo") or "REALIDAD")
    hud_spec = shot.get("hud")
    has_hud = isinstance(hud_spec, dict) and any(hud_spec.get(k) for k in _HUD_ACTIVE_KEYS)
    if has_hud or (estilo in _STYLE_OVERLAY_ESTILOS):
        opt_roots.append(PERSONAJES_DIR / "hud_comedia.py")

    # Estilos narrativos 3D o acciones de logica de suenos (`estilos_narrativos.py`)
    has_dream_action = any(
        isinstance(acc, dict) and acc.get("accion") in _DREAM_ACTIONS
        for acc in shot.get("acciones", [])
    )
    if estilo != "REALIDAD" or has_dream_action:
        opt_roots.append(PERSONAJES_DIR / "estilos_narrativos.py")

    # Satira grafica 2D y lonas 3D (`satira_grafica` -> `constructor_escenas.py:372` y `ejecutor_efectos.py:299`)
    if shot.get("satira_grafica"):
        opt_roots.append(PERSONAJES_DIR / "satira_grafica.py")

    if (
        (shot.get("transicion_entrada") and shot.get("transicion_entrada") != "corte_directo")
        or (shot.get("transicion_salida") and shot.get("transicion_salida") != "corte_directo")
    ):
        opt_roots.append(PERSONAJES_DIR / "transiciones_narrativas.py")

    selected.extend(_collect_transitive_deps(opt_roots, stop_expansion=stop_dispatchers))

    if extra_files:
        selected.extend(extra_files)
    return sorted({p.resolve() for p in selected if p.exists() and p.is_file()}, key=lambda p: to_relative_posix(p))


def compute_shot_engine_fingerprint(
    shot: dict[str, Any],
    cont_toma: dict[str, Any] | None = None,
    mode: str | None = None,
    extra_files: list[Path] | None = None,
) -> str:
    """Calcula la huella SHA-256 determinista acotada a las dependencias reales de `shot`."""
    deps = listar_dependencias_toma(shot, cont_toma=cont_toma, mode=mode, extra_files=extra_files)
    return _hash_watched_files(deps)


def compute_engine_fingerprint(extra_files: list[Path] | None = None) -> str:
    """
    Huella determinista global por contenido SHA-256 real sobre el cierre transitivo completo
    de los modulos de ejecucion del motor, constructores visuales de personajes/escenarios,
    datos base y activos de rotulos. Evita colisiones por tamano/mtime y dependencias omitidas.
    """
    runtime_closure = _collect_transitive_deps([
        MOTOR_DIR / "director_automatico.py",
        MOTOR_DIR / "ejecutor_render.py",
        PERSONAJES_DIR / "estudio_showcase.py",
    ])
    watched: list[Path] = list(runtime_closure) + list(_CORE_MOTOR_FILES) + list(_ALL_CHAR_BUILDER_FILES) + [
        PROJECT_ROOT / "PERSONALIDADES_PERSONAJES.json",
        PROJECT_ROOT / "CATALOGO_VESTUARIO.json",
        PROJECT_ROOT / "estilos.json",
        PROJECT_ROOT / "RECURSOS_GUIONISTA_V5.json",
    ] + _rotulos_assets()
    if extra_files:
        watched.extend(extra_files)
    return _hash_watched_files(watched)
