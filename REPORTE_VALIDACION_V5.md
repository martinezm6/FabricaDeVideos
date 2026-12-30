# REPORTE DE VALIDACIÓN TÉCNICA Y VISUAL — EL BRIAN V5.0 (AUTOMATIZACIÓN JSON A VIDEO)

**Fecha:** 2026-12-30  
**Versión del motor:** `5.0.0` (`producir_episodio.py` + `motor_v5/`)  
**Respaldo previo recuperable:** `_backups/pre_v5_20261229/` (`34` archivos raíz + `96` archivos en `personajes/`)  
**Sistema de audio y voces:** **100% INTACTO** (verificado por SHA-256 contra respaldo pre-V5: `voces_cast.json`, `generar_voz_chatterbox.py` y `personajes/preparacion_voces_v4.py` idénticos; `assets/voces_ref/` sin modificaciones; todos los MP4 V5.0 exportados con `-an` y `0` pistas de audio).

---

## 1. Resumen Ejecutivo de las 4 Validaciones Obligatorias (Q, R, S, T)

| Prueba | Episodio / Propósito | Modo | Resultado Técnico (`ffprobe` / QC) | Inspección Visual (Hoja de Contacto) | Duración / Frames | Audio | Memoria Pico RSS | Tiempo Reloj |
|---|---|---|---|---|---:|---:|---:|---:|
| **Q** | `TRANSFERENCIA_GUIONISTA_V4/ejemplo_guion_v4.json` (*La Tanda del Siglo*, sin modificar) | `final` (`1080×1920`) | **OK (`0` err, `0` warn)** | **APROBADA** (`hoja_contacto_Q.png`, 12 muestras) | `28.0 s` / `840 f` @ `30 fps` | `0` | `1715.4 MB` | `952.2 s` |
| **R** | `guiones/EP_PRUEBA_R_REFRESCO.json` (*El Refresco de la Concordia*, 2° episodio sin modificar motor) | `final` (`1080×1920`) | **OK (`0` err, `0` warn)** | **APROBADA** (`hoja_contacto_R.png`, 15 muestras) | `21.0 s` / `630 f` @ `30 fps` | `0` | `1564.9 MB` | `219.4 s` *(3/5 cache hits)* |
| **S** | `motor_v5/pruebas_s_errores_recuperacion.py` (16 pruebas de error, bloqueo, caché, corrupción y reanudación) | `validación + blender` | **16/16 APROBADAS** (`reporte_prueba_S.json`) | N/A (suite automatizada) | N/A | `0` | N/A | `< 35 s` |
| **T** | `guiones/EP_PRUEBA_T_EPISODIO_LARGO.json` (*Un Día Muy Normal en San Judas del Sur*, 22 tomas) | `animatic` (`360×640`) | **OK (`0` err, `0` warn)** | **APROBADA con 1 observación menor** (`hoja_contacto_T.png`, 22 muestras) | `185.0 s` (`3m05s`) / `5,550 f` @ `30 fps` | `0` | `1618.6 MB` | `920.7 s` *(1/22 cache hit)* |

---

## 2. Distinción Honesta: Comprobación Automática vs. Inspección Visual

El motor jamás declara aprobación artística solo por superar `ffprobe` o análisis de señal Pillow (`revision_visual_humana.estado` se emite como `"PENDIENTE"` en los reportes automáticos). A continuación se documenta la inspección visual real realizada cuadro por cuadro sobre las hojas de contacto en alta resolución:

