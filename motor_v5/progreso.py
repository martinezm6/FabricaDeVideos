"""
Sistema de Progreso Visible, Telemetria en Vivo y Diagnostico Local V5.0.7 para "El Brian".

Proporciona:
  - Registro local consultable en vivo y tras finalizar/fallar:
      * `<ep_dir>/progreso_produccion.json` (snapshot atomico actual)
      * `<ep_dir>/logs/progreso_<run_id>.jsonl` (bitacora cronologica inmutable de eventos)
      * `<ep_dir>/estado_produccion.json` (estado de produccion enriquecido con resumen de progreso)
  - Salida legible en tiempo real por consola (`flush=True`) sin porcentajes simulados.
  - Contabilidad indexada por toma (garantia de cero doble conteo entre trabajo nuevo y cache).
  - Porcentaje global estrictamente `< 100.0` hasta que la salida este terminada y validada (`ok=True`).
  - Tiempo restante estimado (ETA) calculado unicamente con datos reales de fotogramas nuevos;
    cuando no existen datos suficientes reporta `None` (`N/D`) sin inventar cifras.
  - Consumo de memoria RSS con unidad (`MB`) y proceso identificado (`python_orquestador` / `blender_worker`).
  - Deteccion de inactividad/bloqueo y conservacion integra del ultimo avance ante fallos.
  - Consulta de solo lectura via CLI:
      `python -m motor_v5.progreso <carpeta_episodio_o_json> [--watch] [--interval 1.0]`
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import to_relative_posix


def _win_long(p: Path) -> Path:
    s = str(p.resolve())
    if os.name == "nt" and len(s) >= 245 and not s.startswith("\\\\?\\"):
        return Path("\\\\?\\" + s)
    return p


def _now_iso() -> tuple[str, str]:
    now_local = datetime.now().astimezone()
    now_utc = now_local.astimezone(timezone.utc)
    return (
        now_local.isoformat(timespec="milliseconds"),
        now_utc.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    )


def leer_memoria_rss_mb(pid: int | None = None) -> tuple[float | None, str | None]:
    """
    Lee memoria RSS real (WorkingSetSize en Windows, VmRSS en Linux) del proceso indicado en MB.
    Retorna `(rss_mb, None)` si se pudo medir, o `(None, motivo)` si no esta disponible.
    Nunca inventa `0.0` cuando la lectura falla.
    """
    target_pid = os.getpid() if pid is None else int(pid)
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
            k32.OpenProcess.restype = ctypes.c_void_p
            k32.CloseHandle.argtypes = [ctypes.c_void_p]
            k32.CloseHandle.restype = wintypes.BOOL

            fn = getattr(k32, "K32GetProcessMemoryInfo", None)
            if fn is None:
                fn = ctypes.windll.psapi.GetProcessMemoryInfo
            fn.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD]
            fn.restype = wintypes.BOOL

            close_needed = False
            if target_pid == os.getpid():
                handle = k32.GetCurrentProcess()
            else:
                # PROCESS_QUERY_LIMITED_INFORMATION (0x1000) | PROCESS_VM_READ (0x0010)
                handle = k32.OpenProcess(0x1010, False, target_pid)
                if not handle:
                    handle = k32.OpenProcess(0x1000, False, target_pid)
                if not handle:
                    return None, "proceso_no_accesible_o_finalizado"
                close_needed = True

            try:
                pmc = PROCESS_MEMORY_COUNTERS()
                pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
                if fn(handle, ctypes.byref(pmc), pmc.cb):
                    return round(pmc.WorkingSetSize / (1024.0 * 1024.0), 1), None
                return None, "error_consulta_memoria_windows"
            finally:
                if close_needed and handle:
                    k32.CloseHandle(handle)
        except Exception as ex:
            return None, f"no_disponible:{type(ex).__name__}"

    # Fallback POSIX (/proc/<pid>/status)
    try:
        status_p = Path(f"/proc/{target_pid}/status")
        if status_p.exists():
            for line in status_p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("VmRSS:"):
                    parts = line.split()
                    if len(parts) >= 2:
                        kb = float(parts[1])
                        return round(kb / 1024.0, 1), None
    except Exception as ex:
        return None, f"no_disponible:{type(ex).__name__}"
    return None, "no_disponible"


def escritura_atomica_json(path: Path, payload: dict[str, Any], intentos: int = 5) -> bool:
    """Escribe JSON de forma atomica tolerando bloqueos breves de lectura en Windows."""
    raw = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    target = _win_long(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = _win_long(path.with_suffix(f"{path.suffix}.{os.getpid()}.tmp"))
    for i in range(max(1, intentos)):
        try:
            tmp.write_text(raw, encoding="utf-8")
            os.replace(tmp, target)
            return True
        except OSError:
            if i + 1 < intentos:
                time.sleep(0.015 * (i + 1))
    try:
        tmp.unlink(missing_ok=True)
    except OSError:
        pass
    return False


def append_jsonl_seguro(path: Path, payload: dict[str, Any], intentos: int = 4) -> bool:
    """Agrega una linea JSON compacta a una bitacora JSONL sin interrumpir el flujo en bloqueos breves."""
    line = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    target = _win_long(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    for i in range(max(1, intentos)):
        try:
            with target.open("a", encoding="utf-8") as fh:
                fh.write(line)
                fh.flush()
            return True
        except OSError:
            if i + 1 < intentos:
                time.sleep(0.015 * (i + 1))
    return False


def leer_json_tolerante(path: Path, intentos: int = 3) -> dict[str, Any] | None:
    """Lee un archivo JSON tolerando reemplazos atomicos concurrentes en Windows."""
    target = _win_long(path)
    if not target.exists():
        return None
    for i in range(max(1, intentos)):
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
            return None
        except (OSError, json.JSONDecodeError):
            if i + 1 < intentos:
                time.sleep(0.015 * (i + 1))
    return None


def formatear_duracion(segundos: float | None) -> str:
    if segundos is None:
        return "N/D"
    s = max(0.0, float(segundos))
    if s < 60.0:
        return f"{s:.1f}s"
    mins, rem = divmod(int(round(s)), 60)
    if mins < 60:
        return f"{mins}m {rem:02d}s"
    hrs, mins = divmod(mins, 60)
    return f"{hrs}h {mins:02d}m {rem:02d}s"


def calcular_unidades_toma(mode: str, frames_render: int) -> int:
    """Unidades reales de fotogramas que procesa Blender en cada modo sin doble conteo."""
    fr = max(1, int(frames_render))
    if mode == "storyboard":
        return 3
    if mode == "animatic":
        kfs = list(range(1, fr + 1, 6))
        if kfs[-1] != fr:
            kfs.append(fr)
        return len(kfs)
    return fr


class MonitorProgreso:
    """
    Orquesta el registro local y la salida en vivo de progreso real de una ejecucion de episodio.
    """

    def __init__(
        self,
        episodio_id: str,
        run_id: str,
        mode: str,
        ep_dir: Path,
        tomas_plan: list[dict[str, Any]],
        necesita_ensamblado: bool,
        assemble_only: bool = False,
        reporte_destino: Path | None = None,
        reporte_intento: Path | None = None,
        stall_warn_s: float | None = None,
        console_min_interval_s: float = 0.8,
        t0_monotonic: float | None = None,
    ) -> None:
        self.episodio_id = str(episodio_id)
        self.run_id = str(run_id)
        self.mode = str(mode)
        self.ep_dir = Path(ep_dir).resolve()
        self.necesita_ensamblado = bool(necesita_ensamblado)
        self.assemble_only = bool(assemble_only)
        self.reporte_destino = Path(reporte_destino).resolve() if reporte_destino else None
        self.reporte_intento = Path(reporte_intento).resolve() if reporte_intento else None

        env_stall = os.environ.get("EL_BRIAN_STALL_WARN_S")
        if stall_warn_s is not None:
            self.stall_warn_s = float(stall_warn_s)
        elif env_stall:
            try:
                self.stall_warn_s = max(1.0, float(env_stall))
            except ValueError:
                self.stall_warn_s = 120.0
        else:
            self.stall_warn_s = 120.0

        self.console_min_interval_s = max(0.0, float(console_min_interval_s))
        self.snapshot_path = self.ep_dir / "progreso_produccion.json"
        self.estado_path = self.ep_dir / "estado_produccion.json"
        self.historial_path = self.ep_dir / "logs" / f"progreso_{self.run_id}.jsonl"

        self._t0 = time.perf_counter() if t0_monotonic is None else float(t0_monotonic)
        iso_loc, iso_utc = _now_iso()
        self.fecha_inicio_iso = iso_loc
        self.fecha_inicio_utc = iso_utc

        self.estado = "in_progress"
        self.ok = False
        self.etapa = "planificacion"
        self.etapa_detalle: str | None = None
        self.secuencia = 0

        self.toma_actual_id: str | None = None
        self.toma_actual_indice: int = 0
        self.attempt_actual_id: str | None = None
        self._toma_t0: float | None = None

        # Estado indexado por toma: imposibilita matematicamente el doble conteo
        self._orden_tomas: list[str] = []
        self._tomas: dict[str, dict[str, Any]] = {}
        for idx, tp in enumerate(tomas_plan, start=1):
            sid = str(tp["id"])
            ft = max(0, int(tp.get("frames_totales", 0)))
            fs = max(0, int(tp.get("frames_salida", ft)))
            self._orden_tomas.append(sid)
            self._tomas[sid] = {
                "toma_id": sid,
                "indice": idx,
                "estado": "pending",
                "attempt_id": None,
                "desde_cache": False,
                "motivo_cache": None,
                "frames_totales": ft,
                "frames_salida": fs,
                "frames_nuevos": 0,
                "frames_reutilizados": 0,
                "frames_procesados": 0,
                "frame_actual": None,
                "porcentaje": 0.0,
                "tiempo_render_frames_s": 0.0,
                "tiempo_construccion_s": 0.0,
                "tiempo_toma_s": 0.0,
                "error_code": None,
                "error": None,
            }

        # Seguimiento de ensamblado / QC
        self._clips_validados = 0
        self._ensamblado_paso = 0
        self._ensamblado_total_pasos = 0
        self._ensamblado_desc: str | None = None
        self._ultimo_porcentaje_global = 0.0

        # Memoria por proceso con unidad explicita
        self._orq_pid = os.getpid()
        self._orq_pico_mb: float | None = None
        self._worker_pid: int | None = None
        self._worker_toma_id: str | None = None
        self._worker_rss_mb: float | None = None
        self._worker_pico_mb: float | None = None
        self._worker_mem_fuente: str | None = None
        self._pico_global_mb: float | None = None

        # Deteccion de bloqueos / diagnostico de fallos
        self._ultimo_avance_ts = time.perf_counter()
        self._ultimo_avance_iso = iso_loc
        self._ultimo_avance_firma: tuple[Any, ...] = ()
        self._bloqueo_activo = False
        self._bloqueo_motivo: str | None = None
        self._ultimo_console_ts = 0.0
        self._ultimo_console_clave: tuple[Any, ...] = ()

        self.diagnostico_fallo: dict[str, Any] | None = None
        self.video_final: str | None = None

    def _actualizar_memoria(
        self,
        worker_pid: int | None = None,
        worker_rss_mb: float | None = None,
        worker_pico_mb: float | None = None,
        worker_fuente: str | None = None,
        worker_activo: bool = False,
    ) -> dict[str, Any]:
        orq_rss, orq_err = leer_memoria_rss_mb(self._orq_pid)
        if orq_rss is not None:
            self._orq_pico_mb = orq_rss if self._orq_pico_mb is None else max(self._orq_pico_mb, orq_rss)
            self._pico_global_mb = orq_rss if self._pico_global_mb is None else max(self._pico_global_mb, orq_rss)

        w_rss: float | None = None
        w_err: str | None = None
        w_fuente = worker_fuente
        if worker_activo:
            if worker_pid is not None:
                self._worker_pid = int(worker_pid)
            self._worker_toma_id = self.toma_actual_id
            if worker_rss_mb is not None and worker_rss_mb > 0:
                w_rss = round(float(worker_rss_mb), 1)
                w_fuente = w_fuente or "worker_reporte_vivo"
            elif self._worker_pid is not None:
                w_rss, w_err = leer_memoria_rss_mb(self._worker_pid)
                if w_rss is not None:
                    w_fuente = w_fuente or "consulta_so_pid_blender"
            if w_rss is not None:
                self._worker_rss_mb = w_rss
                cand_pico = w_rss if worker_pico_mb is None else max(w_rss, round(float(worker_pico_mb), 1))
                self._worker_pico_mb = cand_pico if self._worker_pico_mb is None else max(self._worker_pico_mb, cand_pico)
                self._pico_global_mb = cand_pico if self._pico_global_mb is None else max(self._pico_global_mb, cand_pico)
                self._worker_mem_fuente = w_fuente
        else:
            self._worker_rss_mb = None
            w_err = "sin_proceso_blender_activo"

        worker_disponible = worker_activo and (w_rss is not None)
        principal = "blender_worker" if worker_disponible else ("python_orquestador" if orq_rss is not None else "no_disponible")
        rss_activa = w_rss if worker_disponible else orq_rss

        return {
            "unidad": "MB",
            "orquestador": {
                "proceso": "python_orquestador",
                "pid": self._orq_pid,
                "rss_mb": orq_rss,
                "pico_rss_mb": self._orq_pico_mb,
                "disponible": orq_rss is not None,
                "motivo_no_disponible": orq_err,
            },
            "worker_blender": {
                "proceso": "blender_worker",
                "pid": self._worker_pid if worker_activo else None,
                "toma_id": self._worker_toma_id if worker_activo else None,
                "activo": bool(worker_activo),
                "rss_mb": w_rss if worker_disponible else None,
                "pico_rss_mb": self._worker_pico_mb,
                "fuente": self._worker_mem_fuente if worker_disponible else None,
                "disponible": worker_disponible,
                "motivo_no_disponible": None if worker_disponible else (w_err or "no_disponible"),
            },
            "proceso_principal_activo": principal,
            "rss_activa_mb": rss_activa,
            "pico_rss_global_mb": self._pico_global_mb,
        }

    def _totales_episodio(self) -> dict[str, int]:
        tomas_totales = len(self._orden_tomas)
        tomas_comp = sum(1 for t in self._tomas.values() if t["estado"] in ("completed", "cached"))
        tomas_cache = sum(1 for t in self._tomas.values() if t["estado"] == "cached")
        tomas_nuevas = sum(1 for t in self._tomas.values() if t["estado"] == "completed")
        tomas_fallidas = sum(1 for t in self._tomas.values() if t["estado"] == "failed")

        ep_totales = sum(t["frames_totales"] for t in self._tomas.values())
        ep_reut = sum(t["frames_reutilizados"] for t in self._tomas.values())
        ep_nuevos = sum(t["frames_nuevos"] for t in self._tomas.values())
        ep_proc = sum(t["frames_procesados"] for t in self._tomas.values())
        return {
            "tomas_totales": tomas_totales,
            "tomas_completadas": tomas_comp,
            "tomas_reutilizadas_cache": tomas_cache,
            "tomas_renderizadas_nuevas": tomas_nuevas,
            "tomas_fallidas": tomas_fallidas,
            "episodio_fotogramas_totales": ep_totales,
            "episodio_fotogramas_reutilizados": ep_reut,
            "episodio_fotogramas_nuevos": ep_nuevos,
            "episodio_fotogramas_procesados": ep_proc,
        }

    def _calcular_porcentaje_global(self, tot: dict[str, int]) -> float:
        # Reservar 100.0 % estrictamente para la salida terminada y validada
        if self.estado == "ok" and self.ok:
            return 100.0
        if self.estado == "failed":
            return min(99.9, self._ultimo_porcentaje_global)

        ep_tot = tot["episodio_fotogramas_totales"]
        ep_proc = tot["episodio_fotogramas_procesados"]
        tomas_tot = max(1, tot["tomas_totales"])

        if self.assemble_only:
            if self.etapa in ("planificacion", "validacion_ensamblado"):
                pct = (self._clips_validados / tomas_tot) * 50.0
            elif self.etapa == "ensamblado_video":
                frac = self._ensamblado_paso / max(1, self._ensamblado_total_pasos)
                pct = 50.0 + frac * 40.0
            elif self.etapa == "control_calidad":
                pct = 95.0
            else:
                pct = self._ultimo_porcentaje_global
            val = round(min(99.0, max(0.0, pct)), 1)
            self._ultimo_porcentaje_global = max(self._ultimo_porcentaje_global, val)
            return self._ultimo_porcentaje_global

        if self.mode == "validate":
            return 0.0

        raw_ratio = (ep_proc / ep_tot) if ep_tot > 0 else 0.0
        if self.necesita_ensamblado:
            if self.etapa == "control_calidad":
                pct = 99.0
            elif self.etapa == "ensamblado_video":
                frac = self._ensamblado_paso / max(1, self._ensamblado_total_pasos)
                pct = 95.5 + frac * 3.0
            elif self.etapa == "validacion_ensamblado":
                pct = max(95.0, raw_ratio * 95.0)
            else:
                pct = min(95.0, raw_ratio * 95.0)
        else:
            pct = min(99.0, raw_ratio * 99.0)

        val = round(min(99.0, max(0.0, pct)), 1)
        self._ultimo_porcentaje_global = max(self._ultimo_porcentaje_global, val)
        return self._ultimo_porcentaje_global

    def _calcular_eta(self, tot: dict[str, int]) -> dict[str, Any]:
        if self.estado == "ok" and self.ok:
            return {
                "tiempo_restante_estimado_s": 0.0,
                "tiempo_restante_toma_estimado_s": 0.0,
                "eta_disponible": True,
                "eta_motivo": "completado",
                "segundos_por_fotograma_nuevo": None,
            }
        if self.estado == "failed":
            return {
                "tiempo_restante_estimado_s": None,
                "tiempo_restante_toma_estimado_s": None,
                "eta_disponible": False,
                "eta_motivo": "ejecucion_fallida",
                "segundos_por_fotograma_nuevo": None,
            }

        frames_nuevos_medidos = 0
        tiempo_nuevos_s = 0.0
        for t in self._tomas.values():
            if t["frames_nuevos"] > 0 and t["tiempo_render_frames_s"] > 0.02:
                frames_nuevos_medidos += t["frames_nuevos"]
                tiempo_nuevos_s += t["tiempo_render_frames_s"]

        cur = self._tomas.get(self.toma_actual_id) if self.toma_actual_id else None
        rest_toma = max(0, cur["frames_totales"] - cur["frames_procesados"]) if cur else 0
        pend_otras = sum(t["frames_totales"] for t in self._tomas.values() if t["estado"] == "pending")
        rest_global = rest_toma + pend_otras

        if frames_nuevos_medidos < 1 or tiempo_nuevos_s <= 0.02:
            motivo = (
                "solo_cache_sin_fotogramas_nuevos_medidos"
                if tot["tomas_reutilizadas_cache"] > 0 or self.assemble_only
                else "sin_fotogramas_nuevos_medidos_aun"
            )
            return {
                "tiempo_restante_estimado_s": None,
                "tiempo_restante_toma_estimado_s": None,
                "eta_disponible": False,
                "eta_motivo": motivo,
                "segundos_por_fotograma_nuevo": None,
            }

        tasa_global = tiempo_nuevos_s / float(frames_nuevos_medidos)
        eta_toma: float | None = None
        if cur is not None:
            if cur["frames_nuevos"] >= 1 and cur["tiempo_render_frames_s"] > 0.02:
                tasa_toma = cur["tiempo_render_frames_s"] / float(cur["frames_nuevos"])
                eta_toma = round(rest_toma * tasa_toma, 1)
            else:
                eta_toma = round(rest_toma * tasa_global, 1)

        eta_global = round(rest_global * tasa_global, 1)
        return {
            "tiempo_restante_estimado_s": eta_global,
            "tiempo_restante_toma_estimado_s": eta_toma,
            "eta_disponible": True,
            "eta_motivo": "tasa_real_fotogramas_nuevos",
            "segundos_por_fotograma_nuevo": round(tasa_global, 3),
        }

    def _construir_snapshot(
        self,
        worker_pid: int | None = None,
        worker_rss_mb: float | None = None,
        worker_pico_mb: float | None = None,
        worker_fuente: str | None = None,
        worker_activo: bool = False,
        evento_tipo: str = "avance",
    ) -> dict[str, Any]:
        iso_loc, iso_utc = _now_iso()
        now_mono = time.perf_counter()
        elapsed_s = round(max(0.0, now_mono - self._t0), 2)
        toma_elapsed_s = round(max(0.0, now_mono - self._toma_t0), 2) if self._toma_t0 is not None else 0.0

        tot = self._totales_episodio()
        cur = self._tomas.get(self.toma_actual_id) if self.toma_actual_id else None
        pct_toma = cur["porcentaje"] if cur else (100.0 if (self.estado == "ok" and self.ok) else 0.0)
        pct_global = self._calcular_porcentaje_global(tot)
        eta_info = self._calcular_eta(tot)
        mem_info = self._actualizar_memoria(
            worker_pid=worker_pid,
            worker_rss_mb=worker_rss_mb,
            worker_pico_mb=worker_pico_mb,
            worker_fuente=worker_fuente,
            worker_activo=worker_activo,
        )

        # Deteccion de bloqueo por inactividad real
        firma_avance = (
            self.estado,
            self.etapa,
            self.toma_actual_id,
            tot["episodio_fotogramas_procesados"],
            self._clips_validados,
            self._ensamblado_paso,
        )
        if firma_avance != self._ultimo_avance_firma:
            self._ultimo_avance_firma = firma_avance
            self._ultimo_avance_ts = now_mono
            self._ultimo_avance_iso = iso_loc
            self._bloqueo_activo = False
            self._bloqueo_motivo = None
        else:
            sin_avance = now_mono - self._ultimo_avance_ts
            if self.estado == "in_progress" and sin_avance >= self.stall_warn_s:
                self._bloqueo_activo = True
                self._bloqueo_motivo = (
                    f"Sin avance de fotogramas ni etapa durante {sin_avance:.1f}s "
                    f"(umbral={self.stall_warn_s:.1f}s) en etapa '{self.etapa}', toma '{self.toma_actual_id}'."
                )

        sin_avance_s = round(max(0.0, now_mono - self._ultimo_avance_ts), 2)
        self.secuencia += 1

        tomas_reutilizadas_ids = [t["toma_id"] for t in self._tomas.values() if t["estado"] == "cached"]
        snap: dict[str, Any] = {
            "version_motor": MOTOR_VERSION,
            "secuencia": self.secuencia,
            "evento": evento_tipo,
            "fecha_inicio_iso": self.fecha_inicio_iso,
            "fecha_actualizacion_iso": iso_loc,
            "fecha_actualizacion_utc": iso_utc,
            "episodio_id": self.episodio_id,
            "run_id": self.run_id,
            "attempt_id": self.attempt_actual_id,
            "modo_produccion": self.mode,
            "assemble_only": self.assemble_only,
            "estado": self.estado,
            "ok": self.ok,
            "etapa": self.etapa,
            "etapa_detalle": self.etapa_detalle,
            "toma_actual_id": self.toma_actual_id,
            "toma_actual_indice": self.toma_actual_indice,
            "tomas_totales": tot["tomas_totales"],
            "tomas_completadas": tot["tomas_completadas"],
            "tomas_reutilizadas_cache": tot["tomas_reutilizadas_cache"],
            "tomas_reutilizadas_ids": tomas_reutilizadas_ids,
            "tomas_renderizadas_nuevas": tot["tomas_renderizadas_nuevas"],
            "tomas_fallidas": tot["tomas_fallidas"],
            "toma_fotograma_actual": cur["frame_actual"] if cur else None,
            "toma_fotogramas_procesados": cur["frames_procesados"] if cur else 0,
            "toma_fotogramas_nuevos": cur["frames_nuevos"] if cur else 0,
            "toma_fotogramas_reutilizados": cur["frames_reutilizados"] if cur else 0,
            "toma_fotogramas_totales": cur["frames_totales"] if cur else 0,
            "porcentaje_toma": pct_toma,
            "episodio_fotogramas_procesados": tot["episodio_fotogramas_procesados"],
            "episodio_fotogramas_nuevos": tot["episodio_fotogramas_nuevos"],
            "episodio_fotogramas_reutilizados": tot["episodio_fotogramas_reutilizados"],
            "episodio_fotogramas_totales": tot["episodio_fotogramas_totales"],
            "porcentaje_global": pct_global,
            "tiempo_transcurrido_s": elapsed_s,
            "tiempo_toma_transcurrido_s": toma_elapsed_s,
            "tiempo_restante_estimado_s": eta_info["tiempo_restante_estimado_s"],
            "tiempo_restante_toma_estimado_s": eta_info["tiempo_restante_toma_estimado_s"],
            "eta_disponible": eta_info["eta_disponible"],
            "eta_motivo": eta_info["eta_motivo"],
            "segundos_por_fotograma_nuevo": eta_info["segundos_por_fotograma_nuevo"],
            "memoria": mem_info,
            "bloqueo": {
                "detectado": self._bloqueo_activo,
                "sin_avance_s": sin_avance_s,
                "umbral_alerta_s": self.stall_warn_s,
                "ultimo_avance_iso": self._ultimo_avance_iso,
                "motivo": self._bloqueo_motivo,
            },
            "diagnostico_fallo": self.diagnostico_fallo,
            "archivos": {
                "progreso_snapshot": to_relative_posix(self.snapshot_path),
                "progreso_historial_jsonl": to_relative_posix(self.historial_path),
                "estado_produccion": to_relative_posix(self.estado_path),
                "reporte_destino": to_relative_posix(self.reporte_destino) if self.reporte_destino else None,
                "reporte_intento": to_relative_posix(self.reporte_intento) if self.reporte_intento else None,
                "video_final": self.video_final,
            },
            "detalle_tomas": [dict(self._tomas[sid]) for sid in self._orden_tomas],
        }
        return snap

    def _emitir_consola(self, snap: dict[str, Any], force: bool = False) -> None:
        now = time.perf_counter()
        clave = (
            snap["estado"],
            snap["etapa"],
            snap["toma_actual_id"],
            snap.get("attempt_id"),
            snap["toma_fotogramas_procesados"],
            snap["porcentaje_global"],
            snap["bloqueo"]["detectado"],
        )
        if not force:
            if clave == self._ultimo_console_clave:
                return
            if (now - self._ultimo_console_ts) < self.console_min_interval_s:
                return

        self._ultimo_console_ts = now
        self._ultimo_console_clave = clave

        attempt_txt = str(snap["attempt_id"]) if snap.get("attempt_id") else "N/D"
        toma_txt = (
            f"{snap['toma_actual_indice']}/{snap['tomas_totales']} {snap['toma_actual_id']}"
            if snap["toma_actual_id"]
            else f"-/{snap['tomas_totales']}"
        )
        if snap["toma_actual_id"] and snap["toma_fotogramas_totales"] > 0:
            frames_txt = (
                f"f {snap['toma_fotogramas_procesados']}/{snap['toma_fotogramas_totales']} "
                f"(+{snap['toma_fotogramas_nuevos']} nuevos, {snap['toma_fotogramas_reutilizados']} cache) "
                f"{snap['porcentaje_toma']:.1f}%"
            )
        else:
            frames_txt = (
                f"ep {snap['episodio_fotogramas_procesados']}/{snap['episodio_fotogramas_totales']} "
                f"(+{snap['episodio_fotogramas_nuevos']} nuevos, {snap['episodio_fotogramas_reutilizados']} cache)"
            )

        mem = snap["memoria"]
        if mem["rss_activa_mb"] is not None:
            pid_act = (
                mem["worker_blender"]["pid"]
                if mem["proceso_principal_activo"] == "blender_worker"
                else mem["orquestador"]["pid"]
            )
            mem_txt = f"{mem['rss_activa_mb']:.1f} {mem['unidad']} ({mem['proceso_principal_activo']} PID {pid_act})"
        else:
            mem_txt = "N/D"

        eta_txt = formatear_duracion(snap["tiempo_restante_estimado_s"])
        elap_txt = formatear_duracion(snap["tiempo_transcurrido_s"])
        cache_txt = f"cache_tomas={snap['tomas_reutilizadas_cache']}/{snap['tomas_totales']}"

        extra = ""
        if snap["bloqueo"]["detectado"]:
            extra += f" | [ALERTA_BLOQUEO] sin_avance={snap['bloqueo']['sin_avance_s']:.1f}s"
        if snap["diagnostico_fallo"]:
            df = snap["diagnostico_fallo"]
            extra += f" | [FALLO:{df.get('error_code') or 'ERROR'}] {df.get('error')}"

        linea = (
            f"[PROGRESO] {snap['episodio_id']} | {snap['run_id']} | attempt={attempt_txt} | etapa={snap['etapa']} | "
            f"toma {toma_txt} | {frames_txt} | global={snap['porcentaje_global']:.1f}% | "
            f"t={elap_txt} | ETA={eta_txt} | mem={mem_txt} | {cache_txt}{extra}"
        )
        print(linea, flush=True)

    def _persistir(self, snap: dict[str, Any], escribir_historial: bool = True) -> dict[str, Any]:
        escritura_atomica_json(self.snapshot_path, snap)
        if escribir_historial:
            # Linea compacta con todos los indicadores clave (sin duplicar detalle_tomas completo)
            ev = {k: v for k, v in snap.items() if k != "detalle_tomas"}
            append_jsonl_seguro(self.historial_path, ev)

        estado_doc: dict[str, Any] = {
            "ok": snap["ok"],
            "estado": snap["estado"],
            "version_motor": MOTOR_VERSION,
            "run_id": self.run_id,
            "attempt_id": self.attempt_actual_id,
            "fecha_inicio_iso": self.fecha_inicio_iso,
            "fecha_actualizacion_iso": snap["fecha_actualizacion_iso"],
            "episodio_id": self.episodio_id,
            "mode": self.mode,
            "assemble_only": self.assemble_only,
            "etapa": snap["etapa"],
            "toma_actual_id": snap["toma_actual_id"],
            "toma_actual_indice": snap["toma_actual_indice"],
            "tomas_totales": snap["tomas_totales"],
            "tomas_reutilizadas_cache": snap["tomas_reutilizadas_cache"],
            "porcentaje_toma": snap["porcentaje_toma"],
            "porcentaje_global": snap["porcentaje_global"],
            "tiempo_transcurrido_s": snap["tiempo_transcurrido_s"],
            "tiempo_restante_estimado_s": snap["tiempo_restante_estimado_s"],
            "memoria": snap["memoria"],
            "bloqueo": snap["bloqueo"],
            "video": snap["archivos"]["video_final"],
            "reporte": str(self.reporte_destino) if self.reporte_destino else None,
            "reporte_destino": snap["archivos"]["reporte_destino"],
            "reporte_intento": str(self.reporte_intento) if self.reporte_intento else None,
            "progreso_archivo": snap["archivos"]["progreso_snapshot"],
            "progreso_historial": snap["archivos"]["progreso_historial_jsonl"],
        }
        if self.diagnostico_fallo:
            estado_doc["etapa_fallo"] = self.diagnostico_fallo.get("etapa_fallo")
            estado_doc["toma_fallida"] = self.diagnostico_fallo.get("toma_fallida")
            estado_doc["error_code"] = self.diagnostico_fallo.get("error_code")
            estado_doc["error"] = self.diagnostico_fallo.get("error")
            if self.diagnostico_fallo.get("clips_invalidos") is not None:
                estado_doc["clips_invalidos"] = self.diagnostico_fallo["clips_invalidos"]
        escritura_atomica_json(self.estado_path, estado_doc)
        return snap

    # --- API de transiciones reales del motor ---

    def iniciar(self, etapa: str = "planificacion", detalle: str | None = None) -> dict[str, Any]:
        self.etapa = etapa
        self.etapa_detalle = detalle
        snap = self._construir_snapshot(evento_tipo="inicio")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def actualizar_etapa(
        self,
        etapa: str,
        detalle: str | None = None,
        toma_id: str | None = None,
        force_console: bool = True,
    ) -> dict[str, Any]:
        self.etapa = etapa
        self.etapa_detalle = detalle
        if toma_id is not None and toma_id in self._tomas:
            self.toma_actual_id = toma_id
            self.toma_actual_indice = self._tomas[toma_id]["indice"]
        elif etapa in ("planificacion", "validacion_ensamblado", "ensamblado_video", "control_calidad"):
            self.attempt_actual_id = None
        snap = self._construir_snapshot(evento_tipo="etapa")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=force_console)
        return snap

    def marcar_toma_cache_hit(
        self,
        shot_id: str,
        frames_reutilizados: int,
        motivo: str = "cache_valida",
    ) -> dict[str, Any]:
        t = self._tomas[shot_id]
        self.toma_actual_id = shot_id
        self.toma_actual_indice = t["indice"]
        self.attempt_actual_id = None
        self._toma_t0 = time.perf_counter()
        self.etapa = "cache_toma"
        self.etapa_detalle = motivo

        reut = max(0, min(int(frames_reutilizados), t["frames_totales"]))
        t["estado"] = "cached"
        t["desde_cache"] = True
        t["motivo_cache"] = motivo
        t["frames_reutilizados"] = reut
        t["frames_nuevos"] = 0
        t["frames_procesados"] = reut
        t["frame_actual"] = reut if reut > 0 else None
        t["porcentaje"] = 100.0
        t["tiempo_toma_s"] = 0.0

        snap = self._construir_snapshot(evento_tipo="cache_hit")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def iniciar_toma(
        self,
        shot_id: str,
        attempt_id: str,
        etapa: str = "preparacion_cache",
        detalle: str | None = None,
    ) -> dict[str, Any]:
        t = self._tomas[shot_id]
        self.toma_actual_id = shot_id
        self.toma_actual_indice = t["indice"]
        self.attempt_actual_id = attempt_id
        self._toma_t0 = time.perf_counter()
        self.etapa = etapa
        self.etapa_detalle = detalle

        t["estado"] = "in_progress"
        t["attempt_id"] = attempt_id
        t["desde_cache"] = False
        t["frames_nuevos"] = 0
        t["frames_reutilizados"] = 0
        t["frames_procesados"] = 0
        t["frame_actual"] = None
        t["porcentaje"] = 0.0

        snap = self._construir_snapshot(evento_tipo="inicio_toma")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def actualizar_desde_worker(
        self,
        shot_id: str,
        worker_pid: int,
        wdata: dict[str, Any] | None,
        forzar_registro: bool = False,
    ) -> dict[str, Any] | None:
        t = self._tomas[shot_id]
        self.toma_actual_id = shot_id
        self.toma_actual_indice = t["indice"]

        prev_etapa = self.etapa
        prev_proc = t["frames_procesados"]
        prev_nuevos = t["frames_nuevos"]
        prev_reut = t["frames_reutilizados"]
        prev_bloq = self._bloqueo_activo

        w_rss: float | None = None
        w_pico: float | None = None
        w_fuente: str | None = None

        if wdata:
            ew = str(wdata.get("etapa_worker") or "").strip()
            if ew:
                self.etapa = ew
            self.etapa_detalle = wdata.get("detalle")

            ft = t["frames_totales"]
            w_reut = int(wdata.get("frames_reutilizados", t["frames_reutilizados"]) or 0)
            w_nuevos = int(wdata.get("frames_renderizados", t["frames_nuevos"]) or 0)
            w_reut = max(0, min(w_reut, ft))
            w_nuevos = max(0, min(w_nuevos, ft - w_reut))
            w_proc = w_reut + w_nuevos

            t["frames_reutilizados"] = w_reut
            t["frames_nuevos"] = w_nuevos
            t["frames_procesados"] = w_proc
            if wdata.get("frame_actual") is not None:
                t["frame_actual"] = int(wdata["frame_actual"])
            if ft > 0:
                t["porcentaje"] = round(min(99.9, (w_proc / float(ft)) * 100.0), 1)
            if wdata.get("tiempo_render_frames_s") is not None:
                t["tiempo_render_frames_s"] = max(0.0, float(wdata["tiempo_render_frames_s"]))
            if wdata.get("tiempo_construccion_s") is not None:
                t["tiempo_construccion_s"] = max(0.0, float(wdata["tiempo_construccion_s"]))
            if self._toma_t0 is not None:
                t["tiempo_toma_s"] = round(max(0.0, time.perf_counter() - self._toma_t0), 2)

            if wdata.get("rss_mb") is not None:
                w_rss = float(wdata["rss_mb"])
                w_fuente = "worker_reporte_vivo"
            if wdata.get("pico_rss_mb") is not None:
                w_pico = float(wdata["pico_rss_mb"])

        cambio_real = (
            forzar_registro
            or (self.etapa != prev_etapa)
            or (t["frames_procesados"] != prev_proc)
            or (t["frames_nuevos"] != prev_nuevos)
            or (t["frames_reutilizados"] != prev_reut)
        )

        # Detectar alerta de bloqueo aunque no haya habido cambio
        now_mono = time.perf_counter()
        alerta_nueva = (not prev_bloq) and (
            self.estado == "in_progress" and (now_mono - self._ultimo_avance_ts) >= self.stall_warn_s
        )
        if not cambio_real and not alerta_nueva:
            return None

        ev_tipo = "alerta_bloqueo" if (alerta_nueva and not cambio_real) else "progreso_worker"
        snap = self._construir_snapshot(
            worker_pid=worker_pid,
            worker_rss_mb=w_rss,
            worker_pico_mb=w_pico,
            worker_fuente=w_fuente,
            worker_activo=True,
            evento_tipo=ev_tipo,
        )
        self._persistir(snap, escribir_historial=True)
        force_con = (self.etapa != prev_etapa) or alerta_nueva or forzar_registro
        self._emitir_consola(snap, force=force_con)
        return snap

    def completar_toma(
        self,
        shot_id: str,
        frames_renderizados: int,
        frames_reutilizados: int,
        tiempo_construccion_s: float = 0.0,
        tiempo_render_s: float = 0.0,
        memoria_rss_mb: float | None = None,
    ) -> dict[str, Any]:
        t = self._tomas[shot_id]
        self.toma_actual_id = shot_id
        self.toma_actual_indice = t["indice"]
        self.etapa = "toma_completada"
        self.etapa_detalle = f"{shot_id} validada y guardada en cache"

        ft = t["frames_totales"]
        reut = max(0, min(int(frames_reutilizados), ft))
        nuevos = max(0, min(int(frames_renderizados), ft - reut))
        t["estado"] = "completed"
        t["desde_cache"] = False
        t["frames_reutilizados"] = reut
        t["frames_nuevos"] = nuevos
        t["frames_procesados"] = reut + nuevos
        t["porcentaje"] = 100.0
        t["tiempo_construccion_s"] = round(max(0.0, float(tiempo_construccion_s)), 3)
        if t["tiempo_render_frames_s"] <= 0.0 and tiempo_render_s > 0.0:
            t["tiempo_render_frames_s"] = round(float(tiempo_render_s), 3)
        if self._toma_t0 is not None:
            t["tiempo_toma_s"] = round(max(0.0, time.perf_counter() - self._toma_t0), 2)
        if memoria_rss_mb is not None and memoria_rss_mb > 0:
            m = round(float(memoria_rss_mb), 1)
            self._worker_pico_mb = m if self._worker_pico_mb is None else max(self._worker_pico_mb, m)
            self._pico_global_mb = m if self._pico_global_mb is None else max(self._pico_global_mb, m)

        snap = self._construir_snapshot(worker_activo=False, evento_tipo="toma_completada")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def actualizar_validacion_clip(self, shot_id: str, ok_clip: bool, frames_esperados: int) -> dict[str, Any]:
        self.etapa = "validacion_ensamblado"
        self.attempt_actual_id = None
        self.toma_actual_id = shot_id
        if shot_id in self._tomas:
            t = self._tomas[shot_id]
            self.toma_actual_indice = t["indice"]
            if ok_clip:
                self._clips_validados += 1
                if self.assemble_only:
                    reut = max(0, min(int(frames_esperados), t["frames_totales"]))
                    t["estado"] = "cached"
                    t["desde_cache"] = True
                    t["frames_reutilizados"] = reut
                    t["frames_nuevos"] = 0
                    t["frames_procesados"] = reut
                    t["porcentaje"] = 100.0
        self.etapa_detalle = f"clip {shot_id}: {'ok' if ok_clip else 'rechazado'}"
        snap = self._construir_snapshot(evento_tipo="validacion_clip")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=False)
        return snap

    def actualizar_ensamblado(self, paso: int, total_pasos: int, descripcion: str) -> dict[str, Any]:
        self.etapa = "ensamblado_video"
        self.attempt_actual_id = None
        self._ensamblado_paso = max(0, int(paso))
        self._ensamblado_total_pasos = max(1, int(total_pasos))
        self._ensamblado_desc = descripcion
        self.etapa_detalle = f"paso {self._ensamblado_paso}/{self._ensamblado_total_pasos}: {descripcion}"
        snap = self._construir_snapshot(evento_tipo="ensamblado")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def marcar_fallo(
        self,
        etapa_fallo: str,
        error_code: str | None,
        error: str,
        toma_fallida: str | None = None,
        attempt_id: str | None = None,
        log_toma: str | None = None,
        clips_invalidos: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        iso_loc, iso_utc = _now_iso()
        self.estado = "failed"
        self.ok = False
        self.etapa = etapa_fallo
        self.etapa_detalle = f"fallo:{error_code or 'ERROR'}"
        if attempt_id is not None:
            self.attempt_actual_id = attempt_id
        elif etapa_fallo in ("compilacion_y_validacion", "validacion_ensamblado", "ensamblado_video", "control_calidad"):
            self.attempt_actual_id = None
        if toma_fallida and toma_fallida in self._tomas:
            self.toma_actual_id = toma_fallida
            self.toma_actual_indice = self._tomas[toma_fallida]["indice"]
            t = self._tomas[toma_fallida]
            t["estado"] = "failed"
            t["error_code"] = error_code
            t["error"] = error
            # Nunca marcar 100% en una toma fallida
            if t["porcentaje"] >= 100.0:
                t["porcentaje"] = 99.9
        elif toma_fallida and not self.toma_actual_id:
            self.toma_actual_id = toma_fallida

        self.diagnostico_fallo = {
            "fecha_fallo_iso": iso_loc,
            "fecha_fallo_utc": iso_utc,
            "etapa_fallo": etapa_fallo,
            "toma_fallida": toma_fallida or self.toma_actual_id,
            "attempt_id": self.attempt_actual_id,
            "error_code": error_code,
            "error": error,
            "log_toma": log_toma,
            "clips_invalidos": clips_invalidos,
        }

        snap = self._construir_snapshot(worker_activo=False, evento_tipo="fallo")
        # Doble salvaguarda: jamas 100% en fallo
        if snap["porcentaje_global"] >= 100.0:
            snap["porcentaje_global"] = 99.9
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap

    def marcar_completado(
        self,
        video: Path | None = None,
        reporte: Path | None = None,
    ) -> dict[str, Any]:
        self.estado = "ok"
        self.ok = True
        self.etapa = "completado"
        self.etapa_detalle = "salida_terminada_y_validada"
        self.attempt_actual_id = None
        self.video_final = to_relative_posix(video) if (video and Path(video).exists()) else None
        if reporte is not None:
            self.reporte_destino = Path(reporte).resolve()
        self._ultimo_porcentaje_global = 100.0

        snap = self._construir_snapshot(worker_activo=False, evento_tipo="completado")
        self._persistir(snap, escribir_historial=True)
        self._emitir_consola(snap, force=True)
        return snap


def resumir_progreso_para_reporte(monitor: MonitorProgreso | None) -> dict[str, Any] | None:
    if monitor is None:
        return None
    return {
        "snapshot_json": to_relative_posix(monitor.snapshot_path),
        "historial_jsonl": to_relative_posix(monitor.historial_path),
        "estado_produccion_json": to_relative_posix(monitor.estado_path),
        "eventos_registrados": monitor.secuencia,
        "pico_rss_global_mb": monitor._pico_global_mb,
        "unidad_memoria": "MB",
    }


def _fmt_val(val: Any, suffix: str = "") -> str:
    if val is None or (isinstance(val, str) and not val.strip()):
        return "N/D"
    return f"{val}{suffix}"


def _imprimir_consulta(snap: dict[str, Any]) -> None:
    mem = snap.get("memoria") or {}
    unidad_mem = mem.get("unidad") or "MB"
    orq = mem.get("orquestador") or {}
    wrk = mem.get("worker_blender") or {}
    bloq = snap.get("bloqueo") or {}
    print(
        f"Episodio: {_fmt_val(snap.get('episodio_id'))} | Run: {_fmt_val(snap.get('run_id'))} | "
        f"Intento: {_fmt_val(snap.get('attempt_id'))} | Modo: {_fmt_val(snap.get('modo_produccion'))}"
    )
    print(
        f"Estado:   {_fmt_val(snap.get('estado'))} (ok={snap.get('ok')}) | "
        f"Etapa: {_fmt_val(snap.get('etapa'))} | Actualizado: {_fmt_val(snap.get('fecha_actualizacion_iso'))}"
    )
    print(
        f"Toma:     {snap.get('toma_actual_indice')}/{snap.get('tomas_totales')} ({_fmt_val(snap.get('toma_actual_id'))}) "
        f"| Fotogramas toma: {snap.get('toma_fotogramas_procesados')}/{snap.get('toma_fotogramas_totales')} "
        f"(+{snap.get('toma_fotogramas_nuevos')} nuevos, {snap.get('toma_fotogramas_reutilizados')} cache) "
        f"| {snap.get('porcentaje_toma')}%"
    )
    print(
        f"Global:   {snap.get('porcentaje_global')}% | Episodio: "
        f"{snap.get('episodio_fotogramas_procesados')}/{snap.get('episodio_fotogramas_totales')} "
        f"(+{snap.get('episodio_fotogramas_nuevos')} nuevos, {snap.get('episodio_fotogramas_reutilizados')} cache) "
        f"| Tomas cache: {snap.get('tomas_reutilizadas_cache')}/{snap.get('tomas_totales')}"
    )
    print(
        f"Tiempos:  transcurrido={formatear_duracion(snap.get('tiempo_transcurrido_s'))} | "
        f"ETA={formatear_duracion(snap.get('tiempo_restante_estimado_s'))} ({_fmt_val(snap.get('eta_motivo'))})"
    )
    print(
        f"Memoria:  orquestador={_fmt_val(orq.get('rss_mb'), f' {unidad_mem}')} (PID {_fmt_val(orq.get('pid'))}) | "
        f"blender={_fmt_val(wrk.get('rss_mb'), f' {unidad_mem}')} (PID {_fmt_val(wrk.get('pid'))}, activo={bool(wrk.get('activo'))}) | "
        f"pico_global={_fmt_val(mem.get('pico_rss_global_mb'), f' {unidad_mem}')}"
    )
    if bloq.get("detectado"):
        print(f"Bloqueo:  ALERTA ({_fmt_val(bloq.get('motivo'))})")
    if snap.get("diagnostico_fallo"):
        df = snap["diagnostico_fallo"]
        print(
            f"Fallo:    [{_fmt_val(df.get('error_code'))}] etapa={_fmt_val(df.get('etapa_fallo'))} "
            f"toma={_fmt_val(df.get('toma_fallida'))} intento={_fmt_val(df.get('attempt_id'))} -> {_fmt_val(df.get('error'))}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m motor_v5.progreso",
        description="Consulta de solo lectura del progreso en vivo o final de una produccion de El Brian.",
    )
    parser.add_argument("ruta", help="Carpeta del episodio o ruta directa a progreso_produccion.json.")
    parser.add_argument("--watch", action="store_true", help="Mantiene la consulta abierta hasta que la ejecucion termine.")
    parser.add_argument("--interval", type=float, default=1.0, help="Intervalo en segundos para --watch (defecto 1.0).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Imprime el snapshot JSON crudo.")
    args = parser.parse_args(argv)

    p = Path(args.ruta)
    snap_p = p / "progreso_produccion.json" if p.is_dir() else p
    if not snap_p.exists():
        print(f"[NO_ENCONTRADO] No existe archivo de progreso en: {snap_p}", file=sys.stderr)
        return 1

    while True:
        snap = leer_json_tolerante(snap_p)
        if snap is None:
            print(f"[ERROR] No se pudo leer JSON valido en: {snap_p}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(snap, indent=2, ensure_ascii=False), flush=True)
        else:
            _imprimir_consulta(snap)
            print("-" * 72, flush=True)
        if not args.watch or snap.get("estado") in ("ok", "failed"):
            return 0 if snap.get("estado") != "failed" else 2
        time.sleep(max(0.2, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
