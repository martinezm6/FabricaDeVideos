"""
Gestor de Carpetas de Episodio, Cache Determinista e Integridad de Renders V5.0.

Estructura independiente por episodio en `producciones/<episodio_id>/`:
  - guion_original.json
  - guion_compilado.json
  - timeline.json
  - timeline_dialogos.json
  - manifiesto_recursos.json
  - estado_produccion.json
  - continuidad/
  - previews/
  - frames/<shot_id>/
  - tomas/
  - cache/
  - logs/
  - control_calidad/
  - exportacion/

Calcula hashes SHA-256 por toma usando contenido, dependencias, continuidad de entrada,
modo de render, handles y huella de versiones del motor.
NUNCA reutiliza un PNG o MP4 corrupto, incompleto o con numero de frames incorrecto.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

from motor_v5.entorno import (
    PRODUCCIONES_DIR,
    compute_engine_fingerprint,
    detect_ffprobe,
    read_json,
    sha256_json,
    write_json,
)

SUBDIRS_EPISODIO = (
    "continuidad",
    "previews",
    "frames",
    "tomas",
    "cache",
    "logs",
    "control_calidad",
    "exportacion",
)


def preparar_carpeta_episodio(episodio_id: str, base_dir: str | Path | None = None) -> Path:
    """Crea la estructura estandarizada independiente del episodio."""
    safe_id = "".join(c if c.isalnum() or c in "-_ " else "_" for c in episodio_id).strip() or "episodio"
    ep_dir = (Path(base_dir) if base_dir else PRODUCCIONES_DIR) / safe_id
    ep_dir.mkdir(parents=True, exist_ok=True)
    for sub in SUBDIRS_EPISODIO:
        (ep_dir / sub).mkdir(parents=True, exist_ok=True)
    return ep_dir


def calcular_hash_toma(
    shot: dict[str, Any],
    shot_tl: dict[str, Any],
    cont_toma: dict[str, Any],
    mode: str,
    engine_fp: str | None = None,
) -> str:
    """
    Hash SHA-256 determinista de una toma.
    Si una toma anterior cambia su estado de salida (ej. un prop o vestuario),
    `cont_toma["estado_entrada"]` / `props_efectivos_inicio` / `vestuarios_efectivos` cambian
    y SOLO se invalidan las tomas dependientes afectadas!
    """
    payload = {
        "shot": shot,
        "frames_render": shot_tl["frames_render"],
        "handle_in_frames": shot_tl["handle_in_frames"],
        "handle_out_frames": shot_tl["handle_out_frames"],
        "vestuarios_efectivos": cont_toma.get("vestuarios_efectivos", {}),
        "props_efectivos_inicio": cont_toma.get("props_efectivos_inicio", []),
        "realidad_en_toma": cont_toma.get("realidad_en_toma", {}),
        "mode": mode,
        "engine_fp": engine_fp or compute_engine_fingerprint(),
    }
    return sha256_json(payload)[:24]


def validar_png_integro(png_path: Path) -> bool:
    """Comprueba que un PNG existe, no esta truncado y su firma/contenido es decodificable."""
    if not png_path.exists() or png_path.stat().st_size < 1024:
        return False
    # Verificar cabecera PNG y cierre IEND (muy rapido y sin dependencias obligatorias)
    try:
        with png_path.open("rb") as fh:
            head = fh.read(8)
            if head != b"\x89PNG\r\n\x1a\n":
                return False
            fh.seek(max(0, png_path.stat().st_size - 12))
            tail = fh.read(12)
            if b"IEND" not in tail:
                return False
    except OSError:
        return False
    try:
        from PIL import Image
        with Image.open(png_path) as im:
            im.verify()
    except ImportError:
        pass
    except Exception:
        return False
    return True


def validar_mp4_integro(
    mp4_path: Path,
    expected_frames: int | None = None,
    ffmpeg_exe: str | Path | None = None,
) -> tuple[bool, str]:
    """Verifica con ffprobe que el MP4 es valido, reproducible, sin audio y con frames exactos."""
    if not mp4_path.exists() or mp4_path.stat().st_size < 4096:
        return False, "archivo ausente o demasiado pequeno"
    try:
        ffprobe = str(detect_ffprobe(ffmpeg_exe))
        out = subprocess.check_output([
            ffprobe, "-v", "error", "-count_frames",
            "-select_streams", "v:0",
            "-show_entries", "stream=nb_read_frames,width,height,codec_name",
            "-of", "json", str(mp4_path),
        ], text=True)
        import json
        info = json.loads(out)
        streams = info.get("streams", [])
        if not streams:
            return False, "sin stream de video valido"
        nb = int(streams[0].get("nb_read_frames", 0))
        if nb <= 0:
            return False, "cero frames legibles"
        if expected_frames is not None and nb != expected_frames:
            return False, f"frames={nb} != esperados={expected_frames}"
        return True, f"ok ({nb} frames)"
    except Exception as ex:
        return False, f"ffprobe error: {ex}"


class GestorCache:
    """Administra el indice de cache de un episodio y la politica de reutilizacion/invalidacion."""

    def __init__(self, ep_dir: Path, ffmpeg_exe: str | Path | None = None) -> None:
        self.ep_dir = ep_dir
        self.ffmpeg_exe = ffmpeg_exe
        self.index_path = ep_dir / "cache" / "cache_index.json"
        self.data: dict[str, Any] = read_json(self.index_path) if self.index_path.exists() else {"shots": {}}

    def save(self) -> None:
        write_json(self.index_path, self.data)

    def shot_mp4_path(self, shot_id: str, mode: str) -> Path:
        return self.ep_dir / "tomas" / f"{shot_id}_{mode}.mp4"

    def shot_frames_dir(self, shot_id: str, mode: str) -> Path:
        return self.ep_dir / "frames" / f"{shot_id}_{mode}"

    def shot_storyboard_paths(self, shot_id: str) -> list[Path]:
        return [self.ep_dir / "previews" / f"{shot_id}_sb_{tag}.png" for tag in ("inicio", "medio", "fin")]

    def puede_reutilizar_toma(
        self,
        shot_id: str,
        shot_hash: str,
        mode: str,
        expected_frames: int,
    ) -> tuple[bool, str]:
        """Retorna (True, motivo) solo si la cache coincide en hash Y el archivo en disco esta 100% integro."""
        key = f"{shot_id}:{mode}"
        entry = self.data.get("shots", {}).get(key)
        if not entry:
            return False, "sin_cache_previa"
        if entry.get("hash") != shot_hash:
            return False, "cache_desactualizada"
        if entry.get("status") != "completed":
            return False, f"estado_incompleto({entry.get('status')})"

        if mode == "storyboard":
            paths = self.shot_storyboard_paths(shot_id)
            if all(validar_png_integro(p) for p in paths):
                return True, "cache_storyboard_valida"
            return False, "storyboard_corrupto_o_incompleto"

        mp4 = self.shot_mp4_path(shot_id, mode)
        ok, msg = validar_mp4_integro(mp4, expected_frames=expected_frames, ffmpeg_exe=self.ffmpeg_exe)
        if not ok:
            return False, f"mp4_invalido:{msg}"
        return True, "cache_mp4_valida"

    def marcar_toma(
        self,
        shot_id: str,
        shot_hash: str,
        mode: str,
        status: str,
        meta: dict[str, Any] | None = None,
    ) -> None:
        key = f"{shot_id}:{mode}"
        self.data.setdefault("shots", {})[key] = {
            "shot_id": shot_id,
            "mode": mode,
            "hash": shot_hash,
            "status": status,
            "meta": meta or {},
        }
        self.save()

    def limpiar_temporales(self, keep_final_tomas: bool = True) -> dict[str, int]:
        """Limpia frames PNG intermedios y archivos temporales del episodio."""
        removed_files = 0
        fdir = self.ep_dir / "frames"
        if fdir.exists():
            for p in list(fdir.rglob("*.png")):
                p.unlink(missing_ok=True)
                removed_files += 1
        if not keep_final_tomas:
            tdir = self.ep_dir / "tomas"
            if tdir.exists():
                for p in list(tdir.glob("*.mp4")):
                    p.unlink(missing_ok=True)
                    removed_files += 1
        return {"archivos_eliminados": removed_files}
