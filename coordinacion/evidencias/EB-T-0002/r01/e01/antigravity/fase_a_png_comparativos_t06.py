"""
Fase A de verificacion aislada para EB-T-0002/r01/e01:
  1. Verificacion unitaria de esquema, compilador y retrocompatibilidad (C1).
  2. Extraccion de fotograma baseline V5.0.0 de T06_DESPERTAR_SALON (00:46).
  3. Renders storyboard PNG rapidos y aislados de T06_DESPERTAR_SALON:
     - Original sin modificar (camara="reaccion", angulo_yaw=null -> auto)
     - Explicito angulo_yaw=3.14 (radianes)
     - Control explicito angulo_yaw=0.0 (radianes)
  4. Generacion de PNG comparativo lado a lado para inspeccion visual.
"""

from __future__ import annotations

import copy
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFont
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.compilador_guion import compilar_archivo, compilar_guion, generar_esquema_json_v5
from motor_v5.director_automatico import producir_episodio
from motor_v5.entorno import detect_ffmpeg, read_json, write_json

EVID_DIR = Path(__file__).resolve().parent
OUT_PNG_DIR = EVID_DIR / "png_comparativos_T06"
GUIONES_PRUEBA_DIR = EVID_DIR / "guiones_prueba"
OUT_PNG_DIR.mkdir(parents=True, exist_ok=True)
GUIONES_PRUEBA_DIR.mkdir(parents=True, exist_ok=True)


def run_compiler_checks() -> dict:
    schema_gen = generar_esquema_json_v5()
    schema_disk = read_json(ROOT / "ESQUEMA_GUION_V5.json")
    prop_gen = schema_gen["properties"]["tomas"]["items"]["properties"]["camara"]["oneOf"][1]["properties"].get("angulo_yaw")
    prop_disk = schema_disk["properties"]["tomas"]["items"]["properties"]["camara"]["oneOf"][1]["properties"].get("angulo_yaw")
    assert prop_gen is not None and prop_gen == prop_disk, "Desfase entre generar_esquema_json_v5() y ESQUEMA_GUION_V5.json"

    compat_results = []
    for rel in [
        "TRANSFERENCIA_GUIONISTA_V4/ejemplo_guion_v4.json",
        "guiones/EP_PRUEBA_R_REFRESCO.json",
        "guiones/EP_PRUEBA_T_EPISODIO_LARGO.json",
        "EJEMPLO_EPISODIO_COMPLETO_V5.json",
        "EJEMPLO_INTERACCION_OBJETOS.json",
        "EJEMPLO_REALIDADES_TEMPORALES.json",
    ]:
        res = compilar_archivo(ROOT / rel)
        assert res["ok"], f"Fallo retrocompatibilidad en {rel}: {res['errores']}"
        compat_results.append({
            "archivo": rel,
            "ok": True,
            "version_compilador": res["guion_compilado"]["version_compilador"],
            "total_tomas": res["guion_compilado"]["total_tomas"],
        })

    base_t = read_json(ROOT / "guiones/EP_PRUEBA_T_EPISODIO_LARGO.json")
    t06_idx = next(i for i, x in enumerate(base_t["tomas"]) if x["id"] == "T06_DESPERTAR_SALON")

    # Caso default null
    r_def = compilar_guion(base_t)
    assert r_def["ok"] and r_def["guion_compilado"]["tomas"][t06_idx]["camara"]["angulo_yaw"] is None

    # Caso explicito 3.14
    g_314 = copy.deepcopy(base_t)
    g_314["tomas"][t06_idx]["camara"] = {"tipo": "reaccion", "angulo_yaw": 3.14}
    r_314 = compilar_guion(g_314)
    assert r_314["ok"] and r_314["guion_compilado"]["tomas"][t06_idx]["camara"]["angulo_yaw"] == 3.14

    # Caso explicito 0 (entero -> float 0.0)
    g_0 = copy.deepcopy(base_t)
    g_0["tomas"][t06_idx]["camara"] = {"tipo": "reaccion", "angulo_yaw": 0}
    r_0 = compilar_guion(g_0)
    assert r_0["ok"] and r_0["guion_compilado"]["tomas"][t06_idx]["camara"]["angulo_yaw"] == 0.0

    # Casos invalidos
    invalid_checks = []
    for label, bad_val in [("string", "3.14"), ("bool_true", True), ("nan", float("nan")), ("inf", float("inf"))]:
        g_bad = copy.deepcopy(base_t)
        g_bad["tomas"][t06_idx]["camara"] = {"tipo": "reaccion", "angulo_yaw": bad_val}
        r_bad = compilar_guion(g_bad)
        codes = [e["code"] for e in r_bad["errores"]]
        assert (not r_bad["ok"]) and ("INVALID_CAMERA_YAW" in codes), f"No rechazo {label}: {codes}"
        invalid_checks.append({"caso": label, "rechazado": True, "codigos": codes})

    summary = {
        "version_motor": MOTOR_VERSION,
        "esquema_sincronizado": True,
        "angulo_yaw_schema": prop_disk,
        "retrocompatibilidad": compat_results,
        "default_null_ok": True,
        "explicito_314_ok": True,
        "explicito_0_ok": True,
        "invalidos_rechazados": invalid_checks,
    }
    write_json(EVID_DIR / "verificacion_compilador_c1.json", summary)
    print("[OK] Verificacion de compilador y esquema completada.")
    return summary


