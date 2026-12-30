# GUÍA OPERATIVA DE AUTOMATIZACIÓN JSON A VIDEO — EL BRIAN V5.0

Este documento explica la arquitectura, comandos de ejecución, caché reanudable y resolución de problemas del motor universal `producir_episodio.py`.

---

## 1. Arquitectura modular (`motor_v5/`)

| Módulo | Responsabilidad |
|---|---|
| `producir_episodio.py` | Interfaz CLI universal (raíz del proyecto). |
| `motor_v5/entorno.py` | Detección portable de Blender, FFmpeg, ffprobe, Python PIL y rutas relativas. |
| `motor_v5/registro_recursos.py` | Inventario introspectivo central de todos los recursos ejecutables y lógicos (sin depender de `bpy`). |
| `motor_v5/compilador_guion.py` | Validación estricta v4/v5, bloqueo de código arbitrario y generador de `ESQUEMA_GUION_V5.json`. |
| `motor_v5/planificador_timeline.py` | Línea temporal exacta en frames `[inicio, fin)`, deduplicación y contención de transiciones, `timeline_dialogos.json`. |
| `motor_v5/gestor_continuidad.py` | Estado entrada/salida por toma, herencia de props/ropa, pila anidada de realidades temporales y `--confirm-canon`. |
| `motor_v5/posicionamiento_automatico.py` | Anclajes semánticos por escenario, separación mínima, contacto suelo y orientación natural. |
| `motor_v5/constructor_escenas.py` | Construcción aislada por toma dentro de Blender reutilizando todos los módulos aprobados. |
| `motor_v5/director_actuacion.py` | Motor determinista de 6 capas (reposo, locomoción, postura/oyente, props/transferencias, mirada/4ta pared, expresión/fonemas). |
| `motor_v5/director_fotografia.py` | Cámara `AUTO` + 57 presets, validación multi-frame (`validar_camaras.py`) y recuperación automática en 7 pasos. |
| `motor_v5/ejecutor_efectos.py` | FX 3D en Blender (`fx_comedia`, `estilos_narrativos`, `cuarta_pared`) + postproceso FFmpeg/Pillow sin audio (`hud_comedia`, `satira_grafica`, `fx_narrativos`). |
| `motor_v5/gestor_cache.py` | Carpetas por episodio `producciones/<id>/`, hashes SHA-256 por toma e integridad de PNG/MP4. |
| `motor_v5/ejecutor_render.py` | Worker Blender `--background` por toma con reanudación a nivel de frame y medición de memoria RSS. |
| `motor_v5/ensamblador_episodio.py` | Ensamblaje final con transiciones contenidas en duración exacta y cero pistas de audio (`-an`). |
| `motor_v5/control_calidad_visual.py` | Auditoría post-render (ffprobe, frames negros/vacíos/congelamientos) y hoja de contacto PNG. |
| `motor_v5/reporte_produccion.py` | Reporte consolidado JSON con tiempos, memoria, caché, cámaras, QC, advertencias y errores. |
| `motor_v5/director_automatico.py` | Orquestador universal que encadena todas las etapas sin lógica específica por episodio. |

---

## 2. Comandos exactos de ejecución

Ejecutar desde la raíz del proyecto (`fabrica-videos/`):

```powershell
# 1. Solo validar JSON, recursos, timeline y continuidad (sin abrir Blender)
python producir_episodio.py guiones/EP001.json --validate-only

# 2. Storyboard rápido (3 cuadros clave PNG por toma a 540x960)
python producir_episodio.py guiones/EP001.json --storyboard

# 3. Animatic económico completo (360x640, ideal para episodios de 3-10 min)
python producir_episodio.py guiones/EP001.json --animatic

# 4. Preview de revisión (540x960 @ 30fps con actuaciones y efectos)
python producir_episodio.py guiones/EP001.json --preview

# 5. Render final oficial (1080x1920 @ 30fps, AgX - Punchy, sin audio)
python producir_episodio.py guiones/EP001.json --final

# 6. Reanudar producción interrumpida o aprovechar caché de tomas intactas
python producir_episodio.py guiones/EP001.json --final --resume

# 7. Renderizar únicamente una toma (o varias)
python producir_episodio.py guiones/EP001.json --final --shot T03_REGRESO_TRUJILLO

# 8. Renderizar desde una toma intermedia hasta el final
python producir_episodio.py guiones/EP001.json --final --from-shot T02_CUTAWAY_MANSION

# 9. Re-ensamblar sin invocar Blender
python producir_episodio.py guiones/EP001.json --final --assemble-only

# 10. Opciones adicionales útiles
python producir_episodio.py guiones/EP001.json --final --output mi_episodio.mp4 --contact-sheet qc.png --report rep.json --clean-temp
```

### Variables de entorno opcionales (detección portable)
- `EL_BRIAN_BLENDER`: ruta al ejecutable de Blender (o bandera `--blender`).
- `EL_BRIAN_FFMPEG`: ruta al ejecutable de FFmpeg (o bandera `--ffmpeg`).
- `EL_BRIAN_PYTHON_PIL`: ruta a Python con Pillow instalado.

---

## 3. Estructura generada por episodio (`producciones/<episodio_id>/`)

- `guion_original.json` y `guion_compilado.json`
- `timeline.json` y `timeline_dialogos.json`
- `manifiesto_recursos.json` y `estado_produccion.json`
- `continuidad/` (`estado_entrada_*.json`, `estado_salida_*.json`, `resumen_continuidad.json`)
- `previews/` (PNGs de storyboard)
- `frames/<toma>_<modo>/` (PNGs individuales reanudables; eliminables con `--clean-temp`)
- `tomas/` (clips MP4 independientes por toma)
- `cache/` (`cache_index.json` con hashes SHA-256 + jobs JSON)
- `logs/` (logs de Blender y reportes individuales por toma)
- `control_calidad/` (`reporte_qc.json` + `hoja_contacto_*.png`)
- `exportacion/` (MP4 final ensamblado sin audio)

---

## 4. Política de caché y reanudación

1. Cada toma calcula un hash SHA-256 con: definición de toma, handles de transición, estado de continuidad de entrada (vestuario y props heredados), modo de render y huella de los módulos del motor.
2. Si modificas una toma intermedia `T_k`:
   - Las tomas anteriores `T_1 .. T_{k-1}` conservan su hash → **CACHE HIT** (cero re-render).
   - `T_k` se invalida y re-renderiza automáticamente.
   - Las tomas posteriores `T_{k+1}..` solo se invalidan si cambió su estado de continuidad de entrada (p. ej. un cambio de vestuario o prop) o sus handles de transición.
3. Antes de reutilizar cualquier archivo en caché, el gestor verifica cabecera/cierre `IEND` en PNGs y conteo exacto de frames con `ffprobe` en MP4s. Un archivo corrupto o incompleto **nunca** se reutiliza.
