"""
PRUEBA S — Bateria Automatizada de Errores, Validacion y Recuperacion V5.0.

Comprueba automaticamente los 16 escenarios exigidos en la Seccion 22:
  1.  Personaje inexistente
  2.  Escenario inexistente
  3.  Actuacion inexistente
  4.  Vestuario incompatible
  5.  Prop inexistente
  6.  Duracion negativa
  7.  Accion fuera del intervalo
  8.  Camara obstruida (en Blender real -> deteccion y recuperacion / bloqueo)
  9.  Personajes superpuestos
  10. Salida de realidad temporal inexistente
  11. Conflicto de objetos (doble ocupacion de la misma mano / animal con prop)
  12. Interrupcion del renderizado + reanudacion
  13. Frame PNG corrupto detectado y re-renderizado
  14. Cache desactualizada detectada
  15. Modificacion de una sola toma (invalida solo la toma modificada, reutiliza las intactas!)
  16. Reanudacion completa de un episodio con cache hits reales

Guarda reporte detallado en `reporte_prueba_S.json`.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_v5.compilador_guion import compilar_guion
from motor_v5.director_automatico import producir_episodio
from motor_v5.entorno import write_json
from motor_v5.gestor_cache import validar_png_integro


def _base_valid_script(ep_id: str = "EP_TEST_S") -> dict[str, Any]:
    return {
        "episodio_id": ep_id,
        "titulo": "Prueba S",
        "tipo_continuidad": "AUTOCONCLUSIVO",
        "tomas": [
            {
                "id": "S01",
                "duracion_segundos": 2.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [
                    {"id": "ElBrian", "pos": "izquierda", "mirada": "ElKevin"},
                    {"id": "ElKevin", "pos": "derecha", "mirada": "ElBrian"},
                ],
                "vestuario": {"ElBrian": "base", "ElKevin": "base"},
                "props": [{"id": "refresco", "portador": "ElBrian", "mano": "hand_R"}],
                "acciones": [{"personaje": "ElBrian", "accion": "presumir", "inicio_s": 0.0, "fin_s": 2.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
            {
                "id": "S02",
                "duracion_segundos": 2.0,
                "escenario": "ESTUDIO_NEUTRO",
                "estilo": "REALIDAD",
                "hora": "tarde",
                "clima": "despejado",
                "camara": "plano_medio",
                "personajes": [
                    {"id": "ElBrian", "pos": "centro", "mirada": "camara"},
                ],
                "acciones": [{"personaje": "ElBrian", "accion": "mirada_camara", "inicio_s": 0.0, "fin_s": 2.0}],
                "transicion_entrada": "corte_directo",
                "transicion_salida": "corte_directo",
            },
        ],
    }


def _check_compile_error(name: str, mut_fn, expected_code: str) -> dict[str, Any]:
    g = _base_valid_script()
    mut_fn(g)
    res = compilar_guion(g)
    codes = [e["code"] for e in res["errores"]]
    passed = (not res["ok"]) and (expected_code in codes)
    return {
        "caso": name,
        "ok": passed,
        "codigo_esperado": expected_code,
        "codigos_obtenidos": codes,
        "detalle": res["errores"][0] if res["errores"] else None,
    }


def ejecutar_pruebas_s(out_json: Path | None = None) -> dict[str, Any]:
    casos: list[dict[str, Any]] = []

    # 1..7, 9..11: Validaciones declarativas del compilador
    casos.append(_check_compile_error(
        "01_personaje_inexistente",
        lambda g: g["tomas"][0]["personajes"].append({"id": "ElGokuInexistente", "pos": "fondo"}),
        "UNKNOWN_CHARACTER",
    ))
    casos.append(_check_compile_error(
        "02_escenario_inexistente",
        lambda g: g["tomas"][0].__setitem__("escenario", "ESTACION_ESPACIAL_FAKE"),
        "UNKNOWN_SCENARIO",
    ))
    casos.append(_check_compile_error(
        "03_actuacion_inexistente",
        lambda g: g["tomas"][0]["acciones"].append({"personaje": "ElBrian", "accion": "volar_laser_falso", "inicio_s": 0.0, "fin_s": 1.0}),
        "UNKNOWN_ACTION",
    ))
    casos.append(_check_compile_error(
        "04_vestuario_incompatible",
        lambda g: g["tomas"][0]["vestuario"].__setitem__("ElKevin", "bryan_01"),
        "INCOMPATIBLE_OUTFIT",
    ))
    casos.append(_check_compile_error(
        "05_prop_inexistente",
        lambda g: g["tomas"][0]["props"].append({"id": "sable_de_luz_fake", "portador": "ElKevin"}),
        "UNKNOWN_PROP",
    ))
    casos.append(_check_compile_error(
        "06_duracion_negativa",
        lambda g: g["tomas"][0].__setitem__("duracion_segundos", -3.5),
        "INVALID_DURATION",
    ))
    casos.append(_check_compile_error(
        "07_accion_fuera_de_intervalo",
        lambda g: g["tomas"][0]["acciones"].append({"personaje": "ElKevin", "accion": "confusion", "inicio_s": 0.5, "fin_s": 5.0}),
        "ACTION_OUT_OF_RANGE",
    ))
    casos.append(_check_compile_error(
        "09_personajes_superpuestos",
        lambda g: g["tomas"][0]["personajes"][1].__setitem__("pos", "izquierda"),
        "OVERLAPPING_CHARACTERS",
    ))
    casos.append(_check_compile_error(
        "10_salida_realidad_inexistente",
        lambda g: g["tomas"][0].__setitem__("realidad_temporal", {"accion": "salir", "nombre": "sueno_que_no_existe"}),
        "EXIT_NONEXISTENT_REALITY",
    ))
    casos.append(_check_compile_error(
        "11_conflicto_de_objetos",
        lambda g: g["tomas"][0]["props"].append({"id": "celular", "portador": "ElBrian", "mano": "hand_R"}),
        "PROP_HAND_CONFLICT",
    ))

    # --- PRUEBAS REALES EN BLENDER (CASOS 8, 12, 13, 14, 15, 16) ---
    work_s = ROOT / "producciones" / "_pruebas_S"
    work_s.mkdir(parents=True, exist_ok=True)

    # 8. Camara obstruida (dentro de una pared/edificio de interior_la_guadalupana con ubicacion_forzada!)
    g_cam = _base_valid_script("EP_S08_CAM_OBSTRUIDA")
    g_cam["tomas"] = [{
        "id": "S08_OBS",
        "duracion_segundos": 0.5,
        "escenario": "interior_la_guadalupana",
        "estilo": "REALIDAD",
        "hora": "tarde",
        "clima": "despejado",
        "camara": {
            "tipo": "plano_medio",
            "ubicacion_forzada": [0.0, 2.95, 1.5],  # detras/dentro de la pared trasera y estante!
            "objetivo_forzado": [-0.5, -0.55, 1.4],
        },
        "personajes": [{"id": "ElBrian", "pos": "cliente_mostrador_1", "mirada": "camara"}],
    }]
    p_cam = work_s / "s08_cam_obstruida.json"
    write_json(p_cam, g_cam)
    r_cam = producir_episodio(p_cam, mode="storyboard", work_base_dir=work_s, allow_cam_recovery=False)
    casos.append({
        "caso": "08_camara_obstruida_detectada",
        "ok": (not r_cam["ok"]) and r_cam.get("etapa") == "render_toma" and ("CameraRecoveryFailedError" in str(r_cam.get("error", ""))),
        "etapa": r_cam.get("etapa"),
        "error_detectado": str(r_cam.get("error", ""))[:260],
    })

    # 12, 13, 14, 15, 16: Ciclo completo de interrupcion, frame corrupto, cache desactualizada,
    # modificacion de una sola toma y reanudacion limpia en modo storyboard (rapido y real en Blender!)
    g_rec = _base_valid_script("EP_S_RECUPERACION")
    g_rec["tomas"][0]["duracion_segundos"] = 0.4
    g_rec["tomas"][0]["acciones"][0]["fin_s"] = 0.4
    g_rec["tomas"][1]["duracion_segundos"] = 0.4
    g_rec["tomas"][1]["acciones"][0]["fin_s"] = 0.4
    p_rec = work_s / "s_recuperacion.json"
    write_json(p_rec, g_rec)

    # 12a. Simular produccion interrumpida tras renderizar solo S01
    r1 = producir_episodio(p_rec, mode="animatic", only_shots=["S01"], work_base_dir=work_s, resume=False)
    # 12b. Reanudar episodio completo -> S01 debe ser CACHE HIT y S02 se renderiza!
    r2 = producir_episodio(p_rec, mode="animatic", work_base_dir=work_s, resume=True)
    r2_map = {t["toma_id"]: t for t in r2.get("reporte", {}).get("tomas", [])}
    ok_12 = bool(r1["ok"] and r2["ok"] and r2_map.get("S01", {}).get("desde_cache") is True and r2_map.get("S02", {}).get("desde_cache") is False)
    casos.append({
        "caso": "12_interrupcion_y_reanudacion",
        "ok": ok_12,
        "S01_cache_hit": r2_map.get("S01", {}).get("desde_cache"),
        "S02_renderizada": not r2_map.get("S02", {}).get("desde_cache", True),
    })

    # 13. Corromper un PNG de frames de S02 y su MP4 -> verificar deteccion + regeneracion!
    ep_rec_dir = Path(r2["ep_dir"])
    bad_png = ep_rec_dir / "frames" / "S02_animatic" / "frame_0001.png"
    bad_mp4 = ep_rec_dir / "tomas" / "S02_animatic.mp4"
    bad_png.write_bytes(b"CORRUPT_PNG_BYTES")
    bad_mp4.write_bytes(b"CORRUPT_MP4")
    png_detected_bad = not validar_png_integro(bad_png)
    r3 = producir_episodio(p_rec, mode="animatic", work_base_dir=work_s, resume=True)
    r3_map = {t["toma_id"]: t for t in r3.get("reporte", {}).get("tomas", [])}
    png_repaired = validar_png_integro(bad_png)
    casos.append({
        "caso": "13_frame_corrupto_detectado_y_reparado",
        "ok": bool(png_detected_bad and r3["ok"] and png_repaired and (not r3_map.get("S02", {}).get("desde_cache", True)) and r3_map.get("S01", {}).get("desde_cache") is True),
        "png_detectado_corrupto": png_detected_bad,
        "png_reparado": png_repaired,
        "S02_re_renderizada": not r3_map.get("S02", {}).get("desde_cache", True),
        "S01_mantuvo_cache": r3_map.get("S01", {}).get("desde_cache"),
    })

    # 14 & 15. Modificar SOLO la toma S02 -> S01 sigue en cache (hit), S02 se detecta desactualizada y se regenera!
    g_mod = copy.deepcopy(g_rec)
    g_mod["tomas"][1]["acciones"][0]["accion"] = "orgullo"
    write_json(p_rec, g_mod)
    r4 = producir_episodio(p_rec, mode="animatic", work_base_dir=work_s, resume=True)
    r4_map = {t["toma_id"]: t for t in r4.get("reporte", {}).get("tomas", [])}
    ok_14_15 = bool(r4["ok"] and r4_map.get("S01", {}).get("desde_cache") is True and r4_map.get("S02", {}).get("desde_cache") is False)
    casos.append({
        "caso": "14_cache_desactualizada_detectada",
        "ok": ok_14_15,
        "S02_invalidada_y_regenerada": not r4_map.get("S02", {}).get("desde_cache", True),
    })
    casos.append({
        "caso": "15_modificacion_una_sola_toma",
        "ok": ok_14_15,
        "S01_reutilizada_sin_rerender": r4_map.get("S01", {}).get("desde_cache"),
        "S02_regenerada": not r4_map.get("S02", {}).get("desde_cache", True),
    })

    # 16. Reanudacion completa sin cambios -> 100% cache hits (cero invocaciones a Blender!)
    r5 = producir_episodio(p_rec, mode="animatic", work_base_dir=work_s, resume=True)
    r5_tomas = r5.get("reporte", {}).get("tomas", [])
    ok_16 = bool(r5["ok"] and len(r5_tomas) == 2 and all(t.get("desde_cache") is True for t in r5_tomas))
    casos.append({
        "caso": "16_reanudacion_episodio_100pct_cache",
        "ok": ok_16,
        "cache_hits": sum(1 for t in r5_tomas if t.get("desde_cache")),
        "total_tomas": len(r5_tomas),
    })

    passed = sum(1 for c in casos if c["ok"])
    rep = {
        "prueba": "PRUEBA_S_ERRORES_Y_RECUPERACION",
        "ok": passed == len(casos),
        "aprobados": passed,
        "total": len(casos),
        "casos": casos,
    }
    target = out_json or (ROOT / "reporte_prueba_S.json")
    write_json(target, rep)
    print(f"[PRUEBA S] {passed}/{len(casos)} casos aprobados -> {target}")
    for c in casos:
        print(f"  [{'OK' if c['ok'] else 'FAIL'}] {c['caso']}")
    return rep


if __name__ == "__main__":
    r = ejecutar_pruebas_s()
    sys.exit(0 if r["ok"] else 1)
