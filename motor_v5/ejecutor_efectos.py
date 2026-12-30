"""
Ejecutor de Efectos 3D (Blender) y Postproceso 2D/Montaje (FFmpeg + Pillow) V5.0.

Responsabilidades:
  1. En Blender (`aplicar_efectos_3d_toma`):
     - Estilos narrativos (`estilos_narrativos.aplicar_estilo_narrativo`) con LOD real.
     - Efectos comicos 3D (`fx_comedia`: gota_sudor, signos, lineas, estrellas, temblor, etc.).
     - Efectos de cuarta pared (`cuarta_pared`: modo_malla, revelar_estudio, encuentro_lowpoly).
  2. Post-render (`aplicar_postproceso_toma` — funciona en Python estandar SIN bpy!):
     - Postproceso de estilo (nearest-neighbor retro, step FPS, overlays de estilo, SIN banners tecnicos).
     - HUDs comicos (`hud_comedia`: preserva valores negativos y >100% como Confianza=195 y Credibilidad=-20).
     - Satira grafica 2D (periodicos, graficas manipuladas, redes sociales, boletas).
     - Efectos temporales (`fx_narrativos`: congelamiento, camara lenta/rapida, rebobinado, repeticion).
     - Exporta siempre SIN pista de audio (`-an`) conservando exactamente los frames requeridos.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from motor_v5.entorno import detect_ffmpeg, ensure_paths_on_syspath
from motor_v5.registro_recursos import ACCIONES_CUARTA_PARED

ensure_paths_on_syspath()

_NERVOUS_OR_4TH_ACTIONS = set(ACCIONES_CUARTA_PARED) | {
    "mentir_nervioso", "verguenza", "verguenza_ajena", "equivocarse",
    "ser_descubierto", "preocupacion", "mostrar_preocupacion", "arrepentirse",
    "inmovil_sorpresa", "confusion", "sorpresa_contenida", "reaccion_exagerada",
}


def _pick_default_fx_target(shot: dict[str, Any], ctx: dict[str, Any]) -> tuple[str | None, float, float]:
    """Elige el personaje objetivo mas coherente cuando un fx_comedia se declara como string simple."""
    dur_s = float(shot["duracion_segundos"])
    rigs = ctx["rigs"]
    if not rigs:
        return None, 0.0, dur_s
    # Prioridad 1: personaje con accion nerviosa o de cuarta pared
    for acc in shot.get("acciones", []):
        if acc["personaje"] in rigs and acc["accion"] in _NERVOUS_OR_4TH_ACTIONS:
            return acc["personaje"], float(acc["inicio_s"]), float(acc["fin_s"])
    # Prioridad 2: protagonista (ElBrian si esta en la toma) o primer personaje
    if "ElBrian" in rigs:
        return "ElBrian", 0.0, dur_s
    first = next(iter(rigs.keys()))
    return first, 0.0, dur_s


def _keyframe_visibility_range(obj, f_start: int, f_end: int, total_frames: int):
    """Muestra un objeto FX y sus hijos solo dentro de [f_start, f_end]."""
    targets = [obj] + list(obj.children_recursive)
    for f in (1, max(1, f_start - 1), f_start, min(total_frames, f_end), min(total_frames, f_end + 1)):
        vis = (f_start <= f <= f_end)
        for o in targets:
            o.hide_viewport = not vis
            o.hide_render = not vis
            o.keyframe_insert(data_path="hide_viewport", frame=f)
            o.keyframe_insert(data_path="hide_render", frame=f)


def aplicar_efectos_3d_toma(
    ctx: dict[str, Any],
    shot_tl: dict[str, Any],
    mode: str = "final",
) -> dict[str, Any]:
    """Aplica estilo narrativo, FX comicos 3D y cuarta pared dentro de Blender."""
    import bpy
    import cuarta_pared as cp4
    import estilos_narrativos as estn
    import fx_comedia as fxc

    scene = ctx["scene"]
    shot = ctx["shot"]
    fps = int(scene.render.fps or 30)
    h_in = int(shot_tl.get("handle_in_frames", 0))
    render_frames = int(shot_tl.get("frames_render", 30))
    rigs = ctx["rigs"]
    applied: dict[str, Any] = {"estilo": shot["estilo"], "lod_stats": None, "fx_3d": [], "cuarta_pared": []}

    # --- 1. ESTILO NARRATIVO (CON LOD REAL CUANDO APLICA) ---
    estilo = shot.get("estilo", "REALIDAD")
    if estilo != "REALIDAD":
        # Guardar limite de resolucion del modo (preview/animatic/storyboard no deben subir a 1080p!)
        max_rx = int(scene.render.resolution_x)
        max_ry = int(scene.render.resolution_y)
        max_samples = int(scene.eevee.taa_render_samples)
        subj_loc = tuple(next(iter(ctx["positions"].values()))["loc"]) if ctx["positions"] else ctx["origin"]
        est_info = estn.aplicar_estilo_narrativo(scene, estilo=estilo, intensidad=1.0, subject_loc=subj_loc)
        applied["lod_stats"] = est_info.get("lod_stats")
        if mode != "final":
            scene.render.resolution_x = min(max_rx, int(scene.render.resolution_x))
            scene.render.resolution_y = min(max_ry, int(scene.render.resolution_y))
            scene.eevee.taa_render_samples = min(max_samples, int(scene.eevee.taa_render_samples))

    # --- 2. EFECTOS COMICOS 3D (fx_comedia.py) ---
    for idx_fx, fx in enumerate(shot.get("fx_comedia", [])):
        ftipo = fx["tipo"]
        target_cid = fx.get("personaje")
        ini_s = float(fx.get("inicio_s", 0.0))
        fin_s = float(fx.get("fin_s", shot["duracion_segundos"]))
        if not target_cid or target_cid not in rigs:
            auto_cid, auto_ini, auto_fin = _pick_default_fx_target(shot, ctx)
            target_cid = auto_cid
            if fx.get("personaje") is None and ini_s == 0.0 and abs(fin_s - float(shot["duracion_segundos"])) < 1e-4:
                ini_s, fin_s = auto_ini, auto_fin
        if not target_cid or target_cid not in rigs:
            continue

        rig = rigs[target_cid]
        p_head = rig.get("head") or rig["root"]
        f0 = max(1, h_in + int(round(ini_s * fps)) + 1)
        f1 = min(render_frames, max(f0, h_in + int(round(fin_s * fps))))
        fx_name = f"V5FX_{ftipo}_{target_cid}_{idx_fx}"
        fx_obj = None

        if ftipo == "gota_sudor":
            fx_obj = fxc.add_gota_sudor(fx_name, loc=(0.36, -0.34, 0.34), parent=p_head)
        elif ftipo == "signo_exclamacion":
            fx_obj = fxc.add_signo_exclamacion(fx_name, loc=(0.0, 0.0, 0.96), parent=p_head)
        elif ftipo == "signo_interrogacion":
            fx_obj = fxc.add_signo_interrogacion(fx_name, loc=(0.0, 0.0, 0.96), parent=p_head)
        elif ftipo == "triple_interrogacion":
            fx_obj = fxc.add_triple_interrogacion(fx_name, loc=(0.0, 0.0, 1.02), parent=p_head)
        elif ftipo == "lineas_sorpresa":
            fx_obj = fxc.add_lineas_sorpresa(fx_name, loc=(0.0, 0.0, 0.88), parent=p_head)
        elif ftipo == "estrellas_comicas":
            fx_obj = fxc.add_estrellas_comicas(fx_name, loc=(0.0, 0.0, 0.95), parent=p_head)
        elif ftipo == "indicador_confusion":
            fx_obj = fxc.add_indicador_confusion(fx_name, loc=(0.0, 0.0, 0.96), parent=p_head)
        elif ftipo == "lineas_preocupacion":
            fx_obj = fxc.add_lineas_preocupacion(fx_name, loc=(0.0, -0.38, 0.45), parent=p_head)
        elif ftipo == "lineas_velocidad":
            fx_obj = fxc.add_lineas_velocidad(fx_name, loc=(0.0, 0.35, 1.35), parent=rig["root"])
        elif ftipo == "lineas_impacto":
            fx_obj = fxc.add_lineas_impacto(fx_name, loc=(0.0, 0.0, 1.55), parent=rig["root"])
        elif ftipo == "nube_polvo":
            fx_obj = fxc.add_nube_polvo(fx_name, loc=tuple(ctx["positions"][target_cid]["loc"]))
        elif ftipo == "sombra_rostro":
            fx_obj = fxc.add_sombra_rostro(rig, name=fx_name, intensidad=float(fx.get("intensidad", 0.85)))
        elif ftipo in ("ojos_abiertos", "pupilas_reducidas", "mirada_perdida"):
            fxc.set_ojos_reaccion(rig, modo=ftipo, frame=f0)
            fxc.set_ojos_reaccion(rig, modo="normal", frame=min(render_frames, f1 + 1))
        elif ftipo in ("sonrojo", "palido", "morado", "verde_mareo"):
            tono = "verde" if ftipo == "verde_mareo" else ftipo
            fxc.set_color_facial_temporal(rig, tono=tono)
        elif ftipo in ("fondo_oscuro", "fondo_blanco", "fondo_radial"):
            t_bg = ftipo.replace("fondo_", "")
            ploc = ctx["positions"][target_cid]["loc"]
            fx_obj = fxc.add_fondo_dramatico(fx_name, tipo=t_bg, loc=(ploc[0], ploc[1] + 2.1, ploc[2] + 1.6))
        elif ftipo == "temblor_comico":
            base_l = tuple(ctx["positions"][target_cid]["loc"])
            for ff in range(f0, f1 + 1):
                fxc.apply_temblor_comico(rig, base_l, ff, intensidad=0.045 * float(fx.get("intensidad", 1.0)))

        if fx_obj is not None and (f0 > 1 or f1 < render_frames):
            _keyframe_visibility_range(fx_obj, f0, f1, render_frames)

        applied["fx_3d"].append({"tipo": ftipo, "personaje": target_cid, "f0": f0, "f1": f1})

    # --- 3. EFECTOS DE CUARTA PARED 3D (cuarta_pared.py) ---
    for cp_item in shot.get("cuarta_pared", []):
        ctipo = cp_item.get("tipo")
        if ctipo == "modo_malla":
            cid = cp_item.get("personaje")
            if cid and cid in rigs:
                objs = [o for o in [rigs[cid]["root"]] + list(rigs[cid]["root"].children_recursive) if o.type == "MESH"]
            else:
                objs = [o for r in rigs.values() for o in r["root"].children_recursive if o.type == "MESH"]
            cp4.activar_modo_malla_temporal(objs, grosor=float(cp_item.get("grosor", 0.015)))
            applied["cuarta_pared"].append(ctipo)
        elif ctipo == "revelar_estudio":
            keep = [r["root"] for r in rigs.values()] + [a["root"] for a in ctx["animals"].values()]
            cp4.revelar_estudio_fondo(scene, keep_roots=keep)
            applied["cuarta_pared"].append(ctipo)

    return applied


# ---------------------------------------------------------------------------
# POSTPROCESO DE TOMA EN PYTHON ESTANDAR (SIN bpy): ESTILOS, HUD, SATIRA, FX
# ---------------------------------------------------------------------------

def _run_ff(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def aplicar_postproceso_toma(
    raw_mp4: Path,
    out_mp4: Path,
    shot: dict[str, Any],
    shot_tl: dict[str, Any],
    mode: str = "final",
    ffmpeg_exe: str | Path | None = None,
    work_dir: Path | None = None,
) -> Path:
    """
    Aplica el postproceso limpio de una toma sobre su MP4 crudo (SIN banners de diagnostico
    y SIN pista de audio), garantizando resolucion objetivo y cantidad exacta de frames.
    """
    import hud_comedia as hud
    import satira_grafica as satg
    import fx_narrativos as fxn

    ff = str(detect_ffmpeg(ffmpeg_exe))
    target_w, target_h = (540, 960) if mode == "preview" else ((360, 640) if mode == "animatic" else (1080, 1920))
    fps = 30
    expected_frames = int(shot_tl["frames_render"])
    estilo = shot.get("estilo", "REALIDAD")

    # Configuracion de postproceso del estilo (extraida sin importar bpy!)
    from motor_v5.registro_recursos import get_registro
    est_meta = get_registro().categoria("estilos").get(estilo, {})
    step_fps = int(est_meta.get("step_fps", 30))
    nearest = estilo in ("SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA", "VIDEOJUEGO_RETRO", "CAMARA_SEGURIDAD")

    cur = raw_mp4
    temps: list[Path] = []

    def _next_tmp(tag: str) -> Path:
        p = out_mp4.with_name(f"{out_mp4.stem}_{tag}.mp4")
        temps.append(p)
        return p

    # --- 1. ESTILO NARRATIVO (STEP FPS, NEAREST UPSCALE, FILTROS Y OVERLAY DE ESTILO SIN BANNER TECNICO) ---
    vfs: list[str] = []
    if step_fps < fps:
        vfs.append(f"fps={step_fps},fps={fps}")
    vfs.append(f"scale={target_w}:{target_h}:flags={'neighbor' if nearest else 'lanczos'}")

    if estilo == "IMAGINACION_CUADERNO":
        vfs.append("eq=saturation=1.28:contrast=1.06:brightness=0.05")
    elif estilo == "COMIC":
        vfs.append("eq=saturation=1.35:contrast=1.22")
    elif estilo in ("RECUERDO_ANTIGUO", "VIDEO_CASERO", "CAMARA_SEGURIDAD", "RECUERDO_INFANCIA"):
        g = 22 if estilo in ("RECUERDO_ANTIGUO", "VIDEO_CASERO") else (18 if estilo == "CAMARA_SEGURIDAD" else 10)
        vfs.append(f"noise=alls={g}:allf=t+u")
        if estilo == "RECUERDO_ANTIGUO":
            bh = int(round(target_h * 0.125))
            vfs.append(f"drawbox=x=0:y=0:w={target_w}:h={bh}:color=black@0.92:t=fill")
            vfs.append(f"drawbox=x=0:y={target_h - bh}:w={target_w}:h={bh}:color=black@0.92:t=fill")

    needs_style_ov = estilo in (
        "SUENO_LEVE", "SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA", "RECUERDO_INCIERTO",
        "IMAGINACION_CUADERNO", "COMIC", "VIDEOJUEGO_RETRO", "CAMARA_SEGURIDAD",
        "CELULAR", "VIDEO_CASERO", "DOCUMENTAL", "NOTICIERO", "TRANSMISION_DEPORTIVA",
    )
    fog_map = {
        "SUENO_LEVE": ([0.84, 0.76, 0.96], 0.16),
        "SUENO_RETRO": ([0.68, 0.84, 0.92], 0.24),
        "SUENO_RETRO_EXTREMO": ([0.54, 0.78, 0.84], 0.30),
        "PESADILLA": ([0.18, 0.06, 0.26], 0.36),
        "RECUERDO_INCIERTO": ([0.88, 0.88, 0.86], 0.28),
    }

    if needs_style_ov:
        ov_png = out_mp4.with_suffix(".stov.png")
        ex_ov: dict[str, Any] = {}
        if estilo in fog_map:
            ex_ov["fog_col"], ex_ov["fog_alpha"] = fog_map[estilo]
        hud.render_style_overlay_png(ov_png, estilo=estilo, banner_label=None, extra=ex_ov)
        nxt = _next_tmp("st")
        _run_ff([
            ff, "-y", "-i", str(cur), "-i", str(ov_png),
            "-filter_complex", f"[0:v]{','.join(vfs)}[b];[1:v]scale={target_w}:{target_h}[ov];[b][ov]overlay=0:0[v]",
            "-map", "[v]", "-r", str(fps), "-frames:v", str(expected_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(nxt),
        ])
        ov_png.unlink(missing_ok=True)
        cur = nxt
    else:
        nxt = _next_tmp("sc")
        _run_ff([
            ff, "-y", "-i", str(cur),
            "-vf", ",".join(vfs),
            "-r", str(fps), "-frames:v", str(expected_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(nxt),
        ])
        cur = nxt

    # --- 2. HUD COMICO (PRESERVA VALORES NEGATIVOS Y >100% COMO 195 Y -20!) ---
    hud_spec = shot.get("hud")
    if isinstance(hud_spec, dict) and any(hud_spec.get(k) for k in ("stats", "mission", "inventory", "achievement", "phone", "minimap")):
        ov_hud = out_mp4.with_suffix(".hudov.png")
        if hud.HAS_PIL:
            hud._render_spec_png(ov_hud, hud_spec)
        else:
            from motor_v5.entorno import detect_pil_python
            py_pil = str(detect_pil_python())
            payload = json.dumps({"mode": "spec", "out_png": str(ov_hud), "spec": hud_spec}, ensure_ascii=False)
            subprocess.run([py_pil, str(Path(hud.__file__)), "--render-json", payload], check=True)
        nxt = _next_tmp("hud")
        _run_ff([
            ff, "-y", "-i", str(cur), "-i", str(ov_hud),
            "-filter_complex", f"[1:v]scale={target_w}:{target_h}[ov];[0:v][ov]overlay=0:0[v]",
            "-map", "[v]", "-r", str(fps), "-frames:v", str(expected_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(nxt),
        ])
        ov_hud.unlink(missing_ok=True)
        cur = nxt

    # --- 3. SATIRA GRAFICA 2D (PERIODICO / GRAFICA MANIPULADA / RED SOCIAL / BOLETA) ---
    sat_spec = shot.get("satira_grafica")
    if sat_spec:
        sat_list = sat_spec if isinstance(sat_spec, list) else [sat_spec]
        for s_idx, item in enumerate(sat_list):
            if not isinstance(item, dict) or item.get("tipo") == "lona_3d":
                continue
            spng = out_mp4.with_suffix(f".sat{s_idx}.png")
            stipo = item.get("tipo")
            if stipo == "periodico":
                satg.generar_periodico(spng, item.get("titular", "ULTIMA HORA"), item.get("bajada", ""))
            elif stipo == "grafica":
                satg.generar_grafica_manipulada(spng, item.get("titulo", "ENCUESTA"), item.get("barras"))
            elif stipo == "red_social":
                satg.generar_red_social(spng, item.get("usuario", "@ElChismoso"), item.get("texto", ""), item.get("comentarios"))
            elif stipo == "boleta":
                satg.generar_boleta(spng, item.get("alumno", "BRIAN RAMIREZ"), item.get("materias"))
            else:
                continue
            ow = int(round(target_w * 0.92))
            ox = (target_w - ow) // 2
            oy = int(round(target_h * 0.54))
            nxt = _next_tmp(f"sat{s_idx}")
            _run_ff([
                ff, "-y", "-i", str(cur), "-i", str(spng),
                "-filter_complex", f"[1:v]scale={ow}:-1[ov];[0:v][ov]overlay={ox}:{oy}:format=auto[v]",
                "-map", "[v]", "-r", str(fps), "-frames:v", str(expected_frames),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(nxt),
            ])
            spng.unlink(missing_ok=True)
            cur = nxt

    # --- 4. EFECTOS TEMPORALES EXPLICITOS (fx_narrativos.py) ---
    for e_idx, et in enumerate(shot.get("efectos_temporales", [])):
        etipo = et.get("tipo")
        nxt = _next_tmp(f"et{e_idx}")
        if etipo == "camara_lenta":
            fxn.camara_lenta(cur, nxt, factor=float(et.get("factor", 0.5)))
        elif etipo == "camara_rapida":
            fxn.camara_rapida(cur, nxt, factor=float(et.get("factor", 2.0)))
        elif etipo == "rebobinado":
            fxn.rebobinado(cur, nxt, speed=float(et.get("factor", 2.0)))
        elif etipo == "congelamiento":
            fxn.congelamiento_imagen(
                cur, nxt,
                freeze_at_s=float(et.get("inicio_s", 1.0)),
                freeze_dur_s=float(et.get("duracion_s", shot["duracion_segundos"])),
                label=et.get("titulo"),
            )
        elif etipo == "etiqueta_narrativa":
            fxn.estampar_etiqueta_narrativa(
                cur, nxt,
                et.get("titulo", ""), et.get("subtitulo", ""),
                color_hex=et.get("color_hex", "#FFD633"),
            )
        else:
            continue
        # Normalizar al numero exacto de frames y resolucion objetivo sin audio
        nxt_norm = _next_tmp(f"etn{e_idx}")
        _run_ff([
            ff, "-y", "-i", str(nxt),
            "-vf", f"scale={target_w}:{target_h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2",
            "-r", str(fps), "-frames:v", str(expected_frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-an", str(nxt_norm),
        ])
        cur = nxt_norm

    # Mover resultado final limpio a out_mp4
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if cur != out_mp4:
        if out_mp4.exists():
            out_mp4.unlink()
        cur.replace(out_mp4)
    for t_p in temps:
        if t_p != out_mp4 and t_p.exists():
            t_p.unlink(missing_ok=True)
    return out_mp4
