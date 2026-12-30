#!/usr/bin/env python3
"""
CLI Universal de Produccion JSON a Video — El Brian V5.0.

Ejemplos de uso:
  python producir_episodio.py guiones/EP001.json --validate-only
  python producir_episodio.py guiones/EP001.json --storyboard
  python producir_episodio.py guiones/EP001.json --animatic
  python producir_episodio.py guiones/EP001.json --preview
  python producir_episodio.py guiones/EP001.json --final
  python producir_episodio.py guiones/EP001.json --resume
  python producir_episodio.py guiones/EP001.json --shot T03
  python producir_episodio.py guiones/EP001.json --assemble-only
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5.director_automatico import producir_episodio


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="producir_episodio.py",
        description="Motor Universal de Produccion JSON a Video 3D sin audio — El Brian V5.0",
    )
    p.add_argument("guion", help="Ruta al archivo de guion declarativo JSON.")

    # Modos de produccion
    mg = p.add_mutually_exclusive_group()
    mg.add_argument("--validate-only", action="store_true", help="Valida guion, recursos, timeline y continuidad sin renderizar.")
    mg.add_argument("--storyboard", action="store_true", help="Genera 3 imagenes clave representativas por toma.")
    mg.add_argument("--animatic", action="store_true", help="Genera previsualizacion economica completa (360x640, 10fps->30fps).")
    mg.add_argument("--preview", action="store_true", help="Genera video de revision a 540x960 @ 30fps con actuaciones y efectos.")
    mg.add_argument("--final", action="store_true", help="Genera video vertical oficial 1080x1920 @ 30fps sin audio (por defecto).")

    # Reanudacion y seleccion de tomas
    p.add_argument("--resume", action="store_true", default=False, help="Reanuda reutilizando tomas y frames integros en cache.")
    p.add_argument("--no-cache", action="store_true", default=False, help="Fuerza re-render completo ignorando cache previa.")
    p.add_argument("--shot", action="append", dest="shots", help="Renderiza solamente la toma indicada (puede repetirse).")
    p.add_argument("--from-shot", dest="from_shot", help="Renderiza desde la toma indicada hasta el final.")
    p.add_argument("--assemble-only", action="store_true", help="Ensambla nuevamente el episodio usando tomas ya renderizadas.")

    # Rutas y configuracion portable
    p.add_argument("--output", help="Ruta destino para el MP4 ensamblado.")
    p.add_argument("--work-dir", help="Carpeta base donde crear el directorio del episodio (defecto: producciones/).")
    p.add_argument("--contact-sheet", help="Ruta destino para la hoja de contacto PNG.")
    p.add_argument("--report", help="Ruta destino para el reporte JSON de produccion.")
    p.add_argument("--blender", help="Ruta explicita al ejecutable de Blender (opcional; se detecta automaticamente).")
    p.add_argument("--ffmpeg", help="Ruta explicita a FFmpeg (opcional; se detecta automaticamente).")
    p.add_argument("--seed", type=int, help="Sobreescribe semilla determinista del episodio.")
    p.add_argument("--audio-durations", help="JSON externo {dialogo_id: duracion_s} para recalcular tiempos sin generar audio.")
    p.add_argument("--clean-temp", action="store_true", help="Elimina frames PNG intermedios del episodio al terminar.")
    p.add_argument("--confirm-canon", action="store_true", help="Operacion explicita: registra consecuencias oficiales en CONTINUIDAD_EPISODIOS.json.")
    p.add_argument("--max-cam-attempts", type=int, default=7, help="Maximo de intentos automaticos de recuperacion de camara.")
    p.add_argument("--no-cam-recovery", action="store_true", help="Desactiva la recuperacion automatica de camara (util para diagnostico).")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.validate_only:
        mode = "validate"
    elif args.storyboard:
        mode = "storyboard"
    elif args.animatic:
        mode = "animatic"
    elif args.preview:
        mode = "preview"
    else:
        mode = "final"

    resume = (not args.no_cache) if (args.resume or not args.no_cache) else False

    try:
        res = producir_episodio(
            guion_path=args.guion,
            mode=mode,
            resume=resume,
            only_shots=args.shots,
            from_shot=args.from_shot,
            assemble_only=args.assemble_only,
            output_path=args.output,
            work_base_dir=args.work_dir,
            clean_temp=args.clean_temp,
            blender_exe=args.blender,
            ffmpeg_exe=args.ffmpeg,
            seed_override=args.seed,
            audio_durations_path=args.audio_durations,
            confirm_canon=args.confirm_canon,
            max_cam_attempts=args.max_cam_attempts,
            allow_cam_recovery=not args.no_cam_recovery,
            contact_sheet_out=args.contact_sheet,
            report_out=args.report,
        )
    except Exception as ex:
        print(f"[ERROR] {type(ex).__name__}: {ex}", file=sys.stderr)
        return 1

    if not res.get("ok"):
        print("[FALLO PRODUCCION]", file=sys.stderr)
        print(json.dumps(res, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(f"[OK] Episodio '{res.get('episodio_id')}' completado en modo '{mode}'.")
    if res.get("video"):
        print(f"  Video:   {res['video']}")
    if res.get("reporte_path"):
        print(f"  Reporte: {res['reporte_path']}")
    if res.get("qc") and res["qc"]["verificacion_automatica"].get("hoja_contacto"):
        print(f"  Hoja QC: {res['qc']['verificacion_automatica']['hoja_contacto']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
