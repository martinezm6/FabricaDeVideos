"""
Reproduccion controlada sobre la base V5.0.1 para EB-T-0003 (Cache y reanudacion).

Prueba exclusivamente en salidas aisladas bajo coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/reproduccion_v501/:
  1. C1_interrupcion_en_vivo:
     - Referencia limpia (--no-cache) de 2 tomas cortas en ESTUDIO_NEUTRO (preview 540x960 @ 30fps).
     - Ejecucion real interrumpida a mitad de C1_S02 mediante Win32 Job Object (terminando unicamente nuestro
       subproceso de prueba y su Blender hijo) y luego reanudada (--resume).
     - Comparacion frame-a-frame decodificada (SHA-256 por cuadro, MAD, max_diff, orden y conteo exacto).
  2. C1_frames_huerfanos_sin_indice (Fallo real V5.0.1):
     - Simula frames residuales de un hash anterior en frames/ cuando cache_index no tiene prev_entry
       y la definicion de la toma cambio (base -> pijama). Comprueba si V5.0.1 mezcla cuadros obsoletos con nuevos.
  3. C2_dependencias_continuidad_y_audio:
     - Episodio de 3 tomas (D01_INDEP ElKevin, D02_ORIGEN ElBrian, D03_HEREDA ElBrian sin redeclarar vestuario/prop).
     - Cambio de dependencia de continuidad en D02_ORIGEN -> verificar reutilizacion de D01 e invalidacion de D02 y D03.
     - Cambio de dependencia externa (--audio-durations) afectando solo D02 -> verificar reutilizacion de D01 y D03.
     - Verificacion de vulnerabilidad mtime/size de compute_engine_fingerprint() en V5.0.1.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageChops, ImageStat
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
REPRO_DIR = EVID_DIR / "reproduccion_v501"
PY_EXE = sys.executable
CLI_PY = ROOT / "producir_episodio.py"


def make_c1_script(ep_id: str = "EP_EB0003_C1", s02_outfit: str = "base") -> dict:
    return {
        "episodio_id": ep_id,
        "titulo": "Prueba Aislada EB-T-0003 C1",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 3001,
        "tomas": [
            {
                "id": "C1_S01",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "conversacion_dos",
                "personajes": [
                    {"id": "ElBrian", "pos": "izquierda", "mirada": "ElKevin"},
                    {"id": "ElKevin", "pos": "derecha", "mirada": "ElBrian"},
                ],
                "vestuario": {"ElBrian": "base", "ElKevin": "base"},
                "acciones": [
                    {"personaje": "ElBrian", "accion": "presumir", "inicio_s": 0.0, "fin_s": 1.0},
                    {"personaje": "ElKevin", "accion": "dudar_explicacion", "inicio_s": 0.0, "fin_s": 1.0},
                ],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "C1_S02",
                "duracion_segundos": 2.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [
                    {"id": "ElBrian", "pos": "centro", "mirada": "camara"},
                ],
                "vestuario": {"ElBrian": s02_outfit},
                "acciones": [
                    {"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 2.0},
                ],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def make_c2_script(ep_id: str = "EP_EB0003_C2", brian_outfit: str = "base", with_notebook: bool = False) -> dict:
    d02_props = [{"id": "cuaderno", "instancia_id": "cuaderno_c2", "portador": "ElBrian", "mano": "hand_L"}] if with_notebook else []
    return {
        "episodio_id": ep_id,
        "titulo": "Prueba Aislada EB-T-0003 C2",
        "tipo_continuidad": "CONTINUIDAD_PARCIAL",
        "semilla": 3002,
        "tomas": [
            {
                "id": "D01_INDEP",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElKevin", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElKevin": "base"},
                "acciones": [{"personaje": "ElKevin", "accion": "girar_ojos", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "D02_ORIGEN",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": brian_outfit},
                "props": d02_props,
                "acciones": [{"personaje": "ElBrian", "accion": "presumir", "inicio_s": 0.0, "fin_s": 1.0}],
                "dialogos": [
                    {"id": "D02_DLG_01", "personaje": "ElBrian", "inicio_s": 0.1, "modo": "normal", "texto": "Hola."}
                ],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "D03_HEREDA",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "acciones": [{"personaje": "ElBrian", "accion": "orgullo", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def run_interrupted_in_job(cmd: list[str], watch_frames_dir: Path, target_frames: int, log_file: Path) -> dict:
    """Ejecuta `cmd` dentro de un Win32 Job Object propio y lo interrumpe limpiamente al alcanzar `target_frames` PNGs."""
    k32 = ctypes.windll.kernel32
    k32.CreateJobObjectW.restype = ctypes.c_void_p
    k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    k32.AssignProcessToJobObject.restype = ctypes.c_int
    k32.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    k32.TerminateJobObject.restype = ctypes.c_int
    k32.TerminateJobObject.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    k32.CloseHandle.argtypes = [ctypes.c_void_p]

    hjob = k32.CreateJobObjectW(None, None)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("w", encoding="utf-8") as fh:
        proc = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(ROOT))
        assigned = bool(k32.AssignProcessToJobObject(hjob, ctypes.c_void_p(int(proc._handle))))
        killed = False
        frames_seen = 0
        t0 = time.time()
        while time.time() - t0 < 90.0:
            if proc.poll() is not None:
                break
            if watch_frames_dir.exists():
                cnt = len(list(watch_frames_dir.glob("frame_*.png")))
                if cnt >= target_frames:
                    frames_seen = cnt
                    k32.TerminateJobObject(hjob, 1)
                    killed = True
                    break
            time.sleep(0.05)
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            k32.TerminateJobObject(hjob, 1)
            proc.wait(timeout=5)
        k32.CloseHandle(hjob)
    return {"job_assigned": assigned, "interrupted": killed, "frames_seen_at_kill": frames_seen, "returncode": proc.returncode}


def decode_and_compare_mp4(mp4_a: Path, mp4_b: Path, tmp_dir: Path) -> dict:
    ff = str(detect_ffmpeg())
    ffp = str(detect_ffprobe())
    da = tmp_dir / "dec_a"
    db = tmp_dir / "dec_b"
    for d in (da, db):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    def _probe(p: Path) -> dict:
        out = subprocess.check_output([
            ffp, "-v", "error", "-count_frames",
            "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,nb_read_frames",
            "-of", "json", str(p),
        ], text=True)
        j = json.loads(out)
        vs = [s for s in j["streams"] if s["codec_type"] == "video"][0]
        as_ = [s for s in j["streams"] if s["codec_type"] == "audio"]
        return {
            "frames": int(vs["nb_read_frames"]),
            "w": int(vs["width"]),
            "h": int(vs["height"]),
            "fps": vs["r_frame_rate"],
            "duration_s": round(float(j["format"]["duration"]), 4),
            "audio_streams": len(as_),
        }

    pa = _probe(mp4_a)
    pb = _probe(mp4_b)
    subprocess.run([ff, "-y", "-i", str(mp4_a), str(da / "f_%04d.png")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([ff, "-y", "-i", str(mp4_b), str(db / "f_%04d.png")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    fa = sorted(da.glob("f_*.png"))
    fb = sorted(db.glob("f_*.png"))
    n = min(len(fa), len(fb))
    exact_hash_matches = 0
    mads = []
    max_mad = 0.0
    max_mad_frame = -1
    max_pct_px_gt20 = 0.0
    max_pct_px_frame = -1
    dup_consecutive_b = 0
    prev_hb = None

    for i in range(n):
        ha = hashlib.sha256(fa[i].read_bytes()).hexdigest()
        hb = hashlib.sha256(fb[i].read_bytes()).hexdigest()
        if prev_hb is not None and hb == prev_hb:
            dup_consecutive_b += 1
        prev_hb = hb
        if ha == hb:
            exact_hash_matches += 1
            mad = 0.0
            pct_gt20 = 0.0
        else:
            with Image.open(fa[i]) as ia, Image.open(fb[i]) as ib:
                diff = ImageChops.difference(ia.convert("RGB"), ib.convert("RGB"))
                mad = sum(ImageStat.Stat(diff).mean) / 3.0
                gray = diff.convert("L")
                hist = gray.histogram()
                total_px = sum(hist) or 1
                pct_gt20 = (sum(hist[21:]) / total_px) * 100.0
        mads.append(mad)
        if mad > max_mad:
            max_mad = mad
            max_mad_frame = i + 1
        if pct_gt20 > max_pct_px_gt20:
            max_pct_px_gt20 = pct_gt20
            max_pct_px_frame = i + 1

    return {
        "probe_a": pa,
        "probe_b": pb,
        "decoded_frames_a": len(fa),
        "decoded_frames_b": len(fb),
        "same_frame_count": len(fa) == len(fb) == pa["frames"] == pb["frames"],
        "exact_sha256_matches": exact_hash_matches,
        "mean_mad": round(sum(mads) / max(1, len(mads)), 4),
        "max_mad": round(max_mad, 4),
        "max_mad_frame": max_mad_frame,
        "max_pct_pixels_diff_gt20": round(max_pct_px_gt20, 4),
        "max_pct_pixels_frame": max_pct_px_frame,
        "dup_consecutive_in_b": dup_consecutive_b,
    }


def run_cli(script_p: Path, args: list[str], log_file: Path) -> subprocess.CompletedProcess:
    cmd = [PY_EXE, str(CLI_PY), str(script_p), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text(f"CMD: {' '.join(cmd)}\nRC: {p.returncode}\n--- STDOUT ---\n{p.stdout}\n--- STDERR ---\n{p.stderr}", encoding="utf-8")
    return p


def main() -> int:
    if REPRO_DIR.exists():
        shutil.rmtree(REPRO_DIR)
    REPRO_DIR.mkdir(parents=True, exist_ok=True)

    report = {"version_motor": MOTOR_VERSION, "pruebas": {}}

    # =========================================================================
    # 1. C1 — Referencia limpia vs Interrupcion real a mitad de C1_S02 + Reanudacion
    # =========================================================================
    c1_dir = REPRO_DIR / "c1_interrupcion"
    c1_dir.mkdir(parents=True, exist_ok=True)
    c1_script = c1_dir / "ep_c1.json"
    write_json(c1_script, make_c1_script("EP_EB0003_C1", s02_outfit="base"))

    ref_work = c1_dir / "work_ref_limpia"
    ref_mp4 = c1_dir / "ref_limpia.mp4"
    print("[1/4] Ejecutando referencia limpia C1...", flush=True)
    p_ref = run_cli(c1_script, ["--preview", "--no-cache", "--work-dir", str(ref_work), "--output", str(ref_mp4), "--report", str(c1_dir / "reporte_ref.json")], c1_dir / "log_ref.txt")
    assert p_ref.returncode == 0, f"Fallo referencia C1: {p_ref.stderr}"

    int_work = c1_dir / "work_interrumpida"
    int_mp4 = c1_dir / "reanudada.mp4"
    s02_frames_dir = int_work / "EP_EB0003_C1" / "frames" / "C1_S02_preview"
    cmd_int = [PY_EXE, str(CLI_PY), str(c1_script), "--preview", "--resume", "--work-dir", str(int_work), "--output", str(int_mp4), "--report", str(c1_dir / "reporte_interrumpida.json")]
    print("[2/4] Ejecutando intento interrumpido en vivo durante C1_S02...", flush=True)
    kill_info = run_interrupted_in_job(cmd_int, s02_frames_dir, target_frames=18, log_file=c1_dir / "log_interrumpida.txt")
    time.sleep(0.3)

    pngs_after_kill = sorted(p.name for p in s02_frames_dir.glob("frame_*.png")) if s02_frames_dir.exists() else []
    cache_after_kill = read_json(int_work / "EP_EB0003_C1" / "cache" / "cache_index.json") if (int_work / "EP_EB0003_C1" / "cache" / "cache_index.json").exists() else {}

    print(f"      Interrumpido={kill_info['interrupted']} frames_post_kill={len(pngs_after_kill)}, reanudando...", flush=True)
    p_res = run_cli(c1_script, ["--preview", "--resume", "--work-dir", str(int_work), "--output", str(int_mp4), "--report", str(c1_dir / "reporte_reanudada.json")], c1_dir / "log_reanudada.txt")
    assert p_res.returncode == 0, f"Fallo reanudacion C1: {p_res.stderr}"
    rep_res = read_json(c1_dir / "reporte_reanudada.json")
    cmp_c1 = decode_and_compare_mp4(ref_mp4, int_mp4, c1_dir / "tmp_cmp")

    report["pruebas"]["c1_interrupcion_en_vivo"] = {
        "kill_info": kill_info,
        "frames_presentes_post_kill": len(pngs_after_kill),
        "cache_post_kill": cache_after_kill,
        "reporte_reanudada_tomas": [
            {
                "toma_id": t["toma_id"],
                "desde_cache": t.get("desde_cache"),
                "frames_renderizados": t.get("frames_renderizados"),
                "frames_reutilizados": t.get("frames_reutilizados"),
            }
            for t in rep_res.get("tomas", [])
        ],
        "comparacion_decodificada": cmp_c1,
    }
    print("[REPRO C1_en_vivo]", json.dumps(cmp_c1), flush=True)

    # =========================================================================
    # 2. FALLO REAL V5.0.1: frames huerfanos sin prev_entry mezclan cuadros viejos!
    # =========================================================================
    print("[3/4] Reproduciendo fallo V5.0.1 de mezcla de frames huerfanos...", flush=True)
    huerf_dir = REPRO_DIR / "c1_bug_frames_huerfanos"
    huerf_dir.mkdir(parents=True, exist_ok=True)
    pij_script = huerf_dir / "ep_c1_pijama.json"
    write_json(pij_script, make_c1_script("EP_EB0003_C1", s02_outfit="pijama"))
    pij_ref_work = huerf_dir / "work_ref_pijama"
    pij_ref_mp4 = huerf_dir / "ref_pijama.mp4"
    p_pr = run_cli(pij_script, ["--preview", "--no-cache", "--work-dir", str(pij_ref_work), "--output", str(pij_ref_mp4), "--report", str(huerf_dir / "reporte_ref_pijama.json")], huerf_dir / "log_ref_pijama.txt")
    assert p_pr.returncode == 0

    mix_work = huerf_dir / "work_mix"
    dst_s02 = mix_work / "EP_EB0003_C1" / "frames" / "C1_S02_preview"
    dst_s02.mkdir(parents=True, exist_ok=True)
    src_s02 = ref_work / "EP_EB0003_C1" / "frames" / "C1_S02_preview"
    for fr in range(1, 26):
        shutil.copy2(src_s02 / f"frame_{fr:04d}.png", dst_s02 / f"frame_{fr:04d}.png")

    mix_mp4 = huerf_dir / "mix_resultado.mp4"
    p_mix = run_cli(pij_script, ["--preview", "--resume", "--work-dir", str(mix_work), "--output", str(mix_mp4), "--report", str(huerf_dir / "reporte_mix.json")], huerf_dir / "log_mix.txt")
    assert p_mix.returncode == 0
    rep_mix = read_json(huerf_dir / "reporte_mix.json")
    cmp_mix = decode_and_compare_mp4(pij_ref_mp4, mix_mp4, huerf_dir / "tmp_cmp_mix")
    s02_mix_meta = [t for t in rep_mix["tomas"] if t["toma_id"] == "C1_S02"][0]
    bug_reproducido_mezcla = (s02_mix_meta.get("frames_reutilizados", 0) > 0) and (cmp_mix["max_pct_pixels_diff_gt20"] > 2.0)
    report["pruebas"]["bug_v501_frames_huerfanos_mezclados"] = {
        "bug_reproducido": bug_reproducido_mezcla,
        "s02_frames_reutilizados_obsoletos": s02_mix_meta.get("frames_reutilizados"),
        "s02_frames_renderizados_nuevos": s02_mix_meta.get("frames_renderizados"),
        "comparacion_vs_ref_pijama": cmp_mix,
    }
    print("[REPRO BUG_MEZCLA_V501] bug_reproducido =", bug_reproducido_mezcla, "reused =", s02_mix_meta.get("frames_reutilizados"), "max_mad =", cmp_mix["max_mad"], flush=True)

    # =========================================================================
    # 3. C2 — Dependencia de continuidad + dependencia externa --audio-durations + mtime bug
    # =========================================================================
    print("[4/4] Reproduciendo C2 (continuidad, --audio-durations y engine_fp)...", flush=True)
    c2_dir = REPRO_DIR / "c2_dependencias"
    c2_dir.mkdir(parents=True, exist_ok=True)
    c2_work = c2_dir / "work_c2"
    c2_script = c2_dir / "ep_c2.json"
    write_json(c2_script, make_c2_script("EP_EB0003_C2", brian_outfit="base", with_notebook=False))

    p_c2_1 = run_cli(c2_script, ["--preview", "--no-cache", "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v1.mp4"), "--report", str(c2_dir / "reporte_c2_v1.json")], c2_dir / "log_c2_v1.txt")
    assert p_c2_1.returncode == 0

    # Cambio 1: continuidad D02_ORIGEN -> afecta D02_ORIGEN y D03_HEREDA, reutiliza D01_INDEP
    write_json(c2_script, make_c2_script("EP_EB0003_C2", brian_outfit="uniforme_escolar", with_notebook=True))
    p_c2_2 = run_cli(c2_script, ["--preview", "--resume", "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v2_resumed.mp4"), "--report", str(c2_dir / "reporte_c2_v2_resumed.json")], c2_dir / "log_c2_v2_resumed.txt")
    assert p_c2_2.returncode == 0
    rep_c2_2 = read_json(c2_dir / "reporte_c2_v2_resumed.json")

    p_c2_ref = run_cli(c2_script, ["--preview", "--no-cache", "--work-dir", str(c2_dir / "work_c2_v2_ref"), "--output", str(c2_dir / "c2_v2_ref.mp4"), "--report", str(c2_dir / "reporte_c2_v2_ref.json")], c2_dir / "log_c2_v2_ref.txt")
    assert p_c2_ref.returncode == 0
    cmp_c2 = decode_and_compare_mp4(c2_dir / "c2_v2_ref.mp4", c2_dir / "c2_v2_resumed.mp4", c2_dir / "tmp_cmp_c2")

    # Cambio 2: archivo externo --audio-durations solo extiende D02_DLG_01 -> D01 y D03 deben seguir cache hit!
    ad_path = c2_dir / "audio_durs.json"
    write_json(ad_path, {"D02_DLG_01": 1.25})
    p_c2_3 = run_cli(c2_script, ["--preview", "--resume", "--audio-durations", str(ad_path), "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v3_audio_resumed.mp4"), "--report", str(c2_dir / "reporte_c2_v3_audio.json")], c2_dir / "log_c2_v3_audio.txt")
    assert p_c2_3.returncode == 0
    rep_c2_3 = read_json(c2_dir / "reporte_c2_v3_audio.json")

    # Vulnerabilidad mtime/size de compute_engine_fingerprint() en V5.0.1
    tmp_dep = c2_dir / "dep_simulada.txt"
    tmp_dep.write_text("VALOR_AAA", encoding="utf-8")
    st1 = tmp_dep.stat()
    fp1_old = hashlib.sha256(f"{tmp_dep.name}:{st1.st_size}:{int(st1.st_mtime)}|".encode()).hexdigest()[:16]
    sha1_real = hashlib.sha256(tmp_dep.read_bytes()).hexdigest()[:16]
    tmp_dep.write_text("VALOR_BBB", encoding="utf-8")
    os.utime(tmp_dep, (st1.st_atime, st1.st_mtime))
    st2 = tmp_dep.stat()
    fp2_old = hashlib.sha256(f"{tmp_dep.name}:{st2.st_size}:{int(st2.st_mtime)}|".encode()).hexdigest()[:16]
    sha2_real = hashlib.sha256(tmp_dep.read_bytes()).hexdigest()[:16]

    report["pruebas"]["c2_dependencias"] = {
        "tomas_v2_continuidad": [
            {"toma_id": t["toma_id"], "desde_cache": t.get("desde_cache"), "hash": t.get("hash")}
            for t in rep_c2_2.get("tomas", [])
        ],
        "comparacion_v2_vs_ref": cmp_c2,
        "tomas_v3_audio_externo": [
            {"toma_id": t["toma_id"], "desde_cache": t.get("desde_cache"), "frames_totales": t.get("frames_totales_toma"), "hash": t.get("hash")}
            for t in rep_c2_3.get("tomas", [])
        ],
        "engine_fp_bug_igual_tamano_mtime": {
            "fp_old_antes": fp1_old,
            "fp_old_despues": fp2_old,
            "fp_old_colisiona_sin_detectar_cambio": (fp1_old == fp2_old),
            "sha256_contenido_detecta_cambio": (sha1_real != sha2_real),
        },
    }
    print("[REPRO C2_cont]", json.dumps(report["pruebas"]["c2_dependencias"]["tomas_v2_continuidad"]), flush=True)
    print("[REPRO C2_audio]", json.dumps(report["pruebas"]["c2_dependencias"]["tomas_v3_audio_externo"]), flush=True)

    write_json(REPRO_DIR / "resumen_reproduccion_v501.json", report)
    print("[OK] Reproduccion V5.0.1 completada.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
