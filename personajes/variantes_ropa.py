"""
Sistema v2 de variantes TEMPORALES de vestimenta para cualquier personaje de "El Brian".
Preserva SIEMPRE el diseño base y permite restaurarlo instantáneamente con restaurar_ropa_base().

Variantes soportadas:
  - uniforme_escolar  : Secundaria Diurna CDMX (suéter verde botella cuello V manga larga + camisa blanca
                        + escudo SEP + pantalón/falda gris + zapatos negros; CONALEP auto en LaYuli).
  - uniforme_conalep  : CONALEP CDMX (verde petróleo con franja/cuello blanco + pantalón gris oscuro + zapatos negros).
  - jersey            : Jersey oficial Liga MX del equipo al que le va CADA personaje
                        (América, Pumas, Cruz Azul, Santos, Chivas, Toluca o Selección MX) con mangas a juego.
  - pijama            : Pijama manga larga + pantalón largo, SIN mochila/mariconera/bolsa/cadena/mandil/gorra.
  - invierno          : Chamarra/sudadera manga larga con cuello alto y cierre + pantalón largo.
  - deportivo         : Playera deportiva manga corta + shorts deportivos (sin bolsas/mandiles/cadenas).
  - fiesta            : Camisa elegante manga larga + pantalón largo oscuro + zapatos negros (sin gorra/mochila).
  - trabajo           : Camisa de trabajo manga remangada + pantalón largo resistente.
"""

import bpy
import ropa_y_mangas as rm

_BACKUP_STATE = {}

VARIANTES = {
    "uniforme_escolar": {"shirt": (0.06, 0.30, 0.14, 1.0), "pants": (0.32, 0.34, 0.37, 1.0), "shoe": (0.06, 0.06, 0.07, 1.0)},
    "uniforme_conalep": {"shirt": (0.03, 0.40, 0.35, 1.0), "pants": (0.22, 0.24, 0.27, 1.0), "shoe": (0.06, 0.06, 0.07, 1.0)},
    "deportivo":        {"shirt": (0.18, 0.62, 0.32, 1.0), "pants": (0.14, 0.15, 0.18, 1.0), "shoe": None},
    "pijama":           {"shirt": (0.44, 0.66, 0.88, 1.0), "pants": (0.34, 0.52, 0.76, 1.0), "shoe": (0.26, 0.38, 0.56, 1.0)},
    "invierno":         {"shirt": (0.56, 0.15, 0.18, 1.0), "pants": (0.20, 0.24, 0.32, 1.0), "shoe": None},
    "fiesta":           {"shirt": (0.94, 0.78, 0.18, 1.0), "pants": (0.13, 0.13, 0.16, 1.0), "shoe": (0.06, 0.06, 0.07, 1.0)},
    "jersey":           {"shirt": (0.96, 0.80, 0.14, 1.0), "pants": (0.07, 0.15, 0.38, 1.0), "shoe": None},
    "trabajo":          {"shirt": (0.26, 0.44, 0.66, 1.0), "pants": (0.24, 0.23, 0.21, 1.0), "shoe": None},
}

# Accesorios callejeros / de carga / de trabajo (comparados sobre el sufijo después de "{Nombre}_")
_ACCESSORY_EXACT = {"strap", "cbag", "bzip", "bp_body", "bp_pkt", "stl", "str", "pack", "ch", "apron", "apr_f", "apr_s", "cloth", "keys", "rag", "bag", "btl", "card"}
_SCHOOL_BACKPACK_EXACT = {"bp_body", "bp_pkt", "stl", "str", "pack"}

# Detalles de prenda base que se ocultan temporalmente al poner una variante completa encima
_BASE_CLOTH_PREFIXES = (
    "slvu", "slvf", "cuff", "pleg", "skirt", "strp_",
    "collar", "plack", "btn", "cardin", "cardl", "cardr",
    "jktin", "jktl", "jktr", "cv_", "swh_", "ccol", "scol", "scr", "ccr",
    "p_", "dr_skirt", "dr_waist",
)


def _descendants(root):
    res = []
    stack = [root]
    while stack:
        cur = stack.pop()
        for o in bpy.data.objects:
            if o.parent == cur:
                res.append(o)
                stack.append(o)
    return res


def _get_mat(name, col):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = 0.85
    return m


