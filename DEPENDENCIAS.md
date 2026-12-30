# TRANSFERENCIA TÉCNICA Y MAPA DE DEPENDENCIAS — MOTOR UNIVERSAL EL BRIAN V5.0

Este documento acompaña al archivo **`DEPENDENCIAS_MOTOR_V5.zip`** para auditoría técnica externa del motor universal JSON-a-Video **V5.0** de la serie *El Brian* (`fabrica-videos/`).

- **Código fuente intacto:** Ningún archivo de código fue modificado ni se ejecutaron nuevos renderizados para generar este paquete.
- **Estructura de carpetas preservada:** Todas las rutas dentro del ZIP reproducen exactamente la jerarquía original del proyecto (`producir_episodio.py`, `motor_v5/`, `personajes/` y JSON de datos en raíz).
- **Auditoría de seguridad y exclusiones:** Escaneo automático de secretos sobre los 65 módulos Python = **`0` hallazgos**. Excluidos estrictamente `.blend`, videos, renders, texturas/imágenes, entornos virtuales, cachés (`__pycache__`, `producciones/`), grabaciones/modelos/scripts de voz y credenciales.

---

## 1. Localización Exacta de Archivos Solicitados

| Archivo | Ruta activa en el proyecto | Copias históricas de respaldo (excluidas del ZIP) | Relación con el Motor V5.0 |
|---|---|---|---|
| **`guion_declarativo.py`** | `personajes/guion_declarativo.py` | `_backups/pre_v5_20261229/personajes/guion_declarativo.py`, `_backups/v3.0_pre_expansion_v4/personajes/guion_declarativo.py` | Validador declarativo de la etapa v3.0/v4.0. En V5.0 fue sucedido por `motor_v5/compilador_guion.py` (retrocompatible con los guiones v4, sin requerir `bpy` y con validación estricta de esquema, intervalos y conflictos). Se incluye en el ZIP para trazabilidad completa de la auditoría. |
| **`produccion_larga.py`** | `personajes/produccion_larga.py` | `_backups/pre_v5_20261229/personajes/produccion_larga.py`, `_backups/v2.3_pre_expansion_v3/personajes/produccion_larga.py`, `_backups/v3.0_pre_expansion_v4/personajes/produccion_larga.py` | **Dependencia activa directa** de `motor_v5/ejecutor_render.py` (limpieza de huérfanos de Blender `cleanup_blender_orphans()` y base histórica de render reanudable por toma). |

---

## 2. Arquitectura y Flujo de Ejecución del Motor V5.0

```text
producir_episodio.py (CLI)
  └─► motor_v5/director_automatico.py (Orquestador sin lógica por episodio)
        ├─► motor_v5/entorno.py               (Detección portable de Blender, FFmpeg, ffprobe, PIL)
        ├─► motor_v5/registro_recursos.py     (Inventario AST puro de 36 módulos en personajes/)
        ├─► motor_v5/compilador_guion.py      (Validación v4/v5 + JSON Schema Draft 2020-12)
        ├─► motor_v5/planificador_timeline.py (Frames exactos [a,b), transiciones con handles, timeline_dialogos.json)
        ├─► motor_v5/gestor_continuidad.py    (Entrada/salida por toma, herencia props/ropa, pila temporal)
        ├─► motor_v5/gestor_cache.py          (Carpetas por episodio, hashes SHA-256 e integridad PNG/MP4)
        ├─► [Subproceso Blender --background] motor_v5/ejecutor_render.py
        │     ├─► motor_v5/constructor_escenas.py       ──► colonia_cdmx_v3, interiores_modulares, escenarios_v4, estudio_showcase, variantes_ropa, props_v4, transporte_v4, ambiente_modular, lookdev_mx, compositor_mx, gags_fondo, satira_grafica, generador_incidentales, mundo_interior, escena_produccion
        │     ├─► motor_v5/posicionamiento_automatico.py
        │     ├─► motor_v5/director_actuacion.py        ──► rig_vivo, rig_animal, biblioteca_actuacion, personalidades, estilos_narrativos, cuarta_pared, transporte_v4, escena_produccion
        │     ├─► motor_v5/director_fotografia.py       ──► camaras_preset, camaras_especiales, validar_camaras, escena_produccion, estudio_showcase
        │     ├─► motor_v5/ejecutor_efectos.py (fase 3D)──► fx_comedia, estilos_narrativos, cuarta_pared
        │     └─► personajes/produccion_larga.py        ──► limpieza de memoria/huérfanos Blender
        ├─► motor_v5/ejecutor_efectos.py (fase 2D post) ──► hud_comedia, satira_grafica, fx_narrativos (FFmpeg + PIL)
        ├─► motor_v5/ensamblador_episodio.py            ──► FFmpeg (transiciones contenidas, -an / 0 audio)
        ├─► motor_v5/control_calidad_visual.py          ──► ffprobe + Pillow (señal y hoja de contacto)
        └─► motor_v5/reporte_produccion.py              ──► Reporte consolidado JSON
```