### 2.1. Prueba Q — `validacion_Q_json_a_video.mp4` (`reporte_Q.json`, `hoja_contacto_Q.png`)
- **Verificación automática:** `1080×1920`, H.264, `30.0 fps`, **`840` frames exactos (`28.0 s`)**, `5.18 MB`, `streams_audio: 0`, `0` errores, `0` advertencias. Deduplicación de `barrido_lateral` entre `T03` y `T04` contenida mediante handles sin recortar la duración nominal. `1` recuperación automática de cámara aplicada en `T04` (`paso 3: ajustar_distancia` para encuadrar a `ElKevin`).
- **Inspección visual (`hoja_contacto_Q.png`):**
  - `T01_AV_PLAN`: Brian (`bryan_01`), Kevin y Chayo (`chayo_01` con `boletos_rifa`) bien encuadrados en Av. Insurgentes, cubeta hueca roja del gag `GAG_09_DONA_CUBETAS` sin flickering.
  - `T02_CUTAWAY_MANSION`: Cutaway `FANTASIA_EPICA` con Brian en `bryan_03`, billete verde visible en mano derecha y HUD cómica `Confianza: 195% ¡SOBRECARGA!` / `Credibilidad de Mentira: -20%` sin cajas de diagnóstico.
  - `T03_REGRESO_TRUJILLO`: Reversión automática del cutaway (`bryan_01` restaurado), Lic. Trujillo con carpeta en el atril, `Inc_reportero_1` con micrófono y bache pintado con conos sin tope encima.
  - `T04_GUADALUPANA_REMATE`: Interior limpio de La Guadalupana sin obstrucción del marco frontal, Doña Lety detrás del mostrador sin clipping, Brian girando hacia cámara con `gota_sudor` 3D y Kevin en `aplauso_sarcastico`.

### 2.2. Prueba R — `validacion_R_segundo_episodio.mp4` (`reporte_R.json`, `hoja_contacto_R.png`)
- **Verificación automática:** `1080×1920`, H.264, `30.0 fps`, **`630` frames exactos (`21.0 s`)**, `4.33 MB`, `streams_audio: 0`, `0` errores, `0` advertencias, `3/5` tomas reutilizadas desde caché en la reanudación final (`R01`–`R03`), `1` recuperación automática de cámara en `R04` (`paso 3: ajustar_distancia`). **Cero cambios al motor** entre la Prueba Q y la Prueba R.
- **Inspección visual (`hoja_contacto_R.png`):**
  - `R01_EXTERIOR_ENTRADA`: Brian camina por la banqueta con paso real y contacto en el suelo hacia Kevin; sin parpadeo ni artefactos.
  - `R02_INTERIOR_LLEGADA`: Brian entra al local de La Guadalupana caminando hacia el mostrador donde espera Doña Lety sin clipping.
  - `R03_MOSTRADOR_ENTREGA`: Transferencia física de `refresco_brian` (Doña Lety → mostrador → mano derecha de Brian); botella claramente visible en `hand_R` a los `12.7 s`.
  - `R04_INTERIOR_SALIDA`: Continuidad automática (`heredado_continuidad: true`); Brian se gira y camina hacia la salida sosteniendo el mismo refresco sin redeclararlo en el JSON.
  - `R05_EXTERIOR_CONTINUIDAD_KEVIN`: Brian reaparece afuera en la banqueta con el mismo refresco en `hand_R`, Kevin reacciona incrédulo y Brian remata mirando a cámara con `gota_sudor` 3D.

### 2.3. Prueba S — Errores, Bloqueos y Recuperación (`reporte_prueba_S.json`)
`16/16` casos automatizados aprobados:
1. Personaje inexistente (`UNKNOWN_CHARACTER` + ruta JSON + sugerencias).
2. Escenario inexistente (`UNKNOWN_SCENARIO`).
3. Actuación inexistente (`UNKNOWN_ACTION`).
4. Vestuario incompatible (`INCOMPATIBLE_OUTFIT` — p. ej. `bryan_01` en `ElKevin`).
5. Prop inexistente (`UNKNOWN_PROP`).
6. Duración negativa (`INVALID_DURATION`).
7. Acción fuera de intervalo (`ACTION_OUT_OF_RANGE`).
8. Cámara obstruida dentro de sólido (`CAMERA_INSIDE_SOLID` → `CameraRecoveryFailedError` verificada en Blender real).
9. Personajes superpuestos (`OVERLAPPING_CHARACTERS`).
10. Salida de realidad temporal inexistente (`EXIT_NONEXISTENT_REALITY`).
11. Conflicto de dos objetos simultáneos en la misma mano (`PROP_HAND_CONFLICT`).
12. Interrupción y reanudación por toma (`S01` cache hit, `S02` renderizada).
13. Detección y reparación de PNG corrupto (archivo truncado detectado, eliminado y regenerado sin invalidar `S01`).
14. Detección de caché desactualizada tras cambio de definición.
15. Modificación de una sola toma (`S01` intacta reutilizada, solo `S02` regenerada).
16. Reanudación al 100% desde caché (`2/2` hits, cero invocaciones a Blender).