def extract_baseline_frame() -> Path:
    ff = str(detect_ffmpeg())
    src_mp4 = ROOT / "validacion_T_episodio_largo.mp4"
    out_png = OUT_PNG_DIR / "baseline_v500_T06_46s.png"
    subprocess.run(
        [ff, "-y", "-ss", "46.0", "-i", str(src_mp4), "-frames:v", "1", str(out_png)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[OK] Baseline extraido: {out_png}")
    return out_png


def build_comparison_sheet(panels: list[tuple[str, Path]], out_path: Path) -> None:
    pw, ph = 360, 640
    header_h = 46
    pad = 12
    cols = 3
    rows = (len(panels) + cols - 1) // cols
    canvas_w = cols * pw + (cols + 1) * pad
    canvas_h = rows * (ph + header_h) + (rows + 1) * pad + 56
    canvas = Image.new("RGB", (canvas_w, canvas_h), (24, 26, 32))
    draw = ImageDraw.Draw(canvas)
    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
    except Exception:
        font_title = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    draw.text(
        (pad, 14),
        f"EB-T-0002 Fase A — Comparativa PNG T06_DESPERTAR_SALON (Motor V{MOTOR_VERSION})",
        fill=(255, 214, 51),
        font=font_title,
    )

    for idx, (label, img_p) in enumerate(panels):
        r, c = divmod(idx, cols)
        x = pad + c * (pw + pad)
        y = 56 + pad + r * (ph + header_h + pad)
        im = Image.open(img_p).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y + ph, x + pw, y + ph + header_h], fill=(38, 42, 52))
        draw.text((x + 8, y + ph + 8), label, fill=(240, 244, 250), font=font_lbl)

    canvas.save(out_path)
    print(f"[OK] Comparativa guardada: {out_path}")