---

## 3. Función de Cada Módulo Python Local Incluido (65 scripts)

### 3.1. Entrada CLI (1 archivo en raíz)

| Módulo | Función principal | Dependencias directas |
|---|---|---|
| `producir_episodio.py` | Interfaz de línea de comandos universal (`--validate-only`, `--storyboard`, `--animatic`, `--preview`, `--final`, `--resume`, `--shot`, `--from-shot`, `--assemble-only`, `--audio-durations`, `--clean-temp`, `--confirm-canon`). | `motor_v5/director_automatico.py` |

### 3.2. Núcleo del Motor V5 (`motor_v5/`, 18 archivos)

| Módulo | Función principal | Dependencias locales directas | Externas |
|---|---|---|---|
| `motor_v5/__init__.py` | Metadatos y versión (`5.0.0`) del paquete `motor_v5`. | — | stdlib |
| `motor_v5/entorno.py` | Detección portable de rutas relativas y binarios (`blender`, `ffmpeg`, `ffprobe`, Python con `PIL`), utilidades JSON/SHA-256 y huella digital del motor (`engine_fingerprint()`). | Inspecciona hashes de 16 módulos clave de `motor_v5/` y `personajes/` | `PIL` (opcional en sonda), binarios `blender`/`ffmpeg`/`ffprobe` |
| `motor_v5/registro_recursos.py` | Registro central introspectivo mediante `ast` (funciona sin `bpy`). Cataloga personajes, animales, incidentales, escenarios, vestuarios, props, cámaras, actuaciones, estilos, transiciones, FX, gags, vehículos, horarios, climas y anclajes, distinguiendo recursos ejecutables vs. lógicos. | `motor_v5/entorno.py`; lee por AST 36 módulos de `personajes/` + `PERSONALIDADES_PERSONAJES.json` | stdlib (`ast`) |
| `motor_v5/compilador_guion.py` | Compilador declarativo estricto retrocompatible con v4.0 y v5.0. Bloquea código arbitrario, valida recursos, compatibilidad de vestuario por personaje, intervalos de acciones, colisiones de mano y pila de realidades temporales; exporta `ESQUEMA_GUION_V5.json`. | `motor_v5/entorno.py`, `motor_v5/registro_recursos.py` | stdlib |
| `motor_v5/planificador_timeline.py` | Calcula línea temporal maestra en frames enteros `[inicio, fin)` sin deriva de redondeo, deduplica transiciones consecutivas con handles de duración exacta, genera `timeline.json` y `timeline_dialogos.json` (preparado para audio y fonemas Rhubarb externos). | `motor_v5/entorno.py`, `motor_v5/registro_recursos.py` | stdlib |
| `motor_v5/gestor_continuidad.py` | Calcula estado determinista de entrada/salida por toma (`continuidad/`), herencia automática de vestuario y props (con reemplazo de slot en mano), pila anidada de realidades temporales con rollback completo y compuerta explícita `--confirm-canon`. | `motor_v5/entorno.py`, `motor_v5/registro_recursos.py`, `CONTINUIDAD_EPISODIOS.json` | stdlib |
| `motor_v5/posicionamiento_automatico.py` | Traduce anclajes semánticos (`banqueta_norte_centro`, `detras_mostrador`, `cliente_mostrador_1`, `atril`, `detras_personaje`, etc.) a coordenadas 3D calibradas por escenario, garantizando separación mínima y orientación natural (`yaw`). | — | stdlib |
| `motor_v5/constructor_escenas.py` | Construye en Blender la escena aislada de cada toma cargando solo el escenario, elenco, incidentales, animales, vestuario, props, vehículos, gags y lonas 3D requeridos; aplica LookDev, compositor `atardecer_cdmx`, iluminación facial y chequeo de mobiliario. | `motor_v5/entorno.py`, `motor_v5/posicionamiento_automatico.py`, `motor_v5/registro_recursos.py` + 16 módulos de `personajes/` | `bpy`, `mathutils` |
| `motor_v5/director_actuacion.py` | Motor de actuación determinista en 6 capas: 1) reposo orgánico calibrado por personalidad; 2) locomoción con contacto suelo y puertas / física de sueños; 3) actuaciones explícitas + reacciones automáticas de oyentes; 4) agarre y transferencias de props; 5) miradas 3D y giro automático de cuarta pared; 6) parpadeos e interfaz de fonemas Rhubarb (reposo `"X"` sin fonemas). | `motor_v5/entorno.py`, `motor_v5/posicionamiento_automatico.py`, `motor_v5/registro_recursos.py` + 8 módulos de `personajes/` | `bpy` |
| `motor_v5/director_fotografia.py` | Resuelve `camara: "AUTO"` y 57 presets (`camaras_preset` + `camaras_especiales`), respeta regla de 180°, valida múltiples frames con `validar_camaras.py` y ejecuta recuperación automática en 7 pasos sensible al tipo de fallo (encuadre o anti-oclusión). | `motor_v5/entorno.py`, `motor_v5/registro_recursos.py` + 5 módulos de `personajes/` | `bpy`, `mathutils` |
| `motor_v5/ejecutor_efectos.py` | Ejecuta efectos 3D en Blender (`fx_comedia`, `estilos_narrativos` con LOD real, `cuarta_pared`) y postproceso 2D sobre MP4 vía Pillow/FFmpeg (`hud_comedia`, `satira_grafica`, `fx_narrativos`) manteniendo `-an` y cero etiquetas de diagnóstico. | `motor_v5/entorno.py`, `motor_v5/registro_recursos.py` + 6 módulos de `personajes/` | `bpy` (fase 3D), `PIL`/`ffmpeg` (fase 2D) |
| `motor_v5/gestor_cache.py` | Gestiona carpetas `producciones/<ep_id>/`, calcula hashes SHA-256 por toma (toma + handles + continuidad + modo + huella motor) y verifica integridad real de PNG (`IEND` + Pillow) y MP4 (`ffprobe`) antes de reutilizar caché. | `motor_v5/entorno.py` | `PIL`, `ffprobe` |
| `motor_v5/ejecutor_render.py` | Worker ejecutado por `blender --background` para una toma: construye, anima, valida cámara, aplica FX 3D, renderiza (storyboard 3 PNGs / animatic paso 6 / preview-final animación nativa reanudable), mide memoria RSS del proceso y codifica MP4 sin audio. | `motor_v5/constructor_escenas.py`, `motor_v5/director_actuacion.py`, `motor_v5/director_fotografia.py`, `motor_v5/ejecutor_efectos.py`, `motor_v5/entorno.py`, **`personajes/produccion_larga.py`** | `bpy`, `ffmpeg`, `ctypes` (Windows RSS) |
| `motor_v5/ensamblador_episodio.py` | Ensambla los clips individuales de tomas con FFmpeg aplicando transiciones deduplicadas (`xfade`, `eyelids_close_open`, `flash_cut`, `tv_static`, `cut`) sin alterar la duración nominal total y garantizando `-an` (`0` pistas de audio). | `motor_v5/entorno.py` | `ffmpeg`, `ffprobe` |
| `motor_v5/control_calidad_visual.py` | Auditoría automática post-render con `ffprobe` (resolución, FPS, frames exactos, `streams_audio == 0`), análisis de señal Pillow (frames negros, planos o congelados) y generación de hoja de contacto PNG etiquetada; marca revisión humana como `PENDIENTE`. | `motor_v5/entorno.py` | `PIL`, `ffmpeg`, `ffprobe` |
| `motor_v5/reporte_produccion.py` | Consolida el reporte JSON final del episodio con métricas de tiempo, memoria pico RSS, hits/misses de caché, historial de cámaras, continuidad, recursos cargados y control de calidad. | `motor_v5/entorno.py` | stdlib |
| `motor_v5/director_automatico.py` | Orquestador universal que encadena compilación, timeline, continuidad, caché, subprocesos Blender por toma, postproceso, ensamblaje, QC y reporte sin ninguna condición por nombre de episodio. | Los 10 módulos anteriores + lanza `motor_v5/ejecutor_render.py` vía subproceso Blender | `blender` (subproceso) |
| `motor_v5/pruebas_s_errores_recuperacion.py` | Suite automatizada de 16 pruebas de validación estricta, cámara obstruida en Blender real, interrupción/reanudación, detección/reparación de PNG corrupto e invalidación selectiva de caché (**Prueba S**). | `motor_v5/compilador_guion.py`, `motor_v5/director_automatico.py`, `motor_v5/entorno.py`, `motor_v5/gestor_cache.py` | `blender` (casos 08 y 12–16) |

