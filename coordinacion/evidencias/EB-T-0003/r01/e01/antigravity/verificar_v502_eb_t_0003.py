"""
Verificacion integral aislada de EB-T-0003/r01/e01 sobre motor V5.0.2 (y reutilizable para no regresion en V5.0.3).

Uso:
  python verificar_v502_eb_t_0003.py [--out-dir <carpeta_destino>]
"""

from __future__ import annotations

import argparse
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

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import compute_engine_fingerprint, detect_ffmpeg, detect_ffprobe, read_json, write_json
from motor_v5.gestor_cache import GestorCache

EVID_DIR = Path(__file__).resolve().parent
PY_EXE = sys.executable
CLI_PY = ROOT / "producir_episodio.py"


def make_c1_script(ep_id: str = "EP_EB0003_C1", s02_outfit: str = "base") -> dict:
    return {
        "episodio_id": ep_id,
        "titulo": "Verificacion EB-T-0003 C1",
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
        "titulo": "Verificacion EB-T-0003 C2",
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
        "same_duration": abs(pa["duration_s"] - pb["duration_s"]) < 0.01,
        "audio_zero": (pa["audio_streams"] == 0 and pb["audio_streams"] == 0),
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


def make_comparison_png(panels: list[tuple[str, Path]], title: str, out_png: Path) -> None:
    pw, ph = 320, 568
    hdr, pad = 44, 12
    cols = len(panels)
    canvas = Image.new("RGB", (cols * pw + (cols + 1) * pad, ph + hdr + 2 * pad + 48), (22, 24, 30))
    dr = ImageDraw.Draw(canvas)
    try:
        ft = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
        fl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13)
    except Exception:
        ft = fl = ImageFont.load_default()
    dr.text((pad, 12), title, fill=(255, 214, 51), font=ft)
    for idx, (lbl, p) in enumerate(panels):
        x = pad + idx * (pw + pad)
        y = 48 + pad
        im = Image.open(p).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        dr.rectangle([x, y + ph, x + pw, y + ph + hdr], fill=(38, 42, 52))
        dr.text((x + 6, y + ph + 6), lbl, fill=(240, 244, 250), font=fl)
    canvas.save(out_png)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(EVID_DIR / "verificacion_v502"))
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = {"version_motor": MOTOR_VERSION, "ok": True, "pruebas": {}}

    # =========================================================================
    # 1. C1 — Referencia limpia vs Interrupcion real mid-shot + Reanudacion
    # =========================================================================
    c1_dir = out_dir / "c1_interrupcion"
    c1_dir.mkdir(parents=True, exist_ok=True)
    c1_script = c1_dir / "ep_c1.json"
    write_json(c1_script, make_c1_script("EP_EB0003_C1", s02_outfit="base"))

    ref_work = c1_dir / "work_ref_limpia"
    ref_mp4 = c1_dir / "ref_limpia.mp4"
    print("[1/5] C1 referencia limpia...", flush=True)
    p_ref = run_cli(c1_script, ["--preview", "--no-cache", "--work-dir", str(ref_work), "--output", str(ref_mp4), "--report", str(c1_dir / "reporte_ref.json")], c1_dir / "log_ref.txt")
    assert p_ref.returncode == 0, f"Fallo ref C1: {p_ref.stderr}"
    rep_ref = read_json(c1_dir / "reporte_ref.json")

    int_work = c1_dir / "work_interrumpida"
    int_mp4 = c1_dir / "reanudada.mp4"
    s02_frames_dir = int_work / "EP_EB0003_C1" / "frames" / "C1_S02_preview"
    cmd_int = [PY_EXE, str(CLI_PY), str(c1_script), "--preview", "--resume", "--work-dir", str(int_work), "--output", str(int_mp4), "--report", str(c1_dir / "reporte_interrumpida.json")]
    print("[2/5] C1 interrupcion real en vivo durante C1_S02...", flush=True)
    kill_info = run_interrupted_in_job(cmd_int, s02_frames_dir, target_frames=18, log_file=c1_dir / "log_interrumpida.txt")
    time.sleep(0.3)

    pngs_after_kill = sorted(p.name for p in s02_frames_dir.glob("frame_*.png")) if s02_frames_dir.exists() else []
    cache_after_kill = read_json(int_work / "EP_EB0003_C1" / "cache" / "cache_index.json")

    print(f"      Interrumpido={kill_info['interrupted']} frames_post_kill={len(pngs_after_kill)}, reanudando...", flush=True)
    p_res = run_cli(c1_script, ["--preview", "--resume", "--work-dir", str(int_work), "--output", str(int_mp4), "--report", str(c1_dir / "reporte_reanudada.json")], c1_dir / "log_reanudada.txt")
    assert p_res.returncode == 0, f"Fallo reanudacion C1: {p_res.stderr}"
    rep_res = read_json(c1_dir / "reporte_reanudada.json")
    cmp_c1 = decode_and_compare_mp4(ref_mp4, int_mp4, c1_dir / "tmp_cmp")

    cam_ref = rep_ref["tomas"][1]["camara"]["cam_loc"]
    cam_res = rep_res["tomas"][1]["camara"]["cam_loc"]
    s01_res = rep_res["tomas"][0]
    s02_res = rep_res["tomas"][1]
    c1_live_ok = (
        kill_info["interrupted"]
        and s01_res.get("desde_cache") is True
        and s02_res.get("desde_cache") is False
        and s02_res.get("frames_reutilizados", 0) > 0
        and s02_res.get("frames_renderizados", 0) > 0
        and (s02_res.get("frames_reutilizados", 0) + s02_res.get("frames_renderizados", 0) == 60)
        and cam_ref == cam_res
        and cmp_c1["same_frame_count"]
        and cmp_c1["same_duration"]
        and cmp_c1["audio_zero"]
        and cmp_c1["dup_consecutive_in_b"] == 0
        and cmp_c1["max_pct_pixels_diff_gt20"] < 0.25
        and cmp_c1["max_mad"] < 1.0
    )
    summary["pruebas"]["c1_interrupcion_en_vivo"] = {
        "ok": c1_live_ok,
        "kill_info": kill_info,
        "frames_presentes_post_kill": len(pngs_after_kill),
        "cache_post_kill": cache_after_kill,
        "cam_loc_ref_s02": cam_ref,
        "cam_loc_reanudada_s02": cam_res,
        "cam_loc_identica": (cam_ref == cam_res),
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
    print("[VERIF C1_en_vivo] ok=", c1_live_ok, "cam_eq=", cam_ref == cam_res, "exact_sha=", cmp_c1["exact_sha256_matches"], "max_mad=", cmp_c1["max_mad"], "max_pct_gt20=", cmp_c1["max_pct_pixels_diff_gt20"], flush=True)

    # =========================================================================
    # 2. C1/C2 — Anti-mezcla de frames huerfanos sin prev_entry (fix del bug V5.0.1!)
    # =========================================================================
    print("[3/5] Verificando anti-mezcla de frames huerfanos (pijama vs base)...", flush=True)
    huerf_dir = out_dir / "c1_anti_mezcla_huerfanos"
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

    mix_mp4 = huerf_dir / "resultado_sin_mezcla.mp4"
    p_mix = run_cli(pij_script, ["--preview", "--resume", "--work-dir", str(mix_work), "--output", str(mix_mp4), "--report", str(huerf_dir / "reporte_mix.json")], huerf_dir / "log_mix.txt")
    assert p_mix.returncode == 0
    rep_mix = read_json(huerf_dir / "reporte_mix.json")
    cmp_mix = decode_and_compare_mp4(pij_ref_mp4, mix_mp4, huerf_dir / "tmp_cmp_mix")
    s02_mix = [t for t in rep_mix["tomas"] if t["toma_id"] == "C1_S02"][0]
    anti_mix_ok = (
        s02_mix.get("frames_reutilizados") == 0
        and s02_mix.get("frames_renderizados") == 60
        and cmp_mix["same_frame_count"]
        and cmp_mix["max_pct_pixels_diff_gt20"] < 0.25
        and cmp_mix["max_mad"] < 1.0
    )
    summary["pruebas"]["c1_anti_mezcla_frames_huerfanos"] = {
        "ok": anti_mix_ok,
        "s02_frames_reutilizados": s02_mix.get("frames_reutilizados"),
        "s02_frames_renderizados": s02_mix.get("frames_renderizados"),
        "comparacion_vs_ref_pijama": cmp_mix,
    }
    print("[VERIF ANTI_MEZCLA] ok=", anti_mix_ok, "reused=", s02_mix.get("frames_reutilizados"), "max_mad=", cmp_mix["max_mad"], flush=True)

    # Generar comparativa visual V5.0.1 (mezcla rota) vs V5.0.2 (limpia) si existe reproduccion_v501
    repro_f40 = EVID_DIR / "reproduccion_v501" / "c1_bug_frames_huerfanos" / "tmp_cmp_mix" / "dec_b" / "f_0040.png"
    repro_f75 = EVID_DIR / "reproduccion_v501" / "c1_bug_frames_huerfanos" / "tmp_cmp_mix" / "dec_b" / "f_0075.png"
    if repro_f40.exists() and repro_f75.exists():
        make_comparison_png(
            [
                ("V5.0.1 BUG frame 40\nMezcla obsoleta (base)", repro_f40),
                ("V5.0.1 BUG frame 75\nSalto a pijama en misma toma", repro_f75),
                (f"V{MOTOR_VERSION} FIX frame 40\nPurgado limpio (pijama)", huerf_dir / "tmp_cmp_mix" / "dec_b" / "f_0040.png"),
                (f"V{MOTOR_VERSION} FIX frame 75\nConsistente con ref", huerf_dir / "tmp_cmp_mix" / "dec_b" / "f_0075.png"),
            ],
            f"EB-T-0003 — Prevencion de mezcla de frames huerfanos (V5.0.1 vs V{MOTOR_VERSION})",
            out_dir / "comparativa_anti_mezcla_frames.png",
        )

    # =========================================================================
    # 3. C2 — Dependencias selectivas (continuidad, --audio-durations, engine_fp SHA-256, mp4_sha256)
    # =========================================================================
    print("[4/5] Verificando C2 continuidad (D02->D03 invalidados, D01 reutilizado)...", flush=True)
    c2_dir = out_dir / "c2_dependencias"
    c2_dir.mkdir(parents=True, exist_ok=True)
    c2_work = c2_dir / "work_c2"
    c2_script = c2_dir / "ep_c2.json"
    write_json(c2_script, make_c2_script("EP_EB0003_C2", brian_outfit="base", with_notebook=False))

    p_c2_1 = run_cli(c2_script, ["--preview", "--no-cache", "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v1.mp4"), "--report", str(c2_dir / "reporte_c2_v1.json")], c2_dir / "log_c2_v1.txt")
    assert p_c2_1.returncode == 0

    # Cambio 1: continuidad D02_ORIGEN -> D01 cache hit, D02 y D03 invalidados y re-renderizados
    write_json(c2_script, make_c2_script("EP_EB0003_C2", brian_outfit="uniforme_escolar", with_notebook=True))
    p_c2_2 = run_cli(c2_script, ["--preview", "--resume", "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v2_resumed.mp4"), "--report", str(c2_dir / "reporte_c2_v2_resumed.json")], c2_dir / "log_c2_v2_resumed.txt")
    assert p_c2_2.returncode == 0
    rep_c2_2 = read_json(c2_dir / "reporte_c2_v2_resumed.json")

    p_c2_ref = run_cli(c2_script, ["--preview", "--no-cache", "--work-dir", str(c2_dir / "work_c2_v2_ref"), "--output", str(c2_dir / "c2_v2_ref.mp4"), "--report", str(c2_dir / "reporte_c2_v2_ref.json")], c2_dir / "log_c2_v2_ref.txt")
    assert p_c2_ref.returncode == 0
    cmp_c2_v2 = decode_and_compare_mp4(c2_dir / "c2_v2_ref.mp4", c2_dir / "c2_v2_resumed.mp4", c2_dir / "tmp_cmp_c2_v2")
    t2_map = {t["toma_id"]: t for t in rep_c2_2["tomas"]}
    c2_cont_ok = (
        t2_map["D01_INDEP"].get("desde_cache") is True
        and t2_map["D02_ORIGEN"].get("desde_cache") is False
        and t2_map["D03_HEREDA"].get("desde_cache") is False
        and cmp_c2_v2["same_frame_count"]
        and cmp_c2_v2["max_pct_pixels_diff_gt20"] < 0.25
        and cmp_c2_v2["max_mad"] < 1.0
    )

    # Cambio 2: archivo externo --audio-durations solo extiende D02_DLG_01 -> D01 y D03 cache hit, solo D02 re-renderiza!
    print("[5/5] Verificando C2 --audio-durations + engine_fp SHA-256 + mp4_sha256...", flush=True)
    ad_path = c2_dir / "audio_durs.json"
    write_json(ad_path, {"D02_DLG_01": 1.25})
    p_c2_3 = run_cli(c2_script, ["--preview", "--resume", "--audio-durations", str(ad_path), "--work-dir", str(c2_work), "--output", str(c2_dir / "c2_v3_audio_resumed.mp4"), "--report", str(c2_dir / "reporte_c2_v3_audio.json")], c2_dir / "log_c2_v3_audio.txt")
    assert p_c2_3.returncode == 0
    rep_c2_3 = read_json(c2_dir / "reporte_c2_v3_audio.json")
    p_c2_3_ref = run_cli(c2_script, ["--preview", "--no-cache", "--audio-durations", str(ad_path), "--work-dir", str(c2_dir / "work_c2_v3_ref"), "--output", str(c2_dir / "c2_v3_audio_ref.mp4"), "--report", str(c2_dir / "reporte_c2_v3_ref.json")], c2_dir / "log_c2_v3_ref.txt")
    assert p_c2_3_ref.returncode == 0
    cmp_c2_v3 = decode_and_compare_mp4(c2_dir / "c2_v3_audio_ref.mp4", c2_dir / "c2_v3_audio_resumed.mp4", c2_dir / "tmp_cmp_c2_v3")
    t3_map = {t["toma_id"]: t for t in rep_c2_3["tomas"]}
    c2_audio_ok = (
        t3_map["D01_INDEP"].get("desde_cache") is True
        and t3_map["D02_ORIGEN"].get("desde_cache") is False
        and t3_map["D03_HEREDA"].get("desde_cache") is True
        and cmp_c2_v3["same_frame_count"]
        and cmp_c2_v3["probe_b"]["frames"] == 111
        and cmp_c2_v3["max_pct_pixels_diff_gt20"] < 0.25
        and cmp_c2_v3["max_mad"] < 1.0
    )

    # Cambio 3: compute_engine_fingerprint() detecta edicion mismo tamano y mismo mtime!
    tmp_dep = c2_dir / "dep_simulada.py"
    tmp_dep.write_text("X = 'AAA'\n", encoding="utf-8")
    st1 = tmp_dep.stat()
    fp1 = compute_engine_fingerprint(extra_files=[tmp_dep])
    tmp_dep.write_text("X = 'BBB'\n", encoding="utf-8")
    os.utime(tmp_dep, (st1.st_atime, st1.st_mtime))
    fp2 = compute_engine_fingerprint(extra_files=[tmp_dep])
    engine_fp_ok = (fp1 != fp2)

    # Cambio 4: detectar alteracion de clip MP4 en disco via mp4_sha256 en GestorCache
    ep_c2_dir = c2_work / "EP_EB0003_C2"
    gc = GestorCache(ep_c2_dir)
    d01_entry = gc.data["shots"]["D01_INDEP:preview"]
    d01_mp4 = gc.shot_mp4_path("D01_INDEP", "preview")
    d03_mp4 = gc.shot_mp4_path("D03_HEREDA", "preview")
    ok_before, reason_before = gc.puede_reutilizar_toma("D01_INDEP", d01_entry["hash"], "preview", expected_frames=30)
    # Clonar carpeta temporal para no tocar c2_work y sustituir D01_INDEP_preview.mp4 con D03_HEREDA_preview.mp4 (mismo # de frames, distinto SHA-256!)
    tamper_dir = c2_dir / "work_tamper_check"
    shutil.copytree(ep_c2_dir, tamper_dir)
    shutil.copy2(d03_mp4, tamper_dir / "tomas" / "D01_INDEP_preview.mp4")
    gc_tamp = GestorCache(tamper_dir)
    ok_after, reason_after = gc_tamp.puede_reutilizar_toma("D01_INDEP", d01_entry["hash"], "preview", expected_frames=30)
    mp4_sha_ok = ok_before and (not ok_after) and (reason_after == "mp4_sha256_modificado")

    make_comparison_png(
        [
            ("D01_INDEP (cache hit)\nElKevin sin cambios", c2_dir / "tmp_cmp_c2_v2" / "dec_b" / "f_0015.png"),
            ("D02_ORIGEN (invalidado)\nUniforme + cuaderno", c2_dir / "tmp_cmp_c2_v2" / "dec_b" / "f_0045.png"),
            ("D03_HEREDA (invalidado)\nHereda uniforme+cuaderno", c2_dir / "tmp_cmp_c2_v2" / "dec_b" / "f_0075.png"),
            ("D03_HEREDA ref limpia\nIdentico sin mezcla", c2_dir / "tmp_cmp_c2_v2" / "dec_a" / "f_0075.png"),
        ],
        f"EB-T-0003 C2 — Invalidacion selectiva por dependencia de continuidad (V{MOTOR_VERSION})",
        out_dir / "comparativa_c2_invalidacion_selectiva.png",
    )

    summary["pruebas"]["c2_dependencias_selectivas"] = {
        "ok": (c2_cont_ok and c2_audio_ok and engine_fp_ok and mp4_sha_ok),
        "c2a_continuidad": {
            "ok": c2_cont_ok,
            "tomas": [{"toma_id": t["toma_id"], "desde_cache": t.get("desde_cache"), "hash": t.get("hash")} for t in rep_c2_2["tomas"]],
            "comparacion_vs_ref": cmp_c2_v2,
        },
        "c2b_audio_externo": {
            "ok": c2_audio_ok,
            "tomas": [{"toma_id": t["toma_id"], "desde_cache": t.get("desde_cache"), "hash": t.get("hash")} for t in rep_c2_3["tomas"]],
            "comparacion_vs_ref": cmp_c2_v3,
        },
        "c2c_engine_fp_sha256": {"ok": engine_fp_ok, "fp_antes": fp1, "fp_despues": fp2},
        "c2d_mp4_sha256_integridad": {"ok": mp4_sha_ok, "antes": [ok_before, reason_before], "alterado": [ok_after, reason_after]},
    }

    summary["ok"] = bool(
        c1_live_ok and anti_mix_ok and c2_cont_ok and c2_audio_ok and engine_fp_ok and mp4_sha_ok
    )
    write_json(out_dir / "resumen_verificacion_eb_t_0003.json", summary)
    print(f"[VERIF EB-T-0003 V{MOTOR_VERSION}] GLOBAL_OK={summary['ok']} c1_live={c1_live_ok} anti_mix={anti_mix_ok} c2_cont={c2_cont_ok} c2_audio={c2_audio_ok} fp={engine_fp_ok} mp4_sha={mp4_sha_ok}", flush=True)
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
