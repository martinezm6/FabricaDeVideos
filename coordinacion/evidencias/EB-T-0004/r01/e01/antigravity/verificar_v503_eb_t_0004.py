"""
Verificacion integral sobre V5.0.3 para EB-T-0004 (Ensamblado y reportes obsoletos).

Ejecuta exclusivamente en salidas aisladas (por defecto
coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/verificacion_v503/):
  - C1-a: Conservar clips previos (v1 base), cambiar A02 a 'pijama' en copia y ejecutar
          `--assemble-only` -> debe rechazar clip obsoleto (RC=1, ok=false, STALE_SHOT_CLIP),
          sin publicar exito ni sobrescribir/crear MP4 destino.
  - C1-b: Alterar contenido de clip MP4 en disco conservando cache_index -> debe rechazar
          por checksum (RC=1, ok=false, CLIP_CHECKSUM_MISMATCH).
  - C1-c: Clips huerfanos sin cache_index.json -> debe rechazar (RC=1, MISSING_CACHE_ENTRY).
  - C1-d: Re-renderizar solo A02 actualizada (`--shot A02`), ensamblar con `--assemble-only`
          y comparar cuadro a cuadro decodificado contra referencia limpia v2 (60/60 exactos).
  - C2-a: Conservar reporte previo exitoso (`reporte_c2_compartido.json` + `render_A02_preview.json`)
          y simular fallo controlado de Blender (exit 1 sin escribir reporte) -> intento actual
          falla con `run_id` unico, `MISSING_OR_STALE_SHOT_REPORT`, sin heredar exito previo.
  - C2-b: Simular salida silenciosa de Blender (exit 0 sin escribir reporte del intento) ->
          igualmente rechazado sin heredar el reporte previo exitoso.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, read_json, sha256_file, write_json

EVID_DIR = Path(__file__).resolve().parent
DEFAULT_OUT_DIR = EVID_DIR / "verificacion_v503"
PY_EXE = sys.executable
CLI_PY = ROOT / "producir_episodio.py"


def make_ep(a02_outfit: str = "base") -> dict:
    return {
        "episodio_id": "EP_EB0004_TEST",
        "titulo": "Verificacion Aislada EB-T-0004",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "semilla": 4001,
        "tomas": [
            {
                "id": "A01",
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
                "id": "A02",
                "duracion_segundos": 1.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [{"id": "ElBrian", "pos": "centro", "mirada": "camara"}],
                "vestuario": {"ElBrian": a02_outfit},
                "acciones": [{"personaje": "ElBrian", "accion": "celebrar", "inicio_s": 0.0, "fin_s": 1.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def run_cli(script_p: Path, args: list[str], log_file: Path) -> subprocess.CompletedProcess:
    cmd = [PY_EXE, str(CLI_PY), str(script_p), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text(
        f"CMD: {' '.join(cmd)}\nRC: {p.returncode}\n--- STDOUT ---\n{p.stdout}\n--- STDERR ---\n{p.stderr}",
        encoding="utf-8",
    )
    return p


def probe_mp4(mp4: Path, ffprobe_exe: str) -> dict:
    out = subprocess.check_output(
        [
            ffprobe_exe, "-v", "error", "-count_frames",
            "-show_entries", "stream=codec_type,codec_name,width,height,nb_read_frames,r_frame_rate:format=duration",
            "-of", "json", str(mp4),
        ],
        text=True,
    )
    info = json.loads(out)
    v_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    a_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    v0 = v_streams[0] if v_streams else {}
    return {
        "video_streams": len(v_streams),
        "audio_streams": len(a_streams),
        "width": int(v0.get("width", 0)),
        "height": int(v0.get("height", 0)),
        "frames": int(v0.get("nb_read_frames", 0)),
        "r_frame_rate": v0.get("r_frame_rate"),
        "duration_s": round(float((info.get("format") or {}).get("duration", 0.0)), 4),
    }


def extract_frames(mp4: Path, dst_dir: Path, ffmpeg_exe: str) -> list[Path]:
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [ffmpeg_exe, "-y", "-v", "error", "-i", str(mp4), "-vsync", "0", str(dst_dir / "f_%04d.png")],
        check=True,
    )
    return sorted(dst_dir.glob("f_*.png"))


def compare_mp4_decoded(mp4_a: Path, mp4_b: Path, tmp_root: Path, ffmpeg_exe: str) -> dict:
    fa = extract_frames(mp4_a, tmp_root / "dec_a", ffmpeg_exe)
    fb = extract_frames(mp4_b, tmp_root / "dec_b", ffmpeg_exe)
    exact = 0
    max_mad = 0.0
    per_frame_mad: list[float] = []
    for pa, pb in zip(fa, fb):
        with Image.open(pa) as ia, Image.open(pb) as ib:
            ba = ia.convert("RGB").tobytes()
            bb = ib.convert("RGB").tobytes()
        if hashlib.sha256(ba).hexdigest() == hashlib.sha256(bb).hexdigest():
            exact += 1
            per_frame_mad.append(0.0)
        else:
            mad = sum(abs(x - y) for x, y in zip(ba, bb)) / max(1, len(ba))
            max_mad = max(max_mad, mad)
            per_frame_mad.append(mad)
    first_half_max_mad = round(max(per_frame_mad[:30], default=0.0), 4)
    second_half_max_mad = round(max(per_frame_mad[30:], default=0.0), 4)
    return {
        "frames_a": len(fa),
        "frames_b": len(fb),
        "exact_rgb_matches": exact,
        "max_mad": round(max_mad, 4),
        "a01_frames_max_mad": first_half_max_mad,
        "a02_frames_max_mad": second_half_max_mad,
        "all_frames_identical": (len(fa) == len(fb) and exact == len(fa) and len(fa) > 0),
        "sha256_a": sha256_file(mp4_a),
        "sha256_b": sha256_file(mp4_b),
    }


def make_comparison_strip(img_v1: Path, img_asm_v2: Path, img_ref_v2: Path, out_png: Path) -> None:
    ims = [Image.open(p).convert("RGB") for p in (img_v1, img_asm_v2, img_ref_v2)]
    w, h = ims[0].size
    pad = 16
    hdr = 44
    canvas = Image.new("RGB", (w * 3 + pad * 4, h + hdr + pad * 2), (24, 24, 28))
    draw = ImageDraw.Draw(canvas)
    labels = [
        "v1 base (clip obsoleto rechazado)",
        "v2 pijama (--assemble-only vigente)",
        "v2 pijama (referencia limpia)",
    ]
    for idx, (im, lbl) in enumerate(zip(ims, labels)):
        x = pad + idx * (w + pad)
        draw.text((x + 6, 12), lbl, fill=(240, 240, 240))
        canvas.paste(im, (x, hdr + pad))
        im.close()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ff_bin = str(detect_ffmpeg())
    fp_bin = str(detect_ffprobe(ff_bin))

    script_v1 = out_dir / "ep_v1_base.json"
    script_v2 = out_dir / "ep_v2_pijama.json"
    write_json(script_v1, make_ep("base"))
    write_json(script_v2, make_ep("pijama"))

    # ------------------------------------------------------------------
    # 1. Render base limpio v1 (A01 + A02 en vestuario base)
    # ------------------------------------------------------------------
    print("[1/7] Render base limpio v1 (A01 + A02 base)...", flush=True)
    work = out_dir / "work"
    rep_base_p = out_dir / "reporte_base_v1.json"
    mp4_base_p = out_dir / "out_v1_base.mp4"
    p_base = run_cli(
        script_v1,
        ["--preview", "--no-cache", "--work-dir", str(work), "--output", str(mp4_base_p), "--report", str(rep_base_p)],
        out_dir / "log_01_base_v1.txt",
    )
    rep_base = read_json(rep_base_p)
    ep_work = work / "EP_EB0004_TEST"
    base_run_id = rep_base.get("run_id")
    base_immut_rep = ep_work / "logs" / f"reporte_{base_run_id}.json"
    base_export_mp4 = ep_work / "exportacion" / "EP_EB0004_TEST_preview.mp4"
    base_export_sha = sha256_file(base_export_mp4)
    base_ok = (
        p_base.returncode == 0
        and rep_base.get("ok") is True
        and rep_base.get("version_motor") == MOTOR_VERSION
        and bool(base_run_id)
        and base_immut_rep.exists()
    )
    assert base_ok, f"Render base v1 fallo: rc={p_base.returncode}, rep={rep_base}"

    # Guardar snapshot intacto de work v1 para C1-b, C1-c, C2-a y C2-b
    work_v1_snap = out_dir / "work_v1_snapshot"
    shutil.copytree(work, work_v1_snap)

    # ------------------------------------------------------------------
    # 2. C1-a: Conservar clips previos (v1), cambiar A02 a 'pijama' y ejecutar --assemble-only
    # ------------------------------------------------------------------
    print("[2/7] C1-a: --assemble-only con clip A02 obsoleto (debe rechazar sin publicar exito)...", flush=True)
    rep_c1a_p = out_dir / "reporte_c1a_obsoleto.json"
    shutil.copy2(rep_base_p, rep_c1a_p)  # Incluso con reporte previo exitoso en destino
    mp4_c1a_no_creado = out_dir / "out_c1a_no_creado.mp4"
    p_c1a = run_cli(
        script_v2,
        [
            "--preview", "--assemble-only",
            "--work-dir", str(work),
            "--output", str(mp4_c1a_no_creado),
            "--report", str(rep_c1a_p),
        ],
        out_dir / "log_02_c1a_obsoleto.txt",
    )
    rep_c1a = read_json(rep_c1a_p)
    est_c1a = read_json(ep_work / "estado_produccion.json")
    toma_a01_c1a = next((t for t in rep_c1a.get("tomas", []) if t.get("toma_id") == "A01"), {})
    toma_a02_c1a = next((t for t in rep_c1a.get("tomas", []) if t.get("toma_id") == "A02"), {})
    c1a_immut_rep = ep_work / "logs" / f"reporte_{rep_c1a.get('run_id')}.json"
    c1a_export_intacto = (sha256_file(base_export_mp4) == base_export_sha)
    c1a_ok = (
        p_c1a.returncode == 1
        and rep_c1a.get("ok") is False
        and rep_c1a.get("estado") == "failed"
        and rep_c1a.get("etapa_fallo") == "validacion_ensamblado"
        and rep_c1a.get("video_exportado") is None
        and rep_c1a.get("version_motor") == MOTOR_VERSION
        and bool(rep_c1a.get("run_id")) and rep_c1a.get("run_id") != base_run_id
        and toma_a01_c1a.get("ok") is True
        and toma_a02_c1a.get("ok") is False
        and toma_a02_c1a.get("error_code") == "STALE_SHOT_CLIP"
        and toma_a02_c1a.get("hash") != toma_a02_c1a.get("cached_hash")
        and (not mp4_c1a_no_creado.exists())
        and c1a_export_intacto
        and est_c1a.get("ok") is False
        and est_c1a.get("run_id") == rep_c1a.get("run_id")
        and c1a_immut_rep.exists()
    )
    print(f"  [C1-a] ok={c1a_ok} rc={p_c1a.returncode} A02_code={toma_a02_c1a.get('error_code')} mp4_creado={mp4_c1a_no_creado.exists()}", flush=True)

    # ------------------------------------------------------------------
    # 3. C1-b: Clip MP4 alterado en disco (checksum mismatch) con cache_index intacto
    # ------------------------------------------------------------------
    print("[3/7] C1-b: --assemble-only con clip A02 alterado en disco (CLIP_CHECKSUM_MISMATCH)...", flush=True)
    work_c1b = out_dir / "work_c1b_tamper"
    shutil.copytree(work_v1_snap, work_c1b)
    shutil.copy2(
        work_c1b / "EP_EB0004_TEST" / "tomas" / "A01_preview.mp4",
        work_c1b / "EP_EB0004_TEST" / "tomas" / "A02_preview.mp4",
    )
    rep_c1b_p = out_dir / "reporte_c1b_tamper.json"
    mp4_c1b_p = out_dir / "out_c1b_no_creado.mp4"
    p_c1b = run_cli(
        script_v1,
        ["--preview", "--assemble-only", "--work-dir", str(work_c1b), "--output", str(mp4_c1b_p), "--report", str(rep_c1b_p)],
        out_dir / "log_03_c1b_tamper.txt",
    )
    rep_c1b = read_json(rep_c1b_p)
    toma_a02_c1b = next((t for t in rep_c1b.get("tomas", []) if t.get("toma_id") == "A02"), {})
    c1b_ok = (
        p_c1b.returncode == 1
        and rep_c1b.get("ok") is False
        and toma_a02_c1b.get("error_code") == "CLIP_CHECKSUM_MISMATCH"
        and (not mp4_c1b_p.exists())
    )
    print(f"  [C1-b] ok={c1b_ok} rc={p_c1b.returncode} A02_code={toma_a02_c1b.get('error_code')}", flush=True)

    # ------------------------------------------------------------------
    # 4. C1-c: Clips huerfanos sin cache_index.json (MISSING_CACHE_ENTRY)
    # ------------------------------------------------------------------
    print("[4/7] C1-c: --assemble-only con clips huerfanos sin cache_index.json...", flush=True)
    work_c1c = out_dir / "work_c1c_nocache"
    shutil.copytree(work_v1_snap, work_c1c)
    (work_c1c / "EP_EB0004_TEST" / "cache" / "cache_index.json").unlink()
    rep_c1c_p = out_dir / "reporte_c1c_nocache.json"
    mp4_c1c_p = out_dir / "out_c1c_no_creado.mp4"
    p_c1c = run_cli(
        script_v1,
        ["--preview", "--assemble-only", "--work-dir", str(work_c1c), "--output", str(mp4_c1c_p), "--report", str(rep_c1c_p)],
        out_dir / "log_04_c1c_nocache.txt",
    )
    rep_c1c = read_json(rep_c1c_p)
    codes_c1c = {t.get("toma_id"): t.get("error_code") for t in rep_c1c.get("tomas", [])}
    c1c_ok = (
        p_c1c.returncode == 1
        and rep_c1c.get("ok") is False
        and codes_c1c.get("A01") == "MISSING_CACHE_ENTRY"
        and codes_c1c.get("A02") == "MISSING_CACHE_ENTRY"
        and (not mp4_c1c_p.exists())
    )
    print(f"  [C1-c] ok={c1c_ok} rc={p_c1c.returncode} codes={codes_c1c}", flush=True)

    # ------------------------------------------------------------------
    # 5. C1-d: Actualizar SOLO A02 (--shot A02), ensamblar con --assemble-only y comparar vs ref limpia v2
    # ------------------------------------------------------------------
    print("[5/7] C1-d: Actualizar A02 (--shot A02), ensamblar --assemble-only y comparar vs ref limpia v2...", flush=True)
    a01_clip_sha_before = sha256_file(ep_work / "tomas" / "A01_preview.mp4")
    rep_shot_a02_p = out_dir / "reporte_c1d_shot_a02.json"
    p_shot_a02 = run_cli(
        script_v2,
        ["--preview", "--resume", "--shot", "A02", "--work-dir", str(work), "--report", str(rep_shot_a02_p)],
        out_dir / "log_05a_shot_a02.txt",
    )
    assert p_shot_a02.returncode == 0, f"Fallo --shot A02: {p_shot_a02.stderr}"
    a01_clip_sha_after = sha256_file(ep_work / "tomas" / "A01_preview.mp4")

    rep_c1d_p = out_dir / "reporte_c1d_assemble_vigente.json"
    mp4_c1d_p = out_dir / "out_c1d_assemble_vigente.mp4"
    p_c1d = run_cli(
        script_v2,
        ["--preview", "--assemble-only", "--work-dir", str(work), "--output", str(mp4_c1d_p), "--report", str(rep_c1d_p)],
        out_dir / "log_05b_assemble_vigente.txt",
    )
    rep_c1d = read_json(rep_c1d_p)
    probe_c1d = probe_mp4(mp4_c1d_p, fp_bin) if mp4_c1d_p.exists() else {}

    # Referencia limpia v2
    work_ref_v2 = out_dir / "work_ref_v2"
    rep_ref_v2_p = out_dir / "reporte_ref_v2.json"
    mp4_ref_v2_p = out_dir / "out_ref_v2.mp4"
    p_ref_v2 = run_cli(
        script_v2,
        ["--preview", "--no-cache", "--work-dir", str(work_ref_v2), "--output", str(mp4_ref_v2_p), "--report", str(rep_ref_v2_p)],
        out_dir / "log_05c_ref_v2.txt",
    )
    assert p_ref_v2.returncode == 0, f"Fallo ref limpia v2: {p_ref_v2.stderr}"

    cmp_c1d = compare_mp4_decoded(mp4_c1d_p, mp4_ref_v2_p, out_dir / "tmp_cmp_c1d", ff_bin)
    # Comprobar tambien que v1 y v2 efectivamente difieren en A02 (cambio real de vestuario)
    cmp_v1_vs_v2 = compare_mp4_decoded(mp4_base_p, mp4_c1d_p, out_dir / "tmp_cmp_v1_v2", ff_bin)
    # Guardar tira visual comparativa del frame 45 (mitad de A02)
    f_v1 = out_dir / "tmp_cmp_v1_v2" / "dec_a" / "f_0045.png"
    f_asm = out_dir / "tmp_cmp_c1d" / "dec_a" / "f_0045.png"
    f_ref = out_dir / "tmp_cmp_c1d" / "dec_b" / "f_0045.png"
    strip_png = out_dir / "comparativa_c1_vigente_vs_ref_v2.png"
    make_comparison_strip(f_v1, f_asm, f_ref, strip_png)

    c1d_ok = (
        p_c1d.returncode == 0
        and rep_c1d.get("ok") is True
        and rep_c1d.get("estado") == "ok"
        and rep_c1d.get("version_motor") == MOTOR_VERSION
        and len(rep_c1d.get("tomas", [])) == 2
        and all(t.get("ok") is True and t.get("verificado_ensamblado") is True for t in rep_c1d.get("tomas", []))
        and (a01_clip_sha_before == a01_clip_sha_after)
        and probe_c1d.get("frames") == 60
        and probe_c1d.get("audio_streams") == 0
        and abs(probe_c1d.get("duration_s", 0.0) - 2.0) < 0.05
        and cmp_c1d["all_frames_identical"] is True
        and cmp_v1_vs_v2["a01_frames_max_mad"] < 0.5
        and cmp_v1_vs_v2["a02_frames_max_mad"] > 2.0
    )
    print(
        f"  [C1-d] ok={c1d_ok} rc={p_c1d.returncode} frames={probe_c1d.get('frames')} "
        f"exact_vs_ref={cmp_c1d['exact_rgb_matches']}/{cmp_c1d['frames_a']} "
        f"a01_intacto={a01_clip_sha_before == a01_clip_sha_after} "
        f"v1_vs_v2_mad=(A01:{cmp_v1_vs_v2['a01_frames_max_mad']}, A02:{cmp_v1_vs_v2['a02_frames_max_mad']})",
        flush=True,
    )

    # ------------------------------------------------------------------
    # 6. C2-a: Conservar reporte previo exitoso y simular fallo controlado (exit 1 sin reporte nuevo)
    # ------------------------------------------------------------------
    print("[6/7] C2-a: Fallo controlado de Blender (exit 1 sin reporte nuevo) con reporte previo exitoso...", flush=True)
    fake_crash = out_dir / "fake_blender_crash.bat"
    fake_crash.write_text("@echo off\r\necho SIMULATED_BLENDER_CRASH_WITHOUT_REPORT 1>&2\r\nexit /b 1\r\n", encoding="utf-8")

    work_c2a = out_dir / "work_c2a"
    shutil.copytree(work_v1_snap, work_c2a)
    ep_c2a = work_c2a / "EP_EB0004_TEST"
    rep_c2a_shared = out_dir / "reporte_c2a_compartido.json"
    shutil.copy2(rep_base_p, rep_c2a_shared)  # Reporte previo exitoso en la misma ruta

    prev_shot_a02_p = ep_c2a / "logs" / "render_A02_preview.json"
    prev_shot_a02_sha = sha256_file(prev_shot_a02_p)
    prev_immut_p = ep_c2a / "logs" / f"reporte_{base_run_id}.json"
    prev_immut_sha = sha256_file(prev_immut_p)

    p_c2a = run_cli(
        script_v2,
        ["--preview", "--resume", "--blender", str(fake_crash), "--work-dir", str(work_c2a), "--report", str(rep_c2a_shared)],
        out_dir / "log_06_c2a_fallo_exit1.txt",
    )
    rep_c2a = read_json(rep_c2a_shared)
    est_c2a = read_json(ep_c2a / "estado_produccion.json")
    a01_c2a = next((t for t in rep_c2a.get("tomas", []) if t.get("toma_id") == "A01"), {})
    a02_c2a = next((t for t in rep_c2a.get("tomas", []) if t.get("toma_id") == "A02"), {})
    new_run_c2a = rep_c2a.get("run_id")
    new_immut_c2a = ep_c2a / "logs" / f"reporte_{new_run_c2a}.json"

    c2a_ok = (
        p_c2a.returncode == 1
        and rep_c2a.get("ok") is False
        and rep_c2a.get("estado") == "failed"
        and rep_c2a.get("etapa_fallo") == "render_toma"
        and rep_c2a.get("version_motor") == MOTOR_VERSION
        and bool(new_run_c2a) and new_run_c2a != base_run_id
        and (rep_c2a.get("reporte_previo_referencia") or {}).get("prev_run_id") == base_run_id
        and (rep_c2a.get("reporte_previo_referencia") or {}).get("prev_ok") is True
        and a01_c2a.get("ok") is True and a01_c2a.get("desde_cache") is True
        and a02_c2a.get("ok") is False
        and a02_c2a.get("error_code") == "MISSING_OR_STALE_SHOT_REPORT"
        and a02_c2a.get("run_id") == new_run_c2a
        and a02_c2a.get("attempt_id") == f"{new_run_c2a}_A02"
        and (a02_c2a.get("reporte_previo_ignorado") or {}).get("prev_ok") is True
        and len(rep_c2a.get("errores", [])) >= 1
        and est_c2a.get("ok") is False
        and est_c2a.get("estado") == "failed"
        and est_c2a.get("run_id") == new_run_c2a
        and est_c2a.get("toma_fallida") == "A02"
        and new_immut_c2a.exists()
        and sha256_file(prev_immut_p) == prev_immut_sha
        and sha256_file(prev_shot_a02_p) == prev_shot_a02_sha
    )
    print(
        f"  [C2-a] ok={c2a_ok} rc={p_c2a.returncode} new_run_id={new_run_c2a} "
        f"rep_ok={rep_c2a.get('ok')} a02_code={a02_c2a.get('error_code')}",
        flush=True,
    )

    # ------------------------------------------------------------------
    # 7. C2-b: Salida silenciosa (exit 0 sin escribir reporte del intento)
    # ------------------------------------------------------------------
    print("[7/7] C2-b: Salida silenciosa de Blender (exit 0 sin escribir reporte del intento)...", flush=True)
    fake_silent0 = out_dir / "fake_blender_silent_zero.bat"
    fake_silent0.write_text("@echo off\r\necho SIMULATED_SILENT_EXIT_ZERO_NO_REPORT\r\nexit /b 0\r\n", encoding="utf-8")

    work_c2b = out_dir / "work_c2b"
    shutil.copytree(work_v1_snap, work_c2b)
    ep_c2b = work_c2b / "EP_EB0004_TEST"
    rep_c2b_shared = out_dir / "reporte_c2b_compartido.json"
    shutil.copy2(rep_base_p, rep_c2b_shared)

    p_c2b = run_cli(
        script_v2,
        ["--preview", "--resume", "--blender", str(fake_silent0), "--work-dir", str(work_c2b), "--report", str(rep_c2b_shared)],
        out_dir / "log_07_c2b_silent_exit0.txt",
    )
    rep_c2b = read_json(rep_c2b_shared)
    a02_c2b = next((t for t in rep_c2b.get("tomas", []) if t.get("toma_id") == "A02"), {})
    new_run_c2b = rep_c2b.get("run_id")
    c2b_ok = (
        p_c2b.returncode == 1
        and rep_c2b.get("ok") is False
        and rep_c2b.get("estado") == "failed"
        and bool(new_run_c2b) and new_run_c2b not in (base_run_id, new_run_c2a)
        and a02_c2b.get("ok") is False
        and a02_c2b.get("error_code") == "MISSING_OR_STALE_SHOT_REPORT"
        and (ep_c2b / "logs" / f"reporte_{new_run_c2b}.json").exists()
    )
    print(
        f"  [C2-b] ok={c2b_ok} rc={p_c2b.returncode} new_run_id={new_run_c2b} "
        f"rep_ok={rep_c2b.get('ok')} a02_code={a02_c2b.get('error_code')}",
        flush=True,
    )

    global_ok = all([base_ok, c1a_ok, c1b_ok, c1c_ok, c1d_ok, c2a_ok, c2b_ok])
    resumen = {
        "version_motor": MOTOR_VERSION,
        "global_ok": global_ok,
        "base_v1": {
            "ok": base_ok,
            "run_id": base_run_id,
            "mp4_sha256": sha256_file(mp4_base_p),
            "export_sha256": base_export_sha,
        },
        "c1a_assemble_only_obsoleto": {
            "ok": c1a_ok,
            "cli_returncode": p_c1a.returncode,
            "run_id": rep_c1a.get("run_id"),
            "reporte_ok": rep_c1a.get("ok"),
            "etapa_fallo": rep_c1a.get("etapa_fallo"),
            "a01_ok": toma_a01_c1a.get("ok"),
            "a02_ok": toma_a02_c1a.get("ok"),
            "a02_error_code": toma_a02_c1a.get("error_code"),
            "a02_hash_esperado": toma_a02_c1a.get("hash"),
            "a02_hash_cache": toma_a02_c1a.get("cached_hash"),
            "mp4_destino_creado": mp4_c1a_no_creado.exists(),
            "export_previo_intacto": c1a_export_intacto,
            "estado_produccion_ok": est_c1a.get("ok"),
            "reporte_inmutable_existe": c1a_immut_rep.exists(),
        },
        "c1b_clip_checksum_mismatch": {
            "ok": c1b_ok,
            "cli_returncode": p_c1b.returncode,
            "a02_error_code": toma_a02_c1b.get("error_code"),
            "mp4_destino_creado": mp4_c1b_p.exists(),
        },
        "c1c_clips_huerfanos_sin_cache": {
            "ok": c1c_ok,
            "cli_returncode": p_c1c.returncode,
            "error_codes": codes_c1c,
            "mp4_destino_creado": mp4_c1c_p.exists(),
        },
        "c1d_assemble_only_vigente": {
            "ok": c1d_ok,
            "cli_returncode": p_c1d.returncode,
            "run_id": rep_c1d.get("run_id"),
            "a01_clip_reutilizado_intacto": (a01_clip_sha_before == a01_clip_sha_after),
            "probe_mp4": probe_c1d,
            "comparacion_vs_ref_limpia_v2": cmp_c1d,
            "comparacion_v1_vs_v2": cmp_v1_vs_v2,
            "strip_png": str(strip_png.name),
        },
        "c2a_fallo_exit1_sin_reporte": {
            "ok": c2a_ok,
            "cli_returncode": p_c2a.returncode,
            "prev_run_id": base_run_id,
            "new_run_id": new_run_c2a,
            "reporte_ok": rep_c2a.get("ok"),
            "estado": rep_c2a.get("estado"),
            "etapa_fallo": rep_c2a.get("etapa_fallo"),
            "a01_cache_hit": a01_c2a.get("desde_cache"),
            "a02_ok": a02_c2a.get("ok"),
            "a02_error_code": a02_c2a.get("error_code"),
            "a02_attempt_id": a02_c2a.get("attempt_id"),
            "reporte_previo_referencia": rep_c2a.get("reporte_previo_referencia"),
            "a02_reporte_previo_ignorado": a02_c2a.get("reporte_previo_ignorado"),
            "prev_immut_intacto": sha256_file(prev_immut_p) == prev_immut_sha,
            "prev_shot_report_intacto": sha256_file(prev_shot_a02_p) == prev_shot_a02_sha,
            "new_immut_existe": new_immut_c2a.exists(),
        },
        "c2b_fallo_silent_exit0_sin_reporte": {
            "ok": c2b_ok,
            "cli_returncode": p_c2b.returncode,
            "new_run_id": new_run_c2b,
            "reporte_ok": rep_c2b.get("ok"),
            "a02_ok": a02_c2b.get("ok"),
            "a02_error_code": a02_c2b.get("error_code"),
        },
    }
    write_json(out_dir / "resumen_verificacion_eb_t_0004.json", resumen)
    print(f"[DONE] GLOBAL_OK={global_ok} (version_motor={MOTOR_VERSION})", flush=True)
    return 0 if global_ok else 1


if __name__ == "__main__":
    sys.exit(main())
