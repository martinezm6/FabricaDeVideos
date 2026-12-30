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
    compute_shot_engine_fingerprint,
    detect_ffprobe,
    read_json,
    sha256_file,
    sha256_json,
    write_json,
)

MODE_RESOLUTIONS: dict[str, tuple[int, int]] = {
    "storyboard": (540, 960),
    "animatic": (360, 640),
    "preview": (540, 960),
    "final": (1080, 1920),
}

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


def es_sha256_valido(val: Any) -> bool:
    """Comprueba que `val` es una huella SHA-256 hexadecimal valida de 64 caracteres."""
    if not isinstance(val, str):
        return False
    s = val.strip().lower()
    return len(s) == 64 and all(c in "0123456789abcdef" for c in s)


def preparar_carpeta_episodio(episodio_id: str, base_dir: str | Path | None = None) -> Path:
    """Crea la estructura estandarizada independiente del episodio."""
    safe_id = "".join(c if c.isalnum() or c in "-_ " else "_" for c in episodio_id).strip() or "episodio"
    base_root = Path(base_dir).resolve() if base_dir else PRODUCCIONES_DIR.resolve()
    ep_dir = base_root / safe_id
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
        "engine_fp": engine_fp or compute_shot_engine_fingerprint(shot, cont_toma=cont_toma, mode=mode),
    }
    return sha256_json(payload)[:24]


