# REPORTE DE VALIDACIÓN — EXPANSIÓN INTEGRAL v4.0 ("EL BRIAN")

> **Fecha de cierre:** 29 de diciembre de 2026  
> **Workspace:** `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\`  
> **Respaldo recuperable pre-v4:** [_backups/v3.0_pre_expansion_v4/](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/_backups/v3.0_pre_expansion_v4) (`88` archivos)  
> **Estado global:** **APROBADO** — Todas las 11 fases y las 6 pruebas visuales (**K, L, M, N, O, P**) + 8 hojas de contacto + 2 comparativas fueron ejecutadas e inspeccionadas visualmente cuadro por cuadro.

---

## 1. Resumen de Entregables Visuales Validados (Pruebas K–P)

| Prueba | Entregable final | Resolución / FPS | Duración | Peso | Resultado |
|---|---|---:|---:|---:|---|
| **K — Pasarela 24 Outfits 360°** | [validacion_K_vestuario_360.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_K_vestuario_360.mp4) + 8 hojas en [catalogo_vestuario/](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/catalogo_vestuario) | `1920×1080` @ `30 fps` | `156.00 s` | `46.46 MB` | **APROBADA** (8/8 hojas de contacto y 24/24 outfits inspeccionados en 5 vistas) |
| **L — Personalidades ante una misma situación** | [validacion_L_personalidades.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_L_personalidades.mp4) | `1080×1920` @ `30 fps` | `29.40 s` | `5.62 MB` | **APROBADA** (balonazo, ventana rota y 8 reacciones por personalidad + aparición de Doña Rosaura) |
| **M — Sátira política (Inauguración del Bache)** | [validacion_M_inauguracion_bache.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_M_inauguracion_bache.mp4) | `1080×1920` @ `30 fps` | `26.03 s` | `4.45 MB` | **APROBADA** (templete MPT, corte de listón, bache con círculo de gis, encuesta 99.4%, auto cayendo, portada *El Chismoso del Sur*, remate Kevin a cámara + lona Segunda Etapa) |
| **N — 5 Chistes de Corte (Cutaways)** | [validacion_N_cutaways.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_N_cutaways.mp4) | `1080×1920` @ `30 fps` | `26.10 s` | `22.78 MB` | **APROBADA** (5 cutaways distintos con `varov_residuales = []` y regreso exacto a Av. Principal) |
| **O — Vida Autónoma del Barrio** | [validacion_O_barrio_vivo.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_O_barrio_vivo.mp4) | `1080×1920` @ `30 fps` | `21.37 s` | `8.34 MB` | **APROBADA** (4 horarios sin Brian ni Kevin: microbús/Doña Cubetas, perros/gato/obra abandonada, azotea/Oficial Ramírez y La Guadalupana al atardecer) |
| **P — 10 Nuevos Personajes Satíricos** | [validacion_P_nuevos_personajes.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_P_nuevos_personajes.mp4) + [comparativa_satiricos_10.png](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/comparativa_satiricos_10.png) + [comparativa_satiricos_vs_elenco.png](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/comparativa_satiricos_vs_elenco.png) | `1920×1080` @ `30 fps` | `70.00 s` | `14.78 MB` | **APROBADA** (coherencia estética y de escalas 100% verificada frente al elenco original) |

---

## 2. Errores Detectados en Inspección Visual y Corregidos Antes del Cierre

Ninguna prueba fue dada por buena por el código de salida del script. La inspección temprana y final de fotogramas permitió detectar y corregir estos **6 problemas reales**:

1. **Diadema flotante en `BrandonFitness` y panza tapando corbata en `LicTrujillo`/`OficialRamirez`:** Detectados en el primer preview rápido de `comparativa_satiricos_10.png` (7 s). Se modeló una diadema curva pegada a la cabeza con brazos laterales hasta los auriculares y se despejó el torso del saco/uniforme, regenerando las comparativas limpias.
2. **Clones con sufijo `.001` en `vestuario_v4.py` y capucha cuadrada en `bryan_03`:** Detectado en `preview_outfits_12.png`. Se normalizó `base_nm = nm.split(".")[0]` para ocultar gorras/accesorios base incluso en personajes duplicados y se ajustó el volumen de capucha y vestido base (`dr_bust/dr_hip`).
3. **Cejas desplazadas al torso en `ACTUACIONES_V4`:** Detectado en `chk_p07.png` (`Doña Cubetas`). `rig_vivo.py` interpreta `brow_lift` en **metros físicos** (`±0.035 m`), no en rango normalizado `±1.0`. Se recalibraron los 50 presets de `ACTUACIONES_V4` a metros reales y se añadió un límite físico de seguridad (`clamp [-0.042, +0.045] m`) directamente en `rig_vivo.py`.
4. **Props en el suelo en lugar de en la mano (`props_v4.attach_prop_v4`):** Detectado en `chk_p01.png` y `chk_p07.png`. Se pasó `tipo=prop_id` en vez de argumento posicional `slot`, logrando agarre firme inmediato en los 57 props (`carpeta`, `escoba`, `tijeras_gigantes`, `libreta`, `cinta_adhesiva`, etc.).
5. **Rótulo superior tapando cabezas altas en Pruebas K y P:** Detectado en `chk_p01.png` y `chk_p05.png`. Se movió el rótulo de estudio a la esquina inferior izquierda (`y=944..1048`) y se amplió ligeramente la distancia de cámara (`dist_full`), dejando todas las cabezas, gorras y accesorios 100% despejados.
6. **Firmas internas en `cutaways_comedia.py` y `cuarta_pared.py`:** Ajustadas a `ut.registrar_excepcion_narrativa`, `est.aplicar_estilo_narrativo`, `estn.postprocesar_clip_estilo` y `realidad.duplicar_personaje(..., alias_id=...)`, confirmando `varov_residuales=[]` al cierre de Prueba N.

---

## 3. Inventario Real de Producción Disponible (v4.0)

- **Personajes humanos riggeados:** `34` (`24` canon oficial + `10` satíricos validados en Prueba P) + generador paramétrico de incidentales (`17` roles sin clones).
- **Animales cuadrúpedos:** `6` (`rig_animal.py`).
- **Base de personalidades:** `34` perfiles × `48` campos (`PERSONALIDADES_PERSONAJES.json`) + grafo de `18` relaciones (`RELACIONES_PERSONAJES.json`) + `3` modos de continuidad (`CONTINUIDAD_EPISODIOS.json`).
- **Vestuario reversible:** `24` outfits modulares de referencia + `12` variantes cotidianas/universales (`36` en total, `CATALOGO_VESTUARIO.json`).
- **Escenarios:** `90` (`6` zonas de Colonia San Judas del Sur con 94 viviendas intactas + `10` interiores cutaway + `2` mundo interior + `72` escenarios modulares bajo demanda en `escenarios_v4.py`).
- **Transporte interactivo:** `20` vehículos mexicanos con interior, puerta abrible, luces, ruedas giratorias y asientos (`transporte_v4.py`).
- **Props con agarre calibrado:** `57` (`props_v4.py` + `rig_vivo.PROP_GRIPS`).
- **Actuaciones:** `133` (`19` base + `16` cine + `48` narrativas v3 + `50` irreverentes/sátira/humor físico v4).
- **Estilos narrativos / Cámaras / Transiciones / Gags / Ritmo:** `21` estilos visuales (+ LOD real), `40` cámaras especiales, `29` transiciones, `13` gags de fondo persistentes, `10` beats de ritmo cómico y `12` modos de entrega de voz con censura opcional de subtítulos.

---

## 4. Compatibilidad y Limitaciones Pendientes

- **Canon 100% intacto:** `universo_canon.json`, las 94 viviendas, los 24 modelos base, sus gorras completas, cabello 360°, mangas, jerseys por equipo y uniformes CDMX permanecen intactos.
- **Voces y música intactas:** No se modificó `voces_cast.json` ni los audios de referencia; `preparacion_voces_v4.py` deja lista la pista multi-hablante y censura no destructiva para cuando se graben las voces definitivas CDMX.
- **Limitaciones físicas mantenidas por diseño:** Manos manopla low-poly sin dedos individuales articulados y ropa/cabello rígidos facetados (sin simulación de tela/pelo) para conservar el estilo visual oficial.
