"""
Sistema de Continuidad Automatica y Realidades Temporales Anidadas V5.0 para "El Brian".

Mantiene un estado de entrada y salida determinista para cada toma del episodio:
  - Personajes, posiciones, orientaciones, vestuarios y expresiones.
  - Props sostenidos (con mano/slot exacto) y props depositados en superficies (mostrador/mesa).
  - Transferencias de objetos entre personajes o entre superficie y mano (continuidad automatica!).
  - Estado de puertas, vehiculos, hora y clima.
  - Pila anidada de realidades temporales (sueno, pesadilla, recuerdo, fantasia, cutaway):
    al entrar se guarda snapshot completo; al salir se restaura todo sin fugas al mundo real.
  - Modos de continuidad del universo (AUTOCONCLUSIVO, CONTINUIDAD_PARCIAL, CONTINUIDAD_TOTAL):
    las pruebas NUNCA modifican CONTINUIDAD_EPISODIOS.json ni universo_canon.json; solo
    una operacion explicita e independiente (`confirmar_episodio_oficial`) registra consecuencias.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from motor_v5.entorno import PROJECT_ROOT, read_json, write_json
from motor_v5.registro_recursos import RegistroRecursos, get_registro


def _estado_base_vacio(guion: dict[str, Any]) -> dict[str, Any]:
    return {
        "episodio_id": guion["episodio_id"],
        "escenario_actual": None,
        "hora": "atardecer",
        "clima": "despejado",
        "realidad_activa": {"nombre": "REALIDAD", "tipo": "realidad", "profundidad": 0},
        "vestuarios": {},          # char_id -> outfit_id
        "posiciones": {},          # char_id -> pos (semantica o [x,y,z])
        "orientaciones": {},       # char_id -> yaw
        "expresiones": {},         # char_id -> ultima accion/expresion
        "props_portadores": {},    # instancia_id -> {prop_id, portador, slot}
        "props_superficies": {},   # instancia_id -> {prop_id, escenario, superficie}
        "puertas": {},             # puerta_id -> angulo_deg
        "vehiculos": {},           # veh_id -> {tipo, pos, rot_z, luces, puerta_abierta}
        "gags_activos": [],
        "relaciones_temporales": [],
    }


def _is_surface_ref(ref: str | None) -> bool:
    if not ref:
        return False
    r = str(ref).lower()
    return r in ("superficie", "mostrador", "mesa", "suelo", "escenario") or r.startswith("superficie_")


def planificar_continuidad_episodio(
    guion_compilado: dict[str, Any],
    registro: RegistroRecursos | None = None,
    out_dir: str | Path | None = None,
) -> dict[str, Any]:
    """
    Calcula el estado de entrada y salida de CADA toma, resolviendo herencia de vestuario,
    transferencia de props entre tomas y aislamiento completo de realidades temporales anidadas.
    """
    reg = registro or get_registro()
    prop_cat = reg.categoria("props")
    state = _estado_base_vacio(guion_compilado)
    reality_snapshots: list[dict[str, Any]] = []
    por_toma: dict[str, dict[str, Any]] = {}
    alertas: list[dict[str, Any]] = []

    for sh in guion_compilado["tomas"]:
        tid = sh["id"]
        rt = sh.get("realidad_temporal")
        estilo = sh.get("estilo", "REALIDAD")
        auto_isolated = (rt is None) and (estilo in ("SUENO_RETRO", "SUENO_RETRO_EXTREMO", "PESADILLA"))

        # --- 1. ENTRADA A REALIDAD TEMPORAL (O CUTAWAY AISLADO) ---
        pushed_here = False
        pop_after_shot = False
        if rt is not None:
            accion_rt = rt["accion"]
            if accion_rt == "entrar":
                reality_snapshots.append({
                    "nombre": rt["nombre"],
                    "tipo": rt["tipo"],
                    "revertir_al_salir": rt.get("revertir_al_salir", True),
                    "snapshot": copy.deepcopy(state),
                })
                state["realidad_activa"] = {
                    "nombre": rt["nombre"],
                    "tipo": rt["tipo"],
                    "profundidad": len(reality_snapshots),
                }
                pushed_here = True
            elif accion_rt == "aislada":
                reality_snapshots.append({
                    "nombre": rt["nombre"],
                    "tipo": rt["tipo"],
                    "revertir_al_salir": rt.get("revertir_al_salir", True),
                    "snapshot": copy.deepcopy(state),
                })
                state["realidad_activa"] = {
                    "nombre": rt["nombre"],
                    "tipo": rt["tipo"],
                    "profundidad": len(reality_snapshots),
                }
                pushed_here = True
                pop_after_shot = True
            elif accion_rt == "salir":
                if reality_snapshots:
                    frame_rt = reality_snapshots.pop()
                    if frame_rt.get("revertir_al_salir", True):
                        state = copy.deepcopy(frame_rt["snapshot"])
        elif auto_isolated:
            reality_snapshots.append({
                "nombre": f"auto_{tid}",
                "tipo": "sueno" if "SUENO" in estilo else "pesadilla",
                "revertir_al_salir": True,
                "snapshot": copy.deepcopy(state),
            })
            state["realidad_activa"] = {
                "nombre": f"auto_{tid}",
                "tipo": "sueno" if "SUENO" in estilo else "pesadilla",
                "profundidad": len(reality_snapshots),
            }
            pushed_here = True
            pop_after_shot = True

        estado_entrada = copy.deepcopy(state)

        # --- 2. RESOLVER ESTADO EFECTIVO DE INICIO DE LA TOMA (HEREDADO + EXPLICITO) ---
        esc = sh["escenario"]
        mismo_escenario = (state["escenario_actual"] == esc)
        state["escenario_actual"] = esc
        state["hora"] = sh["hora"]
        state["clima"] = sh["clima"]

        chars_presentes = [c["id"] for c in sh.get("personajes", [])]
        vestuarios_efectivos: dict[str, str] = {}
        for cid in chars_presentes:
            if cid in sh.get("vestuario", {}):
                vestuarios_efectivos[cid] = sh["vestuario"][cid]
                state["vestuarios"][cid] = sh["vestuario"][cid]
            elif cid in state["vestuarios"]:
                vestuarios_efectivos[cid] = state["vestuarios"][cid]
            else:
                vestuarios_efectivos[cid] = "base"

        # Posiciones iniciales
        for ch in sh.get("personajes", []):
            cid = ch["id"]
            if ch.get("pos") is not None:
                state["posiciones"][cid] = ch["pos"]
            if ch.get("yaw") is not None:
                state["orientaciones"][cid] = ch["yaw"]

        # Props heredados de tomas anteriores (para personajes presentes o mismo escenario!)
        props_efectivos_inicio: list[dict[str, Any]] = []
        declared_ids = {p["instancia_id"] for p in sh.get("props", [])}
        declared_prop_types = {p["id"] for p in sh.get("props", [])}
        declared_holder_slots = {
            (p.get("portador"), p.get("slot") or prop_cat.get(p["id"], {}).get("slot_defecto", "hand_R"))
            for p in sh.get("props", [])
            if p.get("portador")
        }

        # Heredar props sostenidos por personajes presentes si NO fueron redeclarados,
        # NO colisionan en el mismo (portador, slot) con un prop explicito de esta toma
        # ni estamos entrando a una realidad temporal distinta.
        if not pushed_here:
            for inst_id, pinfo in list(state["props_portadores"].items()):
                holder = pinfo.get("portador")
                pslot = pinfo.get("slot", "hand_R")
                if (holder, pslot) in declared_holder_slots:
                    # El nuevo prop explicito reemplaza el objeto previo en esa misma mano/slot
                    state["props_portadores"].pop(inst_id, None)
                    continue
                if holder in chars_presentes and inst_id not in declared_ids and pinfo["prop_id"] not in declared_prop_types:
                    props_efectivos_inicio.append({
                        "id": pinfo["prop_id"],
                        "instancia_id": inst_id,
                        "portador": holder,
                        "slot": pslot,
                        "pos": None,
                        "rot": None,
                        "heredado_continuidad": True,
                    })
            # Heredar props dejados sobre superficies del mismo escenario
            if mismo_escenario:
                for inst_id, sinfo in list(state["props_superficies"].items()):
                    if sinfo.get("escenario") == esc and inst_id not in declared_ids:
                        props_efectivos_inicio.append({
                            "id": sinfo["prop_id"],
                            "instancia_id": inst_id,
                            "portador": None,
                            "slot": "ground",
                            "pos": sinfo["superficie"],
                            "rot": None,
                            "heredado_continuidad": True,
                        })

        # Agregar props declarados explicitamente en la toma
        for pr in sh.get("props", []):
            inst_id = pr["instancia_id"]
            pid = pr["id"]
            holder = pr.get("portador")
            slot = pr.get("slot") or prop_cat.get(pid, {}).get("slot_defecto", "hand_R")
            props_efectivos_inicio.append({**pr, "slot": slot, "heredado_continuidad": False})
            if holder:
                state["props_portadores"][inst_id] = {"prop_id": pid, "portador": holder, "slot": slot}
                state["props_superficies"].pop(inst_id, None)
            elif pr.get("pos"):
                state["props_superficies"][inst_id] = {"prop_id": pid, "escenario": esc, "superficie": pr["pos"]}
                state["props_portadores"].pop(inst_id, None)

        # Vehiculos
        for vh in sh.get("vehiculos", []):
            state["vehiculos"][vh["id"]] = {
                "tipo": vh["tipo"],
                "pos": vh["pos"],
                "rot_z": vh["rot_z"],
                "luces": vh["luces"],
                "puerta_abierta": vh["puerta_abierta"],
            }

        # Gags
        for g in sh.get("gags_fondo", []):
            if g["id"] not in state["gags_activos"]:
                state["gags_activos"].append(g["id"])

        # --- 3. EVOLUCION DURANTE LA TOMA (MOVIMIENTOS, TRANSFERENCIAS, ACCIONES) ---
        for mv in sorted(sh.get("movimientos", []), key=lambda x: x["inicio_s"]):
            if mv.get("a") is not None:
                state["posiciones"][mv["personaje"]] = mv["a"]
            if mv.get("yaw_final") is not None:
                state["orientaciones"][mv["personaje"]] = mv["yaw_final"]
            if mv.get("puerta"):
                state["puertas"][mv["puerta"]] = 78.0 if mv["tipo"] in ("entrar", "salir") else 0.0

        for tr in sorted(sh.get("transferencias_props", []), key=lambda x: x["tiempo_s"]):
            inst_id = tr["instancia_id"]
            pid = tr["prop_id"]
            dest = tr.get("a")
            slot = tr.get("slot") or prop_cat.get(pid, {}).get("slot_defecto", "hand_R")
            if dest is None or _is_surface_ref(dest):
                sup = tr.get("superficie") or dest or "superficie_mostrador"
                state["props_portadores"].pop(inst_id, None)
                state["props_superficies"][inst_id] = {"prop_id": pid, "escenario": esc, "superficie": sup}
            else:
                state["props_superficies"].pop(inst_id, None)
                state["props_portadores"][inst_id] = {"prop_id": pid, "portador": dest, "slot": slot}

        for acc in sorted(sh.get("acciones", []), key=lambda x: x["fin_s"]):
            state["expresiones"][acc["personaje"]] = acc["accion"]

        estado_fin_toma_interno = copy.deepcopy(state)

        # --- 4. SALIDA AUTOMATICA DE REALIDAD TEMPORAL AISLADA (CUTAWAY / SUENO DE 1 TOMA) ---
        restauro_al_salir = False
        if pop_after_shot and reality_snapshots:
            frame_rt = reality_snapshots.pop()
            if frame_rt.get("revertir_al_salir", True):
                state = copy.deepcopy(frame_rt["snapshot"])
                restauro_al_salir = True

        estado_salida_siguiente = copy.deepcopy(state)

        rec = {
            "toma_id": tid,
            "realidad_en_toma": estado_fin_toma_interno["realidad_activa"],
            "restauro_realidad_al_salir": restauro_al_salir,
            "vestuarios_efectivos": vestuarios_efectivos,
            "props_efectivos_inicio": props_efectivos_inicio,
            "estado_entrada": estado_entrada,
            "estado_fin_toma": estado_fin_toma_interno,
            "estado_salida_para_siguiente": estado_salida_siguiente,
        }
        por_toma[tid] = rec

        if out_dir is not None:
            cdir = Path(out_dir) / "continuidad"
            write_json(cdir / f"estado_entrada_{tid}.json", {
                "toma_id": tid,
                "vestuarios_efectivos": vestuarios_efectivos,
                "props_efectivos_inicio": props_efectivos_inicio,
                "estado_entrada": estado_entrada,
            })
            write_json(cdir / f"estado_salida_{tid}.json", {
                "toma_id": tid,
                "restauro_realidad_al_salir": restauro_al_salir,
                "estado_fin_toma": estado_fin_toma_interno,
                "estado_salida_para_siguiente": estado_salida_siguiente,
            })

    # Cerrar automaticamente cualquier realidad abierta que no tuvo toma de salida explicita
    while reality_snapshots:
        frame_rt = reality_snapshots.pop()
        if frame_rt.get("revertir_al_salir", True):
            state = copy.deepcopy(frame_rt["snapshot"])
        alertas.append({
            "code": "AUTO_CLOSED_REALITY",
            "mensaje": f"Realidad temporal '{frame_rt['nombre']}' cerrada automaticamente al final del episodio.",
        })

    resumen = {
        "episodio_id": guion_compilado["episodio_id"],
        "tipo_continuidad": guion_compilado["tipo_continuidad"],
        "consecuencias_declaradas": guion_compilado.get("consecuencias_permanentes", []),
        "canon_modificado": False,
        "nota_canon": "El renderizado y las pruebas NO alteran el canon permanente. Usa --confirm-canon para registrar oficialmente un episodio.",
        "estado_final_episodio": state,
        "alertas": alertas,
        "por_toma": por_toma,
    }
    if out_dir is not None:
        write_json(Path(out_dir) / "continuidad" / "resumen_continuidad.json", resumen)
    return resumen


def confirmar_episodio_oficial(guion_compilado: dict[str, Any]) -> dict[str, Any]:
    """
    Operacion explicita e independiente (--confirm-canon) que registra las consecuencias
    oficiales de un episodio aprobado en CONTINUIDAD_EPISODIOS.json sin tocar universo_canon.json.
    """
    modo = guion_compilado.get("tipo_continuidad", "AUTOCONCLUSIVO")
    path_con = PROJECT_ROOT / "CONTINUIDAD_EPISODIOS.json"
    con = read_json(path_con)
    aplicadas = []
    if modo != "AUTOCONCLUSIVO":
        for c in guion_compilado.get("consecuencias_permanentes", []):
            con.setdefault("estado_actual_colonia", {}).setdefault("consecuencias_confirmadas", []).append({
                "episodio_id": guion_compilado["episodio_id"],
                "descripcion": c,
            })
            aplicadas.append(c)
    con.setdefault("estado_actual_colonia", {})["episodios_registrados"] = (
        int(con.get("estado_actual_colonia", {}).get("episodios_registrados", 0)) + 1
    )
    con.setdefault("historial_episodios", []).append({
        "episodio_id": guion_compilado["episodio_id"],
        "titulo": guion_compilado["titulo"],
        "modo": modo,
        "consecuencias_aplicadas": aplicadas,
    })
    write_json(path_con, con)
    return {"ok": True, "episodio_id": guion_compilado["episodio_id"], "modo": modo, "consecuencias_aplicadas": aplicadas}