---

### 3.3. Módulos Locales en `personajes/` (46 archivos)

#### A. Personajes, Animales, Incidentales, Cabello, Vestuario y Props (14 archivos)
| Módulo | Función principal | Externas |
|---|---|---|
| `personajes/estudio_showcase.py` | Constructor unificado `build_character()` de los 34 humanos + 6 animales (despacha a todos los builders y aplica cabello/ropa/rigs) y estudio neutro. | `bpy`, `bmesh`, `mathutils` |
| `personajes/build_lineup.py` | Builders base de los 8 personajes originales (`ElBrian`, `ElKevin`, `ElMike`, `LaValeria`, `Mama`, `DonTono`, `DonaLety`, `ElGuero`). | `bpy`, `mathutils` |
| `personajes/build_nuevos_5.py` | Builders de 5 personajes adicionales (`LaChayo`, `Ximena`, `ElSanti`, `LaYuli`, `TioBeto`) + 2 mascotas (`Tyson_Pitbull`, `Princesa_Chihuahua`). | `bpy`, `mathutils` |
| `personajes/build_nuevos_7_canon.py` | Builders de los 7 personajes del canon expandido (`DonRicardo`, `TioRafa`, `SenoraPatricia`, `MaestraVero`, `DonaMeche`, `AbueLupita`, `DonChepe`). | `bpy`, `bmesh` |
| `personajes/build_homeless_barrio.py` | Builders de los 4 personajes del Callejón del Aguacate (`DonBeto`, `ElFlaco`, `ElChuy`, `ElGuicho`). | `bpy`, `mathutils` |
| `personajes/build_satiricos_10.py` | Builders de los 10 personajes satíricos v4.0 (`LicTrujillo`, `ElMaster`, `DonaConchita`, `OficialRamirez`, `BrandonFitness`, `DonEustaquio`, `DonaCubetas`, `ElLicenciado`, `ElRegio`, `ElNomadaDigital`). | `bpy`, `bmesh` |
| `personajes/build_perros_y_gatos.py` | Builders de fauna doméstica/comunitaria (`ElMicho`, `LaManchitas`, `ElSolovino`, `ElPrieto`). | `bpy`, `mathutils` |
| `personajes/build_extras_bichos.py` | Builders de extras/fauna de fondo (aves/palomas, insectos/bichos). | `bpy`, `mathutils` |
| `personajes/generador_incidentales.py` | Generador paramétrico sin clones de 17 roles incidentales (`Inc_reportero_1`, vecinos, policías, estudiantes, etc.). | `bpy` |
| `personajes/cabeza_accesorios.py` | Geometría 360° de cabello, gorras completas (copa+visera), gorros, sombreros y lentes desmontables vinculados a la cabeza. | `bpy`, `bmesh`, `mathutils` |
| `personajes/ropa_y_mangas.py` | Mangas articuladas, prendas variadas, jerseys oficiales Liga MX por personaje y uniformes Secundaria Diurna CDMX / CONALEP. | `bpy`, `bmesh` |
| `personajes/variantes_ropa.py` | Sistema v2 reversible de 12 variantes universales de vestimenta (`pijama`, `uniforme_escolar`, `jersey`, etc.) y `restaurar_ropa_base()`. | `bpy` |
| `personajes/vestuario_v4.py` | 24 outfits modulares v4.0 de personajes principales con estampados procedurales 100% reversibles. | `bpy`, `bmesh` |
| `personajes/props_v4.py` | Catálogo de 57 props low-poly/mid-poly con anclajes y poses de agarre calibradas para manos tipo manopla (`PROP_GRIPS`). | `bpy`, `bmesh` |