### 2.4. Prueba T — Episodio Largo `validacion_T_episodio_largo.mp4` (`reporte_T.json`, `hoja_contacto_T.png`)
- **Verificación automática:** `360×640` (modo `--animatic`), H.264, `30.0 fps`, **`5,550` frames exactos (`185.0 s` / `3 min 05 s`)**, `8.29 MB`, `streams_audio: 0`, `22/22` tomas completas (`0` errores, `0` advertencias), `17` escenarios, `13` vestuarios, `12` props, `1` animal (`Tyson_Pitbull`), `1` incidental (`Inc_reportero_1`), `7` estilos (`REALIDAD`, `SUENO_RETRO`, `SUENO_LEVE`, `RECUERDO_INFANCIA`, `FANTASIA_EPICA`, `TELENOVELA`, `NOTICIERO`), `9` tipos de transición, cambios horarios `mañana → mediodía → tarde → atardecer → noche`, `5` recuperaciones automáticas de cámara (incluyendo la nueva recuperación anti-oclusión en `T09_CANCHA_RETA`, resuelta al paso 1).
- **Inspección visual (`hoja_contacto_T.png`, 22 cuadros):**
  - Verificadas visualmente: pijama sin gorra (`T01`, `T21`), uniformes escolares CDMX (`T02`, `T03`, `T06`), sueño retro con LOD real y flotación (`T04`), Sala de Control Mental con `???` (`T05`), reversión automática al despertar (`T06`), cambio a outfits callejeros (`T07`), recuerdo infantil en Placita con Cablebús (`T08`), cancha abierta sin obstrucciones (`T09`), Cutaway 1 en Estadio con HUD `320%` (`T10`), Laboratorio con Güero y Ximena (`T11`), entrega de papas en La Guadalupana (`T12`) y continuidad automática en la banqueta con Valeria (`T13`), Cutaway 2 Telenovela en Mansión (`T14`), Callejón del Aguacate con Don Beto y Tyson Pitbull (`T15`), Inauguración del bache con Trujillo (`T16`), Noticiero con pleca y `EN VIVO` (`T17`), Taquería nocturna con reemplazo limpio de slot en `hand_R` (`T18`), Kiosco nocturno (`T19`), regreso a casa nocturno (`T20`), castigo en habitación (`T21`) y cierre en cuarta pared de Kevin sosteniendo el refresco heredado de la taquería (`T22`).
  - **Observación visual honesta registrada:** En `T06_DESPERTAR_SALON`, el anclaje `pupitre_brian` tiene orientación `yaw = pi` (mirando hacia el pizarrón/maestra) y el preset `reaccion` encuadró por detrás de la espalda de Brian. El encuadre pasa validación técnica sin oclusiones, pero para un render final dramático en pupitre escolar se recomienda indicar `camara: {"tipo": "reaccion", "angulo_yaw": 3.14}` o `objetivo: "ElBrian"` desde el frente del salón.

---

## 3. Verificación de los 14 Criterios Obligatorios de Finalización (Sección 25)

