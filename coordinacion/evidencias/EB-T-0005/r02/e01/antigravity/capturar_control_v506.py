#!/usr/bin/env python3
"""
Captura de referencia limpia sobre el motor V5.0.6 intacto (antes de implementar EB-T-0005)
para demostrar posteriormente que V5.0.7 conserva exactamente la imagen y duracion.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5.director_automatico import producir_episodio
from motor_v5.entorno import detect_ffmpeg, detect_ffprobe, write_json

EVID_DIR = Path(__file__).resolve().parent
CTRL_DIR = EVID_DIR / "control_v506"
GUION_PATH = EVID_DIR / "guion_eb_t_0005.json"

GUION_PRUEBA = {
    "episodio_id": "EP_PRUEBA_EB_T_0005",
    "titulo": "Prueba Aislada Progreso En Vivo EB-T-0005",
    "tipo_continuidad": "AUTOCONCLUSIVO",
    "sinopsis": "Prueba aislada de dos tomas para control de imagen, duracion y progreso en vivo.",
    "semilla": 5007,
    "tomas": [
        {
            "id": "P01_TOMA_LARGA",
            "duracion_segundos": 4.0,
            "escenario": "interior_la_guadalupana",
            "estilo": "REALIDAD",
            "hora": "tarde",
            "clima": "despejado",
            "camara": "mostrador_dos",
            "personajes": [
                {"id": "DonaLety", "pos": "detras_mostrador", "mirada": "ElBrian"},
                {"id": "ElBrian", "pos": "izquierda", "mirada": "DonaLety"},
            ],
            "vestuario": {"DonaLety": "base", "ElBrian": "base"},
            "acciones": [
                {"personaje": "ElBrian", "accion": "dudar_explicacion", "inicio_s": 0.4, "fin_s": 3.6},
            ],
            "dialogos": [
                {
                    "personaje": "ElBrian",
                    "inicio_s": 0.3,
                    "modo": "presumido",
                    "texto": "Ahorita vas a ver como avanza esta toma cuadro por cuadro.",
                }
            ],
            "transicion_entrada": "corte_directo",
            "transicion_salida": "disolucion",
        },
        {
            "id": "P02_TOMA_CORTA",
            "duracion_segundos": 1.5,
            "escenario": "ESTUDIO_NEUTRO",
            "estilo": "REALIDAD",
            "hora": "tarde",
            "clima": "despejado",
            "camara": "plano_medio",
            "personajes": [
                {"id": "ElKevin", "pos": "centro", "mirada": "camara"},
            ],
            "vestuario": {"ElKevin": "base"},
            "dialogos": [
                {
                    "personaje": "ElKevin",
                    "inicio_s": 0.2,
                    "modo": "normal",
                    "texto": "Si quedo al cien.",
                }
            ],
            "transicion_entrada": "disolucion",
            "transicion_salida": "corte_directo",
        },
    ],
}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_mp4(mp4: Path) -> dict:
    ffp = str(detect_ffprobe(detect_ffmpeg()))
    out = subprocess.check_output(
        [
            ffp, "-v", "error", "-count_frames",
            "-show_entries", "stream=codec_type,codec_name,width,height,nb_read_frames,avg_frame_rate,duration",
            "-show_entries", "format=duration",
            "-of", "json", str(mp4),
        ],
        text=True,
    )
    return json.loads(out)


def main() -> int:
    CTRL_DIR.mkdir(parents=True, exist_ok=True)
    write_json(GUION_PATH, GUION_PRUEBA)

    out_mp4 = CTRL_DIR / "control_v506_preview.mp4"
    rep_json = CTRL_DIR / "reporte_control_v506.json"
    res = producir_episodio(
        guion_path=GUION_PATH,
        mode="preview",
        resume=False,
        output_path=out_mp4,
        work_base_dir=CTRL_DIR / "work",
        report_out=rep_json,
    )
    assert res.get("ok") is True, f"Control V5.0.6 fallo: {res}"
    assert out_mp4.exists(), "No se genero MP4 de control V5.0.6"

    info = probe_mp4(out_mp4)
    v_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    a_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    resumen = {
        "version_motor": MOTOR_VERSION,
        "ok": True,
        "guion_sha256": sha256_file(GUION_PATH),
        "video_path": str(out_mp4.relative_to(ROOT).as_posix()),
        "video_sha256": sha256_file(out_mp4),
        "reporte_path": str(rep_json.relative_to(ROOT).as_posix()),
        "video_frames": int(v_streams[0]["nb_read_frames"]),
        "video_width": int(v_streams[0]["width"]),
        "video_height": int(v_streams[0]["height"]),
        "video_duration_s": float(info["format"]["duration"]),
        "audio_streams": len(a_streams),
        "run_id": res.get("run_id"),
    }
    write_json(CTRL_DIR / "resumen_control_v506.json", resumen)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
