# REPORTE DE VALIDACIÓN — EXPANSIÓN NARRATIVA Y CINEMATOGRÁFICA v3.0 ("EL BRIAN")

> **Fecha de cierre:** 29 de diciembre de 2026  
> **Workspace:** `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\`  
> **Respaldo recuperable pre-v3:** [_backups/v2.3_pre_expansion_v3/](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/_backups/v2.3_pre_expansion_v3) (`70` archivos + imagen de referencia `baseline_ref_pre_v3.png`)  
> **Estado global:** **APROBADO** — Todas las pruebas G, H, I y J fueron ejecutadas, medidas cuantitativamente e inspeccionadas visualmente cuadro por cuadro.

---

## 1. Resumen de Entregables de Validación

| Prueba | Archivo final | Resolución / FPS | Duración | Peso | Estado |
|---|---|---:|---:|---:|---|
| **G — 21 Estilos Narrativos** | [validacion_G_estilos_narrativos.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_G_estilos_narrativos.mp4) | `1080×1920` @ `30 fps` | `94.60 s` | `270.99 MB` | **APROBADA** (inspección visual completa) |
| **H — El Sueño del Brian (8 escenas)** | [validacion_H_sueno_brian.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_H_sueno_brian.mp4) | `1080×1920` @ `30 fps` | `63.40 s` | `31.54 MB` | **APROBADA** (8/8 escenas verificadas) |
| **I — Recursos de Comedia, HUD y Mente** | [validacion_I_recursos_comedia.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_I_recursos_comedia.mp4) | `1080×1920` @ `30 fps` | `44.93 s` | `30.72 MB` | **APROBADA** (8/8 viñetas verificadas) |
| **J — Restauración, LOD Real y Baseline** | [comparativa_realidad_sueno_pesadilla.png](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/comparativa_realidad_sueno_pesadilla.png) | `2700×960` (5 paneles) | — | `0.85 MB` | **APROBADA** (`MAE = 0.0149/255`) |

---

## 2. Prueba J — Reducción Geométrica Real (LOD) y Restauración Total

Mediciones tomadas sobre la malla **evaluada por el depsgraph de Blender 5.3.1** (`render_validacion_J_restauracion.py`) en la escena completa de `Colonia San Judas del Sur v3` + personajes (`ElBrian`, `ElKevin`):

| Modo visual | Triángulos totales | Triángulos personajes | Triángulos escenario | Reducción total | Reducción personajes | Resolución interna | Render/frame |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`REALIDAD`** (oficial) | `94,088` | `8,640` | `85,448` | `0.0%` | `0.0%` | `1080×1920` | `1.84 s` |
| **`SUENO_LEVE`** | `78,992` | `8,352` | `70,640` | **`-16.0%`** | `-3.3%` | `540×960` | `1.99 s` |
| **`SUENO_RETRO`** | `65,802` | `5,176` | `60,626` | **`-30.1%`** | **`-40.1%`** | `360×640` | `1.70 s` |
| **`SUENO_RETRO_EXTREMO`** | `59,720` | `3,888` | `55,832` | **`-36.5%`** | **`-55.0%`** | `270×480` | `1.53 s` |
| **`PESADILLA`** | `64,610` | `5,104` | `59,506` | **`-31.3%`** | **`-40.9%`** | `360×640` | `1.79 s` |

* **Objetos simplificados con modificadores no destructivos (`DECIMATE` + `EDGE_SPLIT` / plano):** `783` objetos.
* **Piezas críticas protegidas intactas en todo momento:** `52` piezas (ojos, pupilas, cejas, bocas Rhubarb, gorras con copa y visera, cabello 360°, orejas y anclajes de manos).
* **Escalado final:** vecinos más cercanos (`nearest-neighbor`) a `1080×1920` y framerate escalonado (`20` / `15` / `10 fps`) preservando exactamente la duración original a `30 fps`.

### Verificación de Restauración e Integridad (Prueba J)
| Verificación | Resultado | Evidencia |
|---|---|---|
| Conteo de objetos antes vs después | **PASS** | `4,144 == 4,144` |
| Triángulos evaluados antes vs después | **PASS** | `94,088 == 94,088` (`8,640` chars / `85,448` esc) |
| Profundidad final de pila `RealidadTemporal` | **PASS** | `stack_depth_final = 0` |
| Recuperación ante excepción simulada dentro de realidad anidada | **PASS** | `excepcion_simulada_recuperada = true` |
| Clones temporales residuales | **PASS** | `[]` (cero residuos) |
| Modificadores LOD residuales | **PASS** | `[]` (cero residuos) |
| Posición, escala, gorra y cabello de `ElBrian` | **PASS** | `loc_match=true`, `scale_match=true`, `cap_visible=true`, `head_issues=[]` |
| Integridad criptográfica de `universo_canon.json` | **PASS** | `canon_sha256_intacto = true` |
| Validador de guiones declarativos (`guion_declarativo.py`) | **PASS** | `ok=true`, `errores=[]`, `advertencias=[]` |
| Diferencia de píxeles **Baseline pre-v3 vs Post-v3** (`REALIDAD`) | **PASS** | **`MAE = 0.0149 / 255.0`** (`99.994%` idéntico) |

---

## 3. Inspección Visual y Errores Detectados y Corregidos

Ninguna prueba se dio por válida solo por código de salida `0`. Cada validación fue inspeccionada visualmente mediante fotogramas extraídos, detectando y corrigiendo los siguientes 8 defectos antes de cerrar v3.0:

1. **Bridge automático de Pillow para Blender 5.3.1:** El Python embebido de Blender 5.3.1 no incluye `PIL`. Se implementó un puente transparente vía subproceso hacia el entorno de ComfyUI (`hud_comedia.py` y `fx_narrativos.py`) y se removió un import sin usar en `transiciones_narrativas.py`.
2. **Cámara en casa sur (`AVS_-14`) en el primer borrador de Prueba J:** Detectado al inspeccionar `panel_REALIDAD.png`. Se reubicaron los personajes en la banqueta norte (`y = +4.65`, mirando hacia el sur `yaw = 0`) con cámara sobre la avenida abierta y `validar_camaras.py(strict=True)`.
3. **Unwrap de rigs en `aparecer_o_desaparecer_objeto`:** Se agregó soporte para recibir tanto `bpy.types.Object` como diccionarios de `rig_vivo.py` (`obj["root"]`).
4. **Clave de pivote de cabeza (`"head"` vs `"pHead"`):** Corregido en `fx_comedia.add_sombra_rostro` y `render_validacion_I_comedia.py`.
5. **Firma de `apply_listener_reaction`:** Corregido orden de argumentos `(rig, frame, loc, yaw, t, ...)` en los scripts de validación G e I.
6. **Línea horizontal dura de niebla en Prueba H (`y = 680`):** Detectada visualmente en `h_02`, `h_05` y `h_06`. Se reemplazó el `drawbox` de FFmpeg por un degradado vertical cuadrático suave generado en Pillow dentro de `hud_comedia.render_style_overlay_png()`, re-renderizando `H02..H06` y verificando el degradado continuo en `h_06_smooth.png`.
7. **Glifos faltantes en `arialbd.ttf` (`✓`, `✗`, `★`, `●`, `📞`) en Prueba I (`I02`, `I04`, `I08`):** Detectados como cuadros vacíos `[□]`. Reemplazados por polígonos vectoriales dibujados (estrella de 5 puntas, círculo sólido) y etiquetas ASCII limpias (`[OK]`, `[X]`, `MAMÁ (CELULAR)`).
8. **Obstrucción de fachada en `I04`, encuadre en `I05` y push-in en `14_telenovela`:** Detectados en inspección visual. Se reubicó `I04` en la avenida abierta (Mike y El Güero completamente visibles), se despejaron las etiquetas en la pantalla dividida de `I05`, y se centró el push-in dramático de `14_telenovela` sobre el rostro de Brian. Todas las tomas re-renderizadas fueron inspeccionadas nuevamente y aprobadas.

---

## 4. Compatibilidad Confirmada

* **Estilo oficial intacto:** `AgX - Punchy`, compositor `atardecer_cdmx`, estética low-poly/mid-poly facetada con bevel suave, proporciones caricaturescas, 24 personajes humanos con cabello 360°/gorras completas/mangas articuladas/jerseys por equipo/uniformes CDMX y 6 animales cuadrúpedos.
* **Scripts anteriores compatibles:** Ningún nombre de controlador de `rig_vivo.py` (`pEL`, `pER`, `pKL`, `pKR`, `head`, pupilas, cejas, Rhubarb) ni de `rig_animal.py` fue modificado destructivamente.
* **Canon intacto:** `universo_canon.json` verificado por SHA-256 sin alteraciones durante ni después de las pruebas.
* **Voces y música:** No se modificaron archivos de voz ni se añadió música en esta expansión, manteniendo la arquitectura lista para integrar voces definitivas CDMX.

---

## 5. Limitaciones Técnicas Restantes

1. **Sin dedos individuales articulados:** Los personajes mantienen manos tipo manopla low-poly (interacciones claras mediante `PROP_GRIPS`).
2. **Sin simulación física de tela ni cabello:** Ropa y cabello siguen siendo geometría rígida facetada compatible con el estilo oficial.
3. **Sin trazos Grease Pencil cuadro a cuadro hechos a mano:** `IMAGINACION_CUADERNO` se genera proceduralmente (Freestyle + sombreado crayola + papel cuadriculado/rayado + anotaciones vectoriales).
4. **Duración de `validacion_G_estilos_narrativos.mp4` (`270.99 MB`):** El bitrate promedio es alto (~24 Mbps) debido a que varios estilos incluyen ruido/grano/pixelación de alta frecuencia (VHS, CCTV, Cómic halftone, Retro) codificados a calidad alta; en episodios reales se puede ajustar `-crf 21` si se busca archivo ligero para subida directa a redes.
5. **Voces definitivas CDMX y música de fondo:** Pendientes de la siguiente etapa de producción.