| # | Criterio | Estado | Evidencia |
|---:|---|---|---|
| 1 | `ejemplo_guion_v4.json` produce video terminado sin editar el JSON ni escribir Python específico | **CUMPLIDO** | `validacion_Q_json_a_video.mp4` (`840 f` / `28.0 s`) |
| 2 | Segundo episodio independiente (Prueba R) produce video terminado sin modificar el motor | **CUMPLIDO** | `validacion_R_segundo_episodio.mp4` (`630 f` / `21.0 s`) |
| 3 | Episodio largo ≥ 3 minutos (Prueba T) produce video terminado sin errores | **CUMPLIDO** | `validacion_T_episodio_largo.mp4` (`5,550 f` / `185.0 s`, 22 tomas) |
| 4 | Suite de 16 pruebas de error, bloqueo, caché y reanudación (Prueba S) aprobada | **CUMPLIDO** | `reporte_prueba_S.json` (`16/16`) |
| 5 | Videos sin overlays de diagnóstico ni recuadros técnicos | **CUMPLIDO** | Inspección visual de `hoja_contacto_Q/R/T.png` |
| 6 | Videos finales con cero pistas de audio (`-an`, `streams_audio == 0`) | **CUMPLIDO** | `ffprobe` en `reporte_Q/R/T.json` |
| 7 | Archivos de voz/audio completamente sin modificar | **CUMPLIDO** | SHA-256 idéntico vs `_backups/pre_v5_20261229/` |
| 8 | `timeline_dialogos.json` exportado y listo para duraciones y fonemas externos | **CUMPLIDO** | `producciones/<ep_id>/timeline_dialogos.json` + `GUIA_TIMELINE_AUDIO_EXTERNO.md` |
| 9 | Duración exacta preservada con transiciones deduplicadas | **CUMPLIDO** | `Q=840 f`, `R=630 f`, `T=5,550 f` exactos |
| 10 | Validación preventiva de cámaras y recuperación automática activas | **CUMPLIDO** | `1` rec. en Q, `1` rec. en R, `5` rec. en T, bloqueo validado en S-08 |
| 11 | Continuidad de vestuario, props y realidades temporales sin alterar canon | **CUMPLIDO** | `canon_modificado: false` en Q/R/T; herencia verificada visualmente en R y T |
| 12 | Caché SHA-256 reanudable y verificación de integridad PNG/MP4 | **CUMPLIDO** | S-12 a S-16 + `3/5` cache hits en R + `1/22` hit en T |
| 13 | Rutas portables sin hardcodear lógica de episodios ni rutas fijas inamovibles | **CUMPLIDO** | `motor_v5/entorno.py` + `0` ramas por nombre de episodio |
| 14 | Esquema, catálogo, ejemplos, guías y paquete ZIP V5.0 entregados | **CUMPLIDO** | `TRANSFERENCIA_GUIONISTA_V5/` y `TRANSFERENCIA_GUIONISTA_V5.zip` |

---

## 4. Limitaciones Honestas Pendientes (Fuera de Alcance V5.0)
1. **Voces CDMX definitivas y música:** Intencionalmente sin tocar en V5.0. Cuando se graben en `assets/voces_ref/`, bastará pasar `--audio-durations` y adjuntar fonemas Rhubarb al timeline.
2. **Escenarios v4 de plantilla genérica (`39/72`):** Registrados honestamente en `RECURSOS_GUIONISTA_V5.json` con `estado_implementacion: "plantilla_generica_v4"`.
3. **Gags de fondo lógicos (`9/13`):** Registrados como `solo_logico` (solo `4` tienen geometría 3D ejecutable hoy; el motor advierte si se solicita uno puramente lógico sin fingir geometría inexistente).
4. **Encuadre de pupitres orientados hacia el pizarrón (`interior_salon_clases`):** Para primeros planos frontales de un alumno sentado en pupitre (`yaw = pi`), el guionista debe indicar `angulo_yaw: 3.14` en la cámara para mirar desde el frente del salón.