#### B. Rigging, Actuación y Personalidades (4 archivos)
| Módulo | Función principal | Externas |
|---|---|---|
| `personajes/rig_vivo.py` | Rig vivo universal v2.1 para humanos: codos (`pEL`/`pER`), rodillas (`pKL`/`pKR`), sentado 90°, pupilas móviles 3D (`look_target`), cejas, parpadeo, suelo (`ground_z_at`), anclajes de props y bocas 2D (`A`–`H`/`X`). | `bpy`, `bmesh`, `mathutils` |
| `personajes/rig_animal.py` | Rig cuadrúpedo universal para los 6 animales (caminata diagonal, cabeza, cola, sentarse, olfatear, acostarse). | `bpy` |
| `personajes/biblioteca_actuacion.py` | Biblioteca de actuaciones cinematográficas (`133+` acciones v2–v4), perfiles de actuación, transiciones suaves y reacciones de oyente. | stdlib (+ `rig_vivo`, `personalidades`) |
| `personajes/personalidades.py` | Motor de consulta sobre `PERSONALIDADES_PERSONAJES.json` (34×48 campos), `RELACIONES_PERSONAJES.json` y `CONTINUIDAD_EPISODIOS.json` para modular velocidad, postura y reacciones. | stdlib |

#### C. Escenarios, Colonia CDMX, Interiores, Transporte, Ambiente y LookDev (11 archivos)
| Módulo | Función principal | Externas |
|---|---|---|
| `personajes/colonia_cdmx_v3.py` | Stage maestro 360° de *Colonia San Judas del Sur* (`260×210 m`, 94 viviendas, calles con baches irregulares, placita triangular, Callejón del Aguacate, Cablebús). | `bpy`, `bmesh`, `mathutils` |
| `personajes/build_ambiente_cdmx.py` | Assets ambientales urbanos (cables, aves en cables, vegetación, mobiliario callejero). | `bpy`, `bmesh`, `mathutils` |
| `personajes/build_mexicanidad_extra.py` | 24 assets detallados de mexicanidad CDMX (cubetas huecas de apartado, puestos, topes, tinacos, tambos, rótulos). | `bpy`, `bmesh`, `mathutils` |
| `personajes/build_trafico_cdmx.py` | Catálogo de 20 vehículos estáticos/tráfico mexicano (Chevy, Vocho, Pointer, Versa, motos, etc.). | `bpy`, `bmesh`, `mathutils` |
| `personajes/interiores_modulares.py` | 10 interiores cutaway optimizados para 9:16 (La Guadalupana, Tortillería, Casa de Brian, Salón de clases, Habitación, Taller, etc.). | `bpy`, `bmesh` |
| `personajes/escenarios_v4.py` | 72 escenarios modulares bajo demanda (`load_escenario`/`unload_escenario`: 33 con geometría específica + 39 plantilla habitación), ocultamiento automático de props callejeros en conflicto. | `bpy`, `bmesh` |
| `personajes/mundo_interior.py` | Escenarios mentales (`mente_sala_control`, `mente_vacia`) y copias mentales para secuencias psicológicas/oníricas. | `bpy`, `bmesh` |
| `personajes/transporte_v4.py` | 20 vehículos interactivos con apertura de puertas, luces, rotación de ruedas y anclaje de pasajeros. | `bpy`, `bmesh` |
| `personajes/ambiente_modular.py` | Iluminación y atmósfera por horario (`manana`, `mediodia`, `tarde`, `atardecer`, `noche`) y clima/temporada (`lluvia`, `nublado`, `dia_de_muertos`, `navidad`, `primavera_jacarandas`, `papel_picado`). | `bpy`, `bmesh` |
| `personajes/lookdev_mx.py` | Configuración oficial de render EEVEE Next + `AgX - Punchy`, materiales estilizados y luces cálidas CDMX. | `bpy` |
| `personajes/compositor_mx.py` | Compositor nativo Blender 5.3.1 `atardecer_cdmx` (Bloom sutil, balance de color cálido y viñeta ligera). | `bpy` |