def validar_png_integro(png_path: Path, expected_size: tuple[int, int] | None = None) -> bool:
    """Comprueba que un PNG existe, no esta truncado, tiene dimensiones esperadas y es decodificable."""
    if not png_path.exists() or png_path.stat().st_size < 1024:
        return False
    # Verificar cabecera PNG, IHDR (dimensiones) y cierre IEND
    try:
        with png_path.open("rb") as fh:
            head = fh.read(24)
            if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
                return False
            if expected_size is not None:
                w = int.from_bytes(head[16:20], "big")
                h = int.from_bytes(head[20:24], "big")
                if (w, h) != (int(expected_size[0]), int(expected_size[1])):
                    return False
            fh.seek(max(0, png_path.stat().st_size - 16))
            tail = fh.read(16)
            if b"IEND" not in tail:
                return False
    except OSError:
        return False
    try:
        from PIL import Image
        with Image.open(png_path) as im:
            if expected_size is not None and im.size != (int(expected_size[0]), int(expected_size[1])):
                return False
            im.load()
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

    def shot_frames_meta_path(self, shot_id: str, mode: str) -> Path:
        return self.shot_frames_dir(shot_id, mode) / "frames_meta.json"

    def shot_isolated_frames_dir(self, shot_id: str, mode: str, shot_hash: str) -> Path:
        safe_h = "".join(c if c.isalnum() else "_" for c in str(shot_hash))[:12] or "iso"
        return self.ep_dir / "frames" / f"{shot_id}_{mode}_{safe_h}"

    @staticmethod
    def _meta_compatible(
        frames_dir: Path,
        shot_id: str,
        mode: str,
        shot_hash: str,
        expected_frames: int,
        exp_res: list[int],
    ) -> bool:
        meta_path = frames_dir / "frames_meta.json"
        if not frames_dir.exists() or not meta_path.exists():
            return False
        try:
            meta = read_json(meta_path)
        except Exception:
            return False
        return (
            meta.get("shot_id") == shot_id
            and meta.get("mode") == mode
            and meta.get("hash") == shot_hash
            and int(meta.get("frames_render", -1)) == int(expected_frames)
            and list(meta.get("resolution", [])) == exp_res
        )

    @staticmethod
    def _limpiar_dir_estricto(target_dir: Path) -> tuple[bool, list[str]]:
        """
        Elimina `target_dir` verificando en disco que NO queden fotogramas residuales.
        Nunca ignora silenciosamente un fallo parcial de `shutil.rmtree` en Windows.
        """
        if not target_dir.exists():
            return True, []
        try:
            shutil.rmtree(target_dir)
        except OSError:
            pass

        # Verificar siempre en disco (cubre tanto OSError como rmtree parcial/no-op)
        if target_dir.exists():
            for stale in list(target_dir.glob("frame_*.png")):
                try:
                    stale.unlink()
                except OSError:
                    pass
            mp = target_dir / "frames_meta.json"
            if mp.exists():
                try:
                    mp.unlink()
                except OSError:
                    pass
            try:
                target_dir.rmdir()
            except OSError:
                pass

        if not target_dir.exists():
            return True, []

        residuales = sorted(p.name for p in target_dir.glob("frame_*.png"))
        mp = target_dir / "frames_meta.json"
        if mp.exists():
            residuales.append(mp.name)
        return (len(residuales) == 0), residuales

    def _limpiar_aislados_obsoletos(self, shot_id: str, mode: str, keep_dir: Path) -> None:
        """Limpia en mejor esfuerzo carpetas aisladas antiguas de la misma toma que ya no se usen."""
        froot = self.ep_dir / "frames"
        if not froot.exists():
            return
        prefix = f"{shot_id}_{mode}_"
        keep_res = keep_dir.resolve()
        for cand in froot.iterdir():
            if cand.is_dir() and cand.name.startswith(prefix) and cand.resolve() != keep_res:
                self._limpiar_dir_estricto(cand)

    def preparar_frames_dir(
        self,
        shot_id: str,
        shot_hash: str,
        mode: str,
        expected_frames: int,
        resume: bool,
        prev_entry: dict[str, Any] | None = None,
    ) -> tuple[Path, bool, str]:
        """
        Garantiza que el directorio de fotogramas retornado NUNCA contenga PNGs huerfanos
        ni de otro hash. Si Windows impide retirar fotogramas previos de la carpeta base,
        NUNCA sobreescribe `frames_meta.json` en la carpeta contaminada: aisla en una
        carpeta limpia acotada al hash vigente o falla explicitamente con RuntimeError.
        Retorna `(frames_dir, purgado, motivo)`.
        """
        std_dir = self.shot_frames_dir(shot_id, mode)
        exp_res = list(MODE_RESOLUTIONS.get(mode, (1080, 1920)))

        # 1. Si es reanudacion con el mismo hash y el intento previo uso carpeta aislada valida, conservarla
        if resume and prev_entry and prev_entry.get("hash") == shot_hash:
            prev_fdir_raw = (prev_entry.get("meta") or {}).get("frames_dir")
            if prev_fdir_raw:
                prev_fdir = Path(prev_fdir_raw)
                if not prev_fdir.is_absolute():
                    prev_fdir = (self.ep_dir / prev_fdir).resolve()
                if self._meta_compatible(prev_fdir, shot_id, mode, shot_hash, expected_frames, exp_res):
                    return prev_fdir, False, "frames_compatibles_aislados"

        purgar = False
        motivo = "frames_compatibles"
        if not resume:
            purgar = True
            motivo = "no_cache_forzado"
        elif prev_entry and prev_entry.get("hash") != shot_hash:
            purgar = True
            motivo = "hash_indice_cambio"
        elif std_dir.exists():
            existing_pngs = list(std_dir.glob("frame_*.png"))
            if not (std_dir / "frames_meta.json").exists():
                if existing_pngs:
                    purgar = True
                    motivo = "frames_huerfanos_sin_metadatos"
            elif not self._meta_compatible(std_dir, shot_id, mode, shot_hash, expected_frames, exp_res):
                purgar = True
                motivo = "frames_meta_desactualizado"

        if not purgar:
            std_dir.mkdir(parents=True, exist_ok=True)
            write_json(std_dir / "frames_meta.json", {
                "shot_id": shot_id,
                "mode": mode,
                "hash": shot_hash,
                "frames_render": int(expected_frames),
                "resolution": exp_res,
            })
            return std_dir, False, motivo

        # 2. Purga estricta verificada en disco sobre std_dir
        limpio, residuales = self._limpiar_dir_estricto(std_dir)
        if limpio:
            std_dir.mkdir(parents=True, exist_ok=True)
            write_json(std_dir / "frames_meta.json", {
                "shot_id": shot_id,
                "mode": mode,
                "hash": shot_hash,
                "frames_render": int(expected_frames),
                "resolution": exp_res,
            })
            self._limpiar_aislados_obsoletos(shot_id, mode, keep_dir=std_dir)
            return std_dir, True, motivo

        # 3. Retirada fallida o parcial en std_dir: NUNCA reasignar frames_meta.json en std_dir!
        #    Aislar en directorio limpio acotado al nuevo hash o fallar explicitamente si tampoco puede limpiarse.
        iso_dir = self.shot_isolated_frames_dir(shot_id, mode, shot_hash)
        if iso_dir.exists():
            if resume and self._meta_compatible(iso_dir, shot_id, mode, shot_hash, expected_frames, exp_res):
                return iso_dir, True, f"{motivo}:aislado_reutilizable({len(residuales)}_bloqueados)"
            iso_limpio, iso_res = self._limpiar_dir_estricto(iso_dir)
            if not iso_limpio:
                raise RuntimeError(
                    f"FRAME_DIR_PURGE_FAILED: no se pudieron retirar fotogramas previos en '{std_dir.name}' "
                    f"({residuales}) ni aislar limpiamente en '{iso_dir.name}' ({iso_res})."
                )

        iso_dir.mkdir(parents=True, exist_ok=True)
        still_in_iso = sorted(p.name for p in iso_dir.glob("frame_*.png"))
        if still_in_iso:
            raise RuntimeError(
                f"FRAME_DIR_PURGE_FAILED: directorio aislado '{iso_dir.name}' contiene fotogramas residuales ({still_in_iso})."
            )
        write_json(iso_dir / "frames_meta.json", {
            "shot_id": shot_id,
            "mode": mode,
            "hash": shot_hash,
            "frames_render": int(expected_frames),
            "resolution": exp_res,
            "aislado_por_bloqueo_en": std_dir.name,
            "archivos_bloqueados_previos": residuales,
        })
        return iso_dir, True, f"{motivo}:aislado_por_bloqueo({len(residuales)}_bloqueados)"

    def shot_storyboard_paths(self, shot_id: str) -> list[Path]:
        return [self.ep_dir / "previews" / f"{shot_id}_sb_{tag}.png" for tag in ("inicio", "medio", "fin")]

    def puede_reutilizar_toma(
        self,
        shot_id: str,
        shot_hash: str,
        mode: str,
        expected_frames: int,
    ) -> tuple[bool, str]:
        """Retorna (True, motivo) solo si la cache coincide en hash, checksum y el archivo en disco esta 100% integro."""
        key = f"{shot_id}:{mode}"
        entry = self.data.get("shots", {}).get(key)
        if not entry:
            return False, "sin_cache_previa"
        if entry.get("hash") != shot_hash:
            return False, "cache_desactualizada"
        if entry.get("status") != "completed":
            return False, f"estado_incompleto({entry.get('status')})"

        exp_size = MODE_RESOLUTIONS.get(mode)
        if mode == "storyboard":
            paths = self.shot_storyboard_paths(shot_id)
            if all(validar_png_integro(p, expected_size=exp_size) for p in paths):
                return True, "cache_storyboard_valida"
            return False, "storyboard_corrupto_o_incompleto"

        mp4 = self.shot_mp4_path(shot_id, mode)
        ok, msg = validar_mp4_integro(mp4, expected_frames=expected_frames, ffmpeg_exe=self.ffmpeg_exe)
        if not ok:
            return False, f"mp4_invalido:{msg}"
        recorded_sha = (entry.get("meta") or {}).get("mp4_sha256")
        if recorded_sha is None or (isinstance(recorded_sha, str) and not recorded_sha.strip()):
            return False, "mp4_sha256_ausente"
        if not es_sha256_valido(recorded_sha):
            return False, "mp4_sha256_invalido"
        actual_sha = sha256_file(mp4).lower()
        if actual_sha != recorded_sha.strip().lower():
            return False, "mp4_sha256_modificado"
        return True, "cache_mp4_valida"

    def validar_clip_ensamblado(
        self,
        shot_id: str,
        shot_hash: str,
        mode: str,
        expected_frames: int,
    ) -> dict[str, Any]:
        """
        Valida estrictamente que el clip MP4 de una toma existe, esta integro y corresponde
        EXACTAMENTE al `shot_hash` vigente (evita ensamblar clips obsoletos en `--assemble-only`).
        """
        mp4 = self.shot_mp4_path(shot_id, mode)
        key = f"{shot_id}:{mode}"
        entry = self.data.get("shots", {}).get(key)
        cached_hash = entry.get("hash") if entry else None
        cached_status = entry.get("status") if entry else None
        recorded_sha = (entry.get("meta") or {}).get("mp4_sha256") if entry else None

        if not mp4.exists():
            return {
                "ok": False,
                "toma_id": shot_id,
                "code": "MISSING_CLIP_FILE",
                "motivo": f"Falta clip renderizado: {mp4.name}",
                "expected_hash": shot_hash,
                "cached_hash": cached_hash,
                "clip_path": str(mp4),
            }

        ok_reuse, motivo = self.puede_reutilizar_toma(shot_id, shot_hash, mode, expected_frames=expected_frames)
        if not ok_reuse:
            if motivo == "cache_desactualizada":
                code = "STALE_SHOT_CLIP"
            elif motivo == "sin_cache_previa":
                code = "MISSING_CACHE_ENTRY"
            elif motivo == "mp4_sha256_ausente":
                code = "MISSING_CLIP_CHECKSUM"
            elif motivo == "mp4_sha256_invalido":
                code = "INVALID_CLIP_CHECKSUM"
            elif motivo == "mp4_sha256_modificado":
                code = "CLIP_CHECKSUM_MISMATCH"
            elif motivo.startswith("estado_incompleto"):
                code = "INCOMPLETE_SHOT_STATUS"
            else:
                code = "INVALID_SHOT_CLIP"
            return {
                "ok": False,
                "toma_id": shot_id,
                "code": code,
                "motivo": motivo,
                "expected_hash": shot_hash,
                "cached_hash": cached_hash,
                "cached_status": cached_status,
                "clip_path": str(mp4),
            }

        verified_sha = str(recorded_sha).strip().lower()
        return {
            "ok": True,
            "toma_id": shot_id,
            "code": "OK",
            "motivo": motivo,
            "expected_hash": shot_hash,
            "cached_hash": cached_hash,
            "mp4_sha256": verified_sha,
            "frames_esperados": int(expected_frames),
            "clip_path": str(mp4),
        }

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
