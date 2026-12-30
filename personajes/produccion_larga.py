"""
Pipeline modular y REANUDABLE para episodios de CUALQUIER duración (30 s, 2–3 min, 5–10 min, especiales).
Ventajas clave:
  - Renderiza por escena y por toma independiente (no carga toda la historia en una sola escena pesada).
  - Reanuda renderizados interrumpidos saltando tomas o frames PNG ya existentes.
  - Modo borrador/animatic rápido (540x960 @ 15fps) y modo oficial final (1080x1920 @ 30fps).
  - Separa pistas de diálogo, ambiente y SFX, y ensambla el episodio completo vía FFmpeg.
"""

import json
import subprocess
from pathlib import Path

BLENDER_EXE = r"C:\Users\jaque\.gemini\antigravity\scratch\blender-5.3.1-windows-x64\blender.exe"


def render_shot_if_needed(shot_cfg: dict, out_dir: Path, draft: bool = False) -> Path:
    """
    Renderiza una toma individual en out_dir/<shot_id>/frame_XXXX.png.
    Si el MP4 parcial de la toma ya existe, lo reutiliza automáticamente (reanudación).
    """
    sid = shot_cfg["id"]
    shot_mp4 = out_dir / f"{sid}{'_draft' if draft else ''}.mp4"
    if shot_mp4.exists() and shot_mp4.stat().st_size > 10000:
        print(f"  [RESUME] Toma {sid} ya existe -> reutilizando {shot_mp4.name}")
        return shot_mp4

    script = shot_cfg["script"]
    extra_args = [
        "--shot-id", sid,
        "--out-mp4", str(shot_mp4),
        "--draft" if draft else "--final",
        "--validate-cameras",
    ]
    cmd = [BLENDER_EXE, "--background", "--python", str(script), "--"] + extra_args
    subprocess.run(cmd, check=True)
    return shot_mp4


def validate_before_render(scene, cam_obj, frames, subject_objs=None, shot_name="Shot", strict=True):
    """
    Puerta de calidad obligatoria antes de renderizar cualquier toma en episodios largos.
    Delega a `validar_camaras.validar_camara_toma` (cámara dentro de sólido, obstrucción,
    planos de textura cercanos, personajes fuera de cuadro y colisiones en movimiento).
    """
    import validar_camaras as vcam
    return vcam.validar_camara_toma(
        scene, cam_obj,
        frames=frames,
        subject_objs=subject_objs,
        shot_name=shot_name,
        strict=strict,
    )


def stitch_episode(
    shot_mp4s: list[Path],
    out_mp4: Path,
    master_audio: Path | None = None,
    ass_sub: Path | None = None,
    transitions: list[str] | None = None,
):
    """
    Concatena tomas independientes en el episodio final (opcionalmente aplicando transiciones
    narrativas de `transiciones_narrativas.py` entre tomas consecutivas).
    """
    if transitions and any(t != "corte_directo" for t in transitions):
        import transiciones_narrativas as trn
        tmp_tr = out_mp4.with_suffix(".tr_base.mp4")
        trn.ensamblar_secuencia_con_transiciones(shot_mp4s, transitions, tmp_tr)
        if not (master_audio and master_audio.exists()) and not (ass_sub and ass_sub.exists()):
            tmp_tr.replace(out_mp4)
            print(f"OK! Episodio con transiciones ensamblado: {out_mp4}")
            return out_mp4
        # Si hay audio/subtítulos, aplicar sobre tmp_tr
        cmd = ["ffmpeg", "-y", "-i", str(tmp_tr)]
        if master_audio and master_audio.exists():
            cmd += ["-i", str(master_audio), "-map", "0:v:0", "-map", "1:a:0"]
        if ass_sub and ass_sub.exists():
            esc = str(ass_sub).replace("\\", "/").replace(":", "\\:")
            cmd += ["-vf", f"ass='{esc}'", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17"]
        else:
            cmd += ["-c:v", "copy"]
        if master_audio and master_audio.exists():
            cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd.append(str(out_mp4))
        subprocess.run(cmd, check=True)
        tmp_tr.unlink(missing_ok=True)
        print(f"OK! Episodio ensamblado: {out_mp4}")
        return out_mp4

    concat_txt = out_mp4.with_suffix(".concat.txt")
    lines = [f"file '{str(p).replace(chr(92), '/')}'" for p in shot_mp4s]
    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt)]
    if master_audio and master_audio.exists():
        cmd += ["-i", str(master_audio), "-map", "0:v:0", "-map", "1:a:0"]
    if ass_sub and ass_sub.exists():
        esc = str(ass_sub).replace("\\", "/").replace(":", "\\:")
        cmd += ["-vf", f"ass='{esc}'", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17"]
    else:
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17"]
    if master_audio and master_audio.exists():
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd.append(str(out_mp4))
    subprocess.run(cmd, check=True)
    concat_txt.unlink(missing_ok=True)
    print(f"OK! Episodio ensamblado: {out_mp4}")
    return out_mp4


def cleanup_blender_orphans():
    """Libera bloques de datos huérfanos en Blender entre tomas largas para controlar la memoria."""
    import bpy
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras, bpy.data.node_groups):
        for item in list(coll):
            if item.users == 0:
                try:
                    coll.remove(item)
                except Exception:
                    pass


def run_manifest(manifest_path: str | Path, draft: bool = False):
    """Ejecuta un manifiesto JSON de episodio largo (múltiples escenas y tomas reanudables)."""
    mp = Path(manifest_path)
    data = json.loads(mp.read_text(encoding="utf-8"))
    out_dir = mp.parent / data.get("work_dir", "_tmp_prod")
    out_dir.mkdir(parents=True, exist_ok=True)

    rendered = [render_shot_if_needed(sh, out_dir, draft=draft) for sh in data["shots"]]
    out_final = mp.parent / (data["output_draft"] if draft else data["output_final"])
    audio = (mp.parent / data["audio_master"]) if data.get("audio_master") else None
    subs = (mp.parent / data["subtitles_ass"]) if data.get("subtitles_ass") else None
    return stitch_episode(rendered, out_final, master_audio=audio, ass_sub=subs)