def _save_base_backup(root_obj):
    nm = root_obj.name
    cur = _BACKUP_STATE.get(nm)
    needs = (cur is None) or any(
        (mname not in bpy.data.materials)
        for st in cur.values() for mname in st.get("mats", [])
    )
    if not needs:
        return
    state = {}
    for o in _descendants(root_obj):
        if "_varov_" in o.name:
            continue
        mats = [m.name for m in o.data.materials if m is not None] if (o.type == "MESH" and o.data.materials) else []
        state[o.name] = {
            "mats": mats,
            "hv": bool(o.hide_viewport),
            "hr": bool(o.hide_render),
        }
    _BACKUP_STATE[nm] = state


def _hide_obj(o, hide=True):
    o.hide_viewport = hide
    o.hide_render = hide


def aplicar_variante_ropa(root_obj, variante="uniforme_escolar", sin_gorra: bool | None = None, equipo: str | None = None):
    """
    Aplica temporalmente una variante de vestimenta guardando respaldo completo del diseño base.
    - En `pijama`: oculta TODAS las mochilas, mariconeras, bolsas, cadenas, mandiles y gorras.
    - En `uniforme_escolar`: Secundaria Diurna CDMX (suéter verde + pantalón/falda gris + camisa blanca)
      o CONALEP automáticamente en preparatoria (`LaYuli`), sin gorra ni mariconera.
    - En `uniforme_conalep`: uniforme oficial CONALEP CDMX en cualquier personaje.
    - En `jersey`: genera el jersey oficial del equipo Liga MX del personaje (o el indicado en `equipo`).
    """
    if variante not in VARIANTES:
        try:
            import vestuario_v4 as v4
            if variante in v4.OUTFITS_24 or variante in v4.VARIANTES_COTIDIANAS_EXTRA:
                return v4.aplicar_outfit(root_obj, variante)
        except Exception:
            pass
        raise ValueError(f"Variante desconocida: {variante}. Opciones: {list(VARIANTES)}")

    nm = root_obj.name
    _save_base_backup(root_obj)
    # Limpiar primero cualquier variante previa para no acumular overlays ni ocultamientos cruzados
    restaurar_ropa_base(root_obj)
    _save_base_backup(root_obj)

    v = VARIANTES[variante]
    # Paleta de pijama ligeramente variada por personaje para escenas familiares naturales
    pij_palettes = {
        "Ximena":   ((0.88, 0.56, 0.74, 1.0), (0.78, 0.44, 0.64, 1.0)),
        "LaChayo":  ((0.68, 0.50, 0.82, 1.0), (0.56, 0.40, 0.70, 1.0)),
        "ElKevin":  ((0.46, 0.76, 0.62, 1.0), (0.34, 0.62, 0.50, 1.0)),
        "ElMike":   ((0.28, 0.42, 0.68, 1.0), (0.20, 0.30, 0.52, 1.0)),
        "ElGuero":  ((0.48, 0.70, 0.52, 1.0), (0.36, 0.56, 0.40, 1.0)),
    }
    if variante == "pijama" and nm in pij_palettes:
        sh_c, pa_c = pij_palettes[nm]
        m_sh = _get_mat(f"VAR_pijama_{nm}_sh", sh_c)
        m_pa = _get_mat(f"VAR_pijama_{nm}_pa", pa_c)
    else:
        m_sh = _get_mat(f"VAR_{variante}_sh", v["shirt"])
        m_pa = _get_mat(f"VAR_{variante}_pa", v["pants"])
    m_sho = _get_mat(f"VAR_{variante}_sho", v["shoe"]) if v.get("shoe") else None

    # Construir geometría específica de la variante (mangas, perneras, escudos, cuellos)
    if variante in ("uniforme_escolar", "uniforme_conalep"):
        tipo_u = "conalep" if (variante == "uniforme_conalep" or nm == "LaYuli") else "secundaria_diurna"
        m_sh, m_pa = rm.build_cdmx_uniform_overlay(root_obj, tipo=tipo_u)
    elif variante == "jersey":
        m_sh, m_pa = rm.build_team_jersey_overlay(root_obj, equipo=equipo)
    elif variante == "pijama":
        rm.build_pijama_overlay(root_obj, m_sh, m_pa)
    elif variante == "invierno":
        rm.build_invierno_overlay(root_obj, m_sh, m_pa)
    elif variante == "deportivo":
        rm.add_variant_sleeves(root_obj, "short", m_sh, mat_cuff=_get_mat("VAR_Dep_Cuf", (0.94, 0.94, 0.92, 1.0)))
    elif variante == "fiesta":
        m_col = _get_mat("VAR_Fie_Col", (0.95, 0.95, 0.93, 1.0))
        rm.add_variant_sleeves(root_obj, "long", m_sh, mat_cuff=m_col)
        rm.add_variant_long_pants(root_obj, m_pa)
    elif variante == "trabajo":
        rm.add_variant_sleeves(root_obj, "short", m_sh)
        rm.add_variant_long_pants(root_obj, m_pa)

    # Ocultar accesorios incompatibles y detalles base reemplazados por el overlay, y recolorar torso/pantalón/zapatos
    pref_nm = f"{nm}_"
    for o in _descendants(root_obj):
        if "_varov_" in o.name:
            continue
        part = o.name[len(pref_nm):].lower() if o.name.startswith(pref_nm) else o.name.lower()

        # 1. Ocultar accesorios según la variante
        if variante == "pijama":
            # En pijama: NINGUNA mochila, mariconera, bolsa, cadena, mandil, trapo ni llavero!
            if part in _ACCESSORY_EXACT:
                _hide_obj(o, True)
                continue
        elif variante in ("uniforme_escolar", "uniforme_conalep"):
            # En escuela: ocultar mariconera, cadenas, mandiles, trapos; mantener mochila escolar si tiene
            if (part in _ACCESSORY_EXACT) and (part not in _SCHOOL_BACKPACK_EXACT):
                _hide_obj(o, True)
                continue
        elif variante in ("jersey", "deportivo", "fiesta"):
            if part in _ACCESSORY_EXACT:
                _hide_obj(o, True)
                continue

        # 2. Ocultar detalles de ropa base que serían encimados por el overlay (mangas/perneras/rayas base)
        if part.startswith(_BASE_CLOTH_PREFIXES):
            _hide_obj(o, True)
            continue

        if o.type != "MESH" or not o.data.materials:
            continue

        # 3. Recolorar piezas principales de torso, pantalón, brazos homeless y zapatos escolares/pijama
        if part in ("tor", "torso", "shirt", "belly", "bl", "dr_bustl", "dr_bustr", "dr_hipl", "dr_hipr") or part.startswith("sh_"):
            o.data.materials[0] = m_sh
        elif (part.startswith("uarm") or part.startswith("farm")) and (bpy.data.objects.get(f"{nm}_belt") is not None):
            o.data.materials[0] = m_sh
        elif part.startswith(("pt_", "pant_")) or part in ("hip", "hip_w"):
            o.data.materials[0] = m_pa
        elif m_sho is not None and part.startswith(("shoe_", "sho_")):
            o.data.materials[0] = m_sho

    # Compatibilidad automática con gorras/sombreros y cabello completo debajo
    try:
        import cabeza_accesorios as cab
        if cab.has_headwear(root_obj):
            if sin_gorra is None:
                hide_hw = variante in ("pijama", "fiesta", "uniforme_escolar", "uniforme_conalep")
            else:
                hide_hw = bool(sin_gorra)
            cab.set_headwear_visible(root_obj, visible=not hide_hw)
    except Exception:
        pass


def restaurar_ropa_base(root_obj):
    """Elimina overlays temporales y restaura 100% la vestimenta, accesorios y gorra originales."""
    rm.clear_variant_overlays(root_obj)
    nm = root_obj.name
    saved = _BACKUP_STATE.get(nm)
    if saved:
        for o in _descendants(root_obj):
            st = saved.get(o.name)
            if not st:
                continue
            o.hide_viewport = st["hv"]
            o.hide_render = st["hr"]
            if o.type == "MESH" and st["mats"]:
                o.data.materials.clear()
                for mname in st["mats"]:
                    mat = bpy.data.materials.get(mname)
                    if mat is not None:
                        o.data.materials.append(mat)
    try:
        import cabeza_accesorios as cab
        if cab.has_headwear(root_obj):
            cab.set_headwear_visible(root_obj, visible=True)
    except Exception:
        pass