def main() -> int:
    run_compiler_checks()
    baseline_png = extract_baseline_frame()

    orig_t_path = ROOT / "guiones/EP_PRUEBA_T_EPISODIO_LARGO.json"
    base_t = read_json(orig_t_path)
    t06_idx = next(i for i, x in enumerate(base_t["tomas"]) if x["id"] == "T06_DESPERTAR_SALON")

    # 1. Storyboard sobre guion ORIGINAL sin modificar (camara="reaccion", angulo_yaw=null -> auto)
    res_auto = producir_episodio(
        guion_path=orig_t_path,
        mode="storyboard",
        resume=False,
        only_shots=["T06_DESPERTAR_SALON"],
        work_base_dir=OUT_PNG_DIR / "work_t06_auto",
        report_out=OUT_PNG_DIR / "reporte_t06_auto_storyboard.json",
    )
    assert res_auto["ok"], f"Fallo T06 auto: {res_auto}"

    # 2. Storyboard con copia aislada: angulo_yaw explicito = 3.14
    g_314 = copy.deepcopy(base_t)
    g_314["episodio_id"] = "EP_T06_TEST_YAW_314"
    g_314["tomas"][t06_idx]["camara"] = {"tipo": "reaccion", "angulo_yaw": 3.14}
    p_314 = GUIONES_PRUEBA_DIR / "EP_T06_TEST_YAW_314.json"
    write_json(p_314, g_314)
    res_314 = producir_episodio(
        guion_path=p_314,
        mode="storyboard",
        resume=False,
        only_shots=["T06_DESPERTAR_SALON"],
        work_base_dir=OUT_PNG_DIR / "work_t06_yaw314",
        report_out=OUT_PNG_DIR / "reporte_t06_yaw314_storyboard.json",
    )
    assert res_314["ok"], f"Fallo T06 yaw 3.14: {res_314}"

    # 3. Storyboard control con copia aislada: angulo_yaw explicito = 0.0 (obediencia estricta al JSON)
    g_000 = copy.deepcopy(base_t)
    g_000["episodio_id"] = "EP_T06_TEST_YAW_000"
    g_000["tomas"][t06_idx]["camara"] = {"tipo": "reaccion", "angulo_yaw": 0.0}
    p_000 = GUIONES_PRUEBA_DIR / "EP_T06_TEST_YAW_000.json"
    write_json(p_000, g_000)
    res_000 = producir_episodio(
        guion_path=p_000,
        mode="storyboard",
        resume=False,
        only_shots=["T06_DESPERTAR_SALON"],
        work_base_dir=OUT_PNG_DIR / "work_t06_yaw000",
        report_out=OUT_PNG_DIR / "reporte_t06_yaw000_storyboard.json",
    )
    assert res_000["ok"], f"Fallo T06 yaw 0.0: {res_000}"

    # Imprimir trazas de camara obtenidas
    for tag, r in [("AUTO_ORIG", res_auto), ("YAW_3.14", res_314), ("YAW_0.0", res_000)]:
        cam = r["reporte"]["tomas"][0]["camara"]
        print(f"[{tag}] cam_meta =", json.dumps({
            "objetivo_solicitado": cam.get("objetivo_solicitado"),
            "objetivo_resuelto": cam.get("objetivo_resuelto"),
            "fuente_objetivo": cam.get("fuente_objetivo"),
            "angulo_yaw_solicitado": cam.get("angulo_yaw_solicitado"),
            "facing_yaw_base": cam.get("facing_yaw_base"),
            "facing_yaw_resuelto": cam.get("facing_yaw_resuelto"),
            "fuente_facing_yaw": cam.get("fuente_facing_yaw"),
            "wfront_visible": cam.get("wfront_visible"),
            "cam_loc": cam.get("cam_loc"),
            "lens": cam.get("lens"),
            "intentos": cam.get("intentos"),
        }, ensure_ascii=False))

    auto_dir = Path(res_auto["ep_dir"]) / "previews"
    y314_dir = Path(res_314["ep_dir"]) / "previews"
    y000_dir = Path(res_000["ep_dir"]) / "previews"

    panels = [
        ("1. ANTES V5.0.0 (00:46)\nEspalda de Brian (sin fix)", baseline_png),
        ("2. DESPUES V5.0.1 AUTO\ninicio (despertar, yaw auto)", auto_dir / "T06_DESPERTAR_SALON_sb_inicio.png"),
        ("3. DESPUES V5.0.1 AUTO\nmedio (reaccion + gota sudor)", auto_dir / "T06_DESPERTAR_SALON_sb_medio.png"),
        ("4. EXPLICITO angulo_yaw=3.14\ninicio (parametro JSON -> cam)", y314_dir / "T06_DESPERTAR_SALON_sb_inicio.png"),
        ("5. EXPLICITO angulo_yaw=3.14\nmedio (rostro y mirada)", y314_dir / "T06_DESPERTAR_SALON_sb_medio.png"),
        ("6. CONTROL angulo_yaw=0.0\nConfirma obediencia al JSON", y000_dir / "T06_DESPERTAR_SALON_sb_medio.png"),
    ]
    build_comparison_sheet(panels, OUT_PNG_DIR / "comparativa_T06_antes_despues.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
