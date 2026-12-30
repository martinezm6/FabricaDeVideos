"""
Deteccion portable de entorno, rutas relativas y herramientas externas (Blender, FFmpeg, Python PIL).
Evita depender de una ruta absoluta fija de Windows y soporta nombres con espacios y acentos.
"""

from __future__ import annotations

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


def compute_engine_fingerprint() -> str:
    """Huella determinista de las versiones/archivos clave del motor para invalidacion segura de cache."""
    h = hashlib.sha256()
    watched = [
        MOTOR_DIR / "compilador_guion.py",
        MOTOR_DIR / "planificador_timeline.py",
        MOTOR_DIR / "posicionamiento_automatico.py",
        MOTOR_DIR / "constructor_escenas.py",
        MOTOR_DIR / "director_actuacion.py",
        MOTOR_DIR / "director_fotografia.py",
        MOTOR_DIR / "ejecutor_efectos.py",
        MOTOR_DIR / "ejecutor_render.py",
        PERSONAJES_DIR / "rig_vivo.py",
        PERSONAJES_DIR / "biblioteca_actuacion.py",
        PERSONAJES_DIR / "escenarios_v4.py",
        PERSONAJES_DIR / "interiores_modulares.py",
        PERSONAJES_DIR / "estilos_narrativos.py",
        PERSONAJES_DIR / "vestuario_v4.py",
        PERSONAJES_DIR / "props_v4.py",
        PERSONAJES_DIR / "validar_camaras.py",
    ]
    for fp in watched:
        if fp.exists():
            st = fp.stat()
            h.update(f"{fp.name}:{st.st_size}:{int(st.st_mtime)}|".encode("utf-8"))
    return h.hexdigest()[:16]