#### D. Dirección Escénica, Cámaras y Validación Preventiva (4 archivos)
| Módulo | Función principal | Externas |
|---|---|---|
| `personajes/escena_produccion.py` | Luces cinematográficas discretas de personajes (`setup_char_lighting`/`aim_char_lighting`), auditoría de materiales/grafitis y validación de colisión personajes-mobiliario. | `bpy`, `mathutils` |
| `personajes/camaras_preset.py` | 10 presets base + 7 variantes de encuadre vertical 9:16 con distancias y lentes 22–42 mm. | `bpy`, `mathutils` |
| `personajes/camaras_especiales.py` | 40 cámaras cinematográficas especiales v3.0 (barridos, dolly, contrapicados, cuarta pared, POV, seguridad, etc.). | `bpy`, `mathutils` |
| `personajes/validar_camaras.py` | Validador preventivo multi-frame en Blender: detecta `CAMERA_INSIDE_SOLID`, `SUBJECT_LINE_OF_SIGHT_BLOCKED`, `CLOSE_TEXTURE_PLANE`, `SUBJECT_OUT_OF_FRAME` y `SUBJECT_HEAD_CLIPPED`. | `bpy`, `bpy_extras`, `mathutils` |

#### E. Narrativa, Estilos, Efectos, Sátira, Continuidad y Pipeline Base (13 archivos)
| Módulo | Función principal | Externas |
|---|---|---|
| `personajes/estilos_narrativos.py` | 21 estilos narrativos (`REALIDAD`, 3 `SUENO_*` con LOD geométrico real, `PESADILLA`, 4 `RECUERDO_*`, `IMAGINACION_CUADERNO`, `FANTASIA_EPICA`, `NOTICIERO`, `TELENOVELA`, etc.) + acciones de física de sueños. | `bpy`, `bmesh`, `mathutils`, `ffmpeg` |
| `personajes/universos_temporales.py` | Context manager `RealidadTemporal` con pila anidada de snapshots y rollback seguro para sueños, recuerdos y cutaways. | `bpy`, `mathutils` |
| `personajes/fx_comedia.py` | 17 efectos cómicos 3D (`gota_sudor`, `signo_exclamacion`, `triple_interrogacion`, `nube_polvo`, etc.). | `bpy`, `bmesh` |
| `personajes/fx_narrativos.py` | Efectos temporales y de montaje 2D (`congelamiento`, cámara lenta/rápida, rebobinado, repetición, pantalla dividida). | `PIL`, `ffmpeg` |
| `personajes/hud_comedia.py` | Overlays 2D cómicos con Pillow (16 estadísticas con negativos/`>100%`, misiones, logros, inventario, celular, noticiero, CCTV, VHS). | `PIL`, `ffmpeg` |
| `personajes/satira_grafica.py` | Generación dinámica 2D/3D de sátira mexicana (lonas 3D de obras con partidos ficticios MPT/PBC/PFA, periódicos, gráficas manipuladas, redes, boletas). | `PIL`, `bpy`, `bmesh` |
| `personajes/cuarta_pared.py` | Recursos meta-cómicos (modo wireframe temporal, revelar estudio vacío, encuentro low-poly, señalar UI). | `bpy`, `bmesh`, `mathutils` |
| `personajes/gags_fondo.py` | Registro de 13 gags persistentes de fondo (4 con builder 3D ejecutable, 9 registrados como estado lógico). | `bpy`, `bmesh` |
| `personajes/ritmo_comico.py` | Catálogo de 10 beats de timing cómico (`silencio_post_remate`, `sostener_ultimo_frame`, `corte_seco_post_palabra`, etc.). | `ffmpeg` (opcional) |
| `personajes/transiciones_narrativas.py` | Catálogo de 29 transiciones narrativas y utilidades FFmpeg (`xfade`, flash, estática TV, párpados). | `ffmpeg`, `ffprobe` |
| `personajes/produccion_larga.py` | **Solicitado explícitamente.** Pipeline modular base y reanudable (`cleanup_blender_orphans`, ensamblado y gestión de memoria reutilizada por `motor_v5/ejecutor_render.py`). | `bpy`, `ffmpeg` |
| `personajes/guion_declarativo.py` | **Solicitado explícitamente (referencia v3/v4).** Predecesor directo de `motor_v5/compilador_guion.py`; valida guiones declarativos JSON importando los catálogos de `personajes/`. | stdlib |
| `personajes/cutaways_comedia.py` | **Referencia v4 complementaria.** Context manager `CutawayComedia` sobre `universos_temporales.py` y `escenarios_v4.py`. | stdlib |

---

## 4. Archivos JSON de Datos Leídos en Tiempo de Ejecución (6 archivos incluidos)

Para que la auditoría pueda inspeccionar los datos que consumen `registro_recursos.py`, `gestor_continuidad.py`, `personalidades.py`, `ropa_y_mangas.py`, `vestuario_v4.py` y `colonia_cdmx_v3.py` (e incluso ejecutar `--validate-only` sin Blender), se incluyen los 6 JSON ligeros (`223.5 KB` totales, sin voces ni credenciales):

- `universo_canon.json` (`62.2 KB`) — Canon oficial de 94 viviendas, 24+10 personajes, 6 animales y reglas visuales.
- `PERSONALIDADES_PERSONAJES.json` (`125.2 KB`) — Perfiles de 34 personajes × 48 atributos cuantificables.
- `RELACIONES_PERSONAJES.json` (`6.5 KB`) — Grafo de parentescos, amistades y rivalidades.
- `CONTINUIDAD_EPISODIOS.json` (`1.0 KB`) — Estado oficial persistente (solo editable mediante `--confirm-canon`).
- `CATALOGO_VESTUARIO.json` (`18.0 KB`) — Definiciones de outfits y compatibilidad por personaje.
- `personajes/mapa_colonia_cdmx_v3.json` (`10.6 KB`) — Coordenadas de calles, casas, callejón e hitos de Colonia San Judas del Sur.

---

## 5. Resumen Consolidado de Dependencias Externas

| Categoría | Dependencia | Versión / Notas de uso | Módulos que la utilizan |
|---|---|---|---|
| **Intérprete** | Python | `3.11+` (stdlib únicamente para compilación, timeline, continuidad y reporte) | Todos los módulos |
| **Motor 3D** | **Blender (`bpy`, `bmesh`, `mathutils`, `bpy_extras`)** | Probado en **Blender 5.3.1** (EEVEE Next + `AgX - Punchy`), invocado en modo headless (`blender --background --python motor_v5/ejecutor_render.py -- --job ...`). Detectado automáticamente o vía `EL_BRIAN_BLENDER` / `--blender`. | `motor_v5/ejecutor_render.py`, `constructor_escenas.py`, `director_actuacion.py`, `director_fotografia.py`, `ejecutor_efectos.py` y 39 módulos de `personajes/` |
| **Imagen 2D** | **Pillow (`PIL`)** | Requerido para verificación de integridad de PNGs, overlays HUD, sátira gráfica 2D, efectos narrativos y hojas de contacto QC. | `motor_v5/entorno.py`, `gestor_cache.py`, `control_calidad_visual.py`, `personajes/hud_comedia.py`, `satira_grafica.py`, `fx_narrativos.py` |
| **Video / Multimedia** | **FFmpeg (`ffmpeg`, `ffprobe`)** | Requerido para codificar frames PNG → MP4 H.264 (`-an`), aplicar postproceso/transiciones y auditar duración, resolución, FPS, frames y `streams_audio == 0`. Detectado en `PATH` o vía `EL_BRIAN_FFMPEG` / `--ffmpeg`. | `motor_v5/entorno.py`, `ejecutor_render.py`, `ejecutor_efectos.py`, `ensamblador_episodio.py`, `gestor_cache.py`, `control_calidad_visual.py`, `personajes/transiciones_narrativas.py`, `fx_narrativos.py`, `hud_comedia.py`, `estilos_narrativos.py`, `produccion_larga.py` |
| **Sistema Operativo** | `ctypes` (`kernel32.K32GetProcessMemoryInfo`) | Opcional en Windows para reportar memoria pico RSS en MB; en otros SO degrada de forma segura a `0.0 MB` sin fallar. | `motor_v5/ejecutor_render.py` |
| **Audio / Lip-Sync externo (Desacoplado)** | Ninguno requerido en V5.0 | V5.0 no ejecuta TTS, clonación ni mezcla. Solo define contrato JSON (`timeline_dialogos.json`, `--audio-durations`, formas `"A".."H"/"X"` compatibles con Rhubarb Lip Sync externo). | `motor_v5/planificador_timeline.py`, `motor_v5/director_actuacion.py`, `personajes/rig_vivo.py` |

---

## 6. Elementos Excluidos del Paquete (Verificado)
- **Archivos `.blend`** (escenas o respaldos binarios).
- **Videos y renderizados** (`.mp4`, `.mov`, `.png`, `.jpg`, `.jpeg`, `.webp`, hojas de contacto y frames).
- **Texturas pesadas e imágenes** (`personajes/rotulos/`, grafitis, referencias visuales).
- **Entornos virtuales** (`venv`, `.venv`, Python embebido).
- **Cachés y salidas temporales** (`__pycache__/`, `.pyc`, `producciones/`, `_backups/`).
- **Grabaciones, configuraciones y modelos de voces** (`assets/voces_ref/`, `voces_cast.json`, `generar_voz_chatterbox.py`, `preparar_voz_ref.py`, `generar_audio_*.py`, `ensamblar_*.py`, `personajes/preparacion_voces_v4.py`, `personajes/lipsync_rhubarb.py`, `personajes/subtitulos_whisper.py`).
- **Scripts de prueba/render legados no usados por el motor V5** (`personajes/render_*.py`, `personajes/colonia_cdmx.py`, `personajes/colonia_cdmx_v2.py`, etc.).
- **Credenciales, tokens y claves privadas** (escaneo automatizado: `0` coincidencias).
