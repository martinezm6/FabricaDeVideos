# EL BRIAN — MEMORIA TÉCNICA, PREFERENCIAS DE MANUEL Y REGLAS DE PRODUCCIÓN (RELEVO ANTIGRAVITY)

**Fecha de consolidación:** 2026-12-29T23:38:30-06:00 (CDMX)  
**Autor:** Antigravity (con autorización explícita directa de Manuel en sesión del 2026-12-29)  
**Versión base del motor:** `V5.0.0` (`producir_episodio.py` + `motor_v5/`)  
**Propósito:** Preservar en disco —visible tanto para **Codex** como para cualquier **sesión nueva de Antigravity**— todas las indicaciones directas de Manuel, preferencias visuales, reglas técnicas de Blender/EEVEE Next y errores históricos ya corregidos durante el desarrollo V1→V5.0 que antes vivían solo en la conversación fundacional o en la skill global fuera de `fabrica-videos/`.

> **Jerarquía de autoridad:** Este archivo **NO sustituye** a `AGENTS.md`, `GEMINI.md`, `CONTEXTO_MAESTRO_BRIAN.md`, `universo_canon.json`, `coordinacion/PROTOCOLO_TRABAJO.md` ni `coordinacion/DECISIONES.md`. Los complementa como memoria técnica operativa. Ante cualquier discrepancia, prevalece siempre la decisión vigente de Manuel y el canon oficial.

---

## 1. Entorno Técnico Local Verificado (Estudio Gratuito en Disco)

- **Raíz activa del proyecto:** `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` *(existe una carpeta heredada en `C:\Users\jaque\.gemini\antigravity\scratch\fabrica-videos` sin `motor_v5/` ni `coordinacion/`: NO usarla).*
- **Blender 5.3.1 (RTX 4070 / EEVEE Next):** `C:\Users\jaque\.gemini\antigravity\scratch\blender-5.3.1-windows-x64\blender.exe`
- **Python embebido (Pillow, OpenCV, CUDA):** `C:\Users\jaque\.gemini\antigravity\scratch\ComfyUI_windows_portable\python_embeded\python.exe`
- **FFmpeg / ffprobe:** disponibles en `PATH` (detectados automáticamente por `motor_v5/entorno.py`).
- **Rhubarb Lip Sync 1.14.0 (externo, para integración futura de voz):** `tools/*/rhubarb.exe` (formas `"A".."H"` y `"X"` en reposo).
- **Audio y voces (independientes — NO tocar desde tareas visuales):** `voces_cast.json`, `generar_voz_chatterbox.py`, `preparar_voz_ref.py`, `personajes/preparacion_voces_v4.py`, `assets/voces_ref/`, `assets/sfx/`, `assets/musica/`. Manuel controla voces (grabaciones/actuaciones con acento CDMX real; descartó acento español de España) y mezcla definitiva.

---

## 2. Preferencias Visuales y de Dirección Exigidas por Manuel

1. **Estética inalterable:** 3D low-poly/mid-poly facetado con bordes suavemente biselados (`bevel`), cabezas grandes, manos/pies redondeados tipo manopla (sin dedos articulados), ojos blancos grandes con pupilas negras redondas móviles e independientes, chapetes y materiales estilizados. **Nunca** fotorrealismo ni superficies totalmente lisas.
2. **Identidad luminosa y cromática CDMX:**
   - Colores **vivos, alegres y cálidos** bajo `AgX - Punchy` + compositor `atardecer_cdmx`.
   - **Prohibido:** tonos lúgubres/apagados o filtros azulados que tiñan piel o ropa.
3. **Formato y composición vertical:**
   - Episodios siempre en **9:16 (`1080×1920` @ `30 fps`)**. Los showcases 16:9 son únicamente material de revisión.
   - Encuadres respirables (**lentes 21–42 mm**, habitual **22–42 mm**, `f-stop` `4.5–6.5`) sin zoom excesivo para que se luzca el fondo de la colonia.
   - Márgenes seguros para subtítulos/overlays: **sin texto en los `250 px` superiores ni en los `400 px` inferiores**; palabra en MAYÚSCULAS resaltada en amarillo `#FFD633` cuando se integren subtítulos.
   - Duración libre por historia (cortos 30–65 s, medios 2–3 min, largos 5–10+ min); nunca acelerar diálogos ni cortar pausas cómicas para encajar en una duración fija.
4. **Locomoción y actuación orgánica:**
   - Los personajes humanos deben **caminar de frente de verdad** (sin rebotar, sin extremidades separadas/bugeadas, sin caminar de espaldas por error de orientación).
   - Todos los humanos llevan articulaciones reales de codos (`pEL`/`pER`), rodillas (`pKL`/`pKR` con postura sentada a 90°), pupilas móviles sin bizquera y reposo orgánico discreto (sin rigidez ni balanceo exagerado).
   - Quien escucha también actúa (mirada, cejas, parpadeo, reacción diferenciada por personalidad).
   - **Perros y animales (`rig_animal.py`):** deben **caminar en cuadrúpedo diagonal**, jamás desplazarse únicamente saltando/rebotando.
5. **Iteración eficiente:** cuando Manuel pida revisar cambios de diseño, iluminación, vestuario o escenario, entregar primero **imágenes PNG rápidas (`write_still=True` / `--storyboard`)** antes de gastar tiempo en renders completos de video.

---

## 3. Reglas Exactas de Colonia San Judas del Sur (`personajes/colonia_cdmx_v3.py`)

Decisiones explícitas de Manuel sobre la arquitectura y el ambiente del mapa (`260×210 m`, 94 casas totales):
- **Sin segregación artificial de clases:** las casas pudientes (**6**, con detalles superiores y Escalade) van **revueltas** entre casas de rango medio (**51**) y pobres (**13**), nunca aisladas en una zona aparte.
- **Cero huecos vacíos entre casas:** en toda la colonia las fachadas van muro a muro; los espacios residuales llevan vida real (tendederos de ropa, puestos de comida, coches/motos estacionados, montañas de basura, árboles).
- **Ladera norte habitada:** las **24 casas** de la ladera deben estar bien asentadas sobre **2 terrazas con calles reales y muro de contención sólido** (nunca flotando ni sueltas sin calle), con el Cablebús pasando arriba y árboles cerrando bordes del mapa para evitar vacío.
- **Calles mexicanas auténticas:** 2 carriles con **banquetas angostas segmentadas entre cruces** (cero encimes en intersecciones), 2 calles diagonales para evitar cuadrícula rígida, coches estacionados subiéndose parcialmente a la banqueta estorbando, grietas y **baches de polígonos irregulares (`_irregular_poly`)** de distintos tamaños — **nunca círculos**.
- **Placita triangular exacta:** ocupa todo el triángulo disponible entre *Diagonal San Judas*, *Zapata* e *Hidalgo*, con monumento al centro, bancas, faroles, puestos (elotes, tacos de canasta), árboles/jacarandas y sin banquetas ni assets invadiendo la calle.
- **Callejón del Aguacate (`x = -26, y = 5.65..26.8`):** debe ser un callejón real encerrado entre bardas altas (nunca en la banqueta de la avenida), **sucio** (manchas, mugre, grietas, basura, 3 baches irregulares) y con **grafitis individuales recortados con alpha** esparcidos con moderación (**nunca** pegar hojas completas de referencia).
- **Puesta en escena fija del callejón:** los 4 personajes del callejón (`DonBeto`, `ElFlaco`, `ElChuy`, `ElGuicho`) van **sentados platicando alrededor de una fogata en tambo metálico quemando basura**; los **tenis colgados del cable de luz** van exclusivamente en *El Punto*.
- **Tráfico y fauna urbana:** catálogo variado de 20 vehículos (Chevy Pop, Vocho, Pointer, Versa, camionetas, motos) con variación aleatoria de colores + pájaros en cables y assets de mexicanidad (puestos, tinacos, garrafones, papel picado, cubetas de apartado).

---

## 4. Reglas Exactas de Personajes, Cabello, Gorras y Vestuario

- **Cabello y accesorios 360° (`cabeza_accesorios.py`):**
  - Ninguna gorra, gorro o sombrero puede construirse como visera o ala flotante; todos llevan **copa completa** con grosor estilizado y ajuste exacto a la cabeza.
  - Todo personaje con cabello conserva **peinado completo debajo de la gorra** (sin calvas involuntarias al quitarla ni cuero cabelludo/pelo atravesando la copa).
- **Ropa, mangas y variantes (`ropa_y_mangas.py`, `variantes_ropa.py`, `vestuario_v4.py`):**
  - Los personajes llevan **mangas articuladas** y variedad real de ropa (no torsos sin mangas por defecto).
  - Las playeras de futbol (`jersey`) deben corresponder al **equipo de Liga MX** de cada personaje según el canon.
  - Los uniformes escolares siguen la **Secundaria Diurna de CDMX** (pantalón gris y suéter verde) o el **uniforme del CONALEP** (`uniforme_conalep`).
  - En variante **`pijama`** deben **ocultarse mochilas, bolsas, cangureras y gorras**.
  - Toda variante de vestuario debe ser **100% reversible** a la ropa base (`restaurar_ropa_base()`).

---

## 5. Reglas Técnicas Obligatorias de Blender 5.3.1 / EEVEE Next

Lecciones críticas heredadas de `el-brian-produccion/SKILL.md` y de la producción V2→V5 (evitan bugs graves en futuros desarrollos):

1. **Orientación estándar de personajes (`build_lineup.py` y derivados):** con `yaw = 0`, el personaje mira hacia **`-Y`**. Para caminar hacia `+X` de frente usar `yaw = +math.pi * 0.5`; hacia `-X`, `yaw = -math.pi * 0.5`.
2. **Ocultamiento recursivo:** usar siempre `hide_recursive(obj)` para ocultar personajes/accesorios (evita que `CapGroup` o props queden flotando). En scripts directos de colonia, ejecutar `place_cast` **antes** de `build_colonia_cdmx()` para no ocultar vehículos base.
3. **Cero Z-fighting y cero flickering en EEVEE Next:**
   - Planos de grafitis, murales y letreros siempre **≥ 8 cm por delante** de cortinas, barras o muros.
   - `cam.data.clip_start = 0.25`, `clip_end = 400.0`.
   - `scene.eevee.taa_render_samples = 32`, `scene.render.filter_size = 1.85`, `overscan_size = 6.0`, `use_raytracing = False`.
   - **Nunca** conectar `Volume Scatter` en un `World` infinito (bloquea la luz `SUN`).
   - Cielo azul únicamente vía `ShaderNodeLightPath -> Is Camera Ray` para evitar tinte azul sobre piel y ropa.
4. **Motion Blur limpio entre cortes:** usar cámaras independientes por toma (o renders aislados por toma en V5), con `use_motion_blur = True`, `motion_blur_shutter = 0.45`, `motion_blur_steps = 4`.
5. **Orden de luces y compositor:** el compositor nativo Blender 5.3.1 usa `scene.compositing_node_group` (`Bloom` + `ColorBalance` RGBA + viñeta). Crear luces personalizadas (fogata, chispazos) **después** de `setup_colonia_lookdev(scene)`.
6. **Rendimiento y entorno Windows:**
   - En `step == 1`, usar `use_overwrite = False` + `bpy.ops.render.render(animation=True)` (tras purgar PNG corruptos) es casi **2× más rápido** en EEVEE Next que invocar `write_still=True` frame por frame.
   - Medición de memoria RSS en Windows 64 bits: usar `ctypes` con `k32.GetCurrentProcess.restype = ctypes.c_void_p` y `K32GetProcessMemoryInfo` (sin definir `restype`/`argtypes` en 64 bits falla y reporta `0.0 MB`).
   - En la colonia completa, mantener **4 a 8 personajes riggeados visibles simultáneamente** por toma para no degradar tiempos de EEVEE Next.
7. **Postproceso 2D (Pillow / FFmpeg):**
   - `arialbd.ttf` en Windows **no renderiza emojis Unicode** (`✓ ✗ ★ ♥ ● 📞`): usar únicamente texto limpio en español/ASCII en lonas, periódicos y HUDs.
   - Estampar HUDs y plecas **después** del reescalado pixelado de estilos retro (`SUENO_RETRO_EXTREMO`), nunca antes.
   - En V5.0, todo render visual exportado lleva `-an` (`0` pistas de audio) y `0` overlays de diagnóstico.

---

## 6. Errores Históricos Detectados por Manuel y Ya Corregidos (Prevención de Regresiones)

| # | Problema detectado | Causa original | Corrección aplicada |
|---:|---|---|---|
| 1 | Textura de grafiti tapó toda la pantalla desde el segundo 1.6 en Prueba E | Plano de grafiti/fachada intersectando encuadre de cámara 3 | Corrección de colocación + creación obligatoria de `personajes/validar_camaras.py` |
| 2 | Flickering entre pared roja y cemento en cubeta con bandera | Dos cilindros coplanares dentro de la cubeta | `_hollow_bucket()` en `personajes/build_mexicanidad_extra.py` |
| 3 | Flickering entre banqueta, calle y borde amarillo en cruces | Banquetas continuas encimadas sobre cruces y diagonales | Banquetas segmentadas y `_diag_overlap_interval()` en `personajes/colonia_cdmx_v3.py` |
| 4 | Tope atravesando encima de un bache en escena de inauguración | Conflicto entre utilería callejera base y set v4 | `_hide_conflicting_street_props()` en `personajes/escenarios_v4.py` |
| 5 | Vigas atravesando la fachada con flickering en casa pudiente (Valeria) | Geometría estructural sobresaliendo al ras del muro | Ajuste de cotas en `personajes/colonia_cdmx_v3.py` |
| 6 | Personaje parado encima del mostrador en interior | Coordenada sin chequeo contra volumen del mueble | `validar_colision_personajes_mobiliario()` en `personajes/escena_produccion.py` y anclajes calibrados |
| 7 | Marco de puerta frontal de La Guadalupana bloqueando cámara (`guad_dframeR`) | `facing_yaw = -0.34` apuntaba detrás del marco izquierdo | `facing_yaw = +0.28` y tope de distancia interior `3.65 m` en `motor_v5/director_fotografia.py` |
| 8 | Cámara atrapada dentro de edificio `AVN_19.5_b` detrás de `COLONIA_CANCHA` | Recuperación previa solo retrocedía en distancia al fallar | Recuperación sensible al tipo de error (estrategia anti-oclusión acercando con `22 mm` y ángulos despejados) en `motor_v5/director_fotografia.py` |
| 9 | Colisión de dos props en la misma mano entre tomas (`bolsa_papas` + `taco` en `hand_R`) | Herencia ciega de props aunque una toma posterior declarara otro objeto en el mismo slot | Reemplazo automático de `(portador, slot)` en `motor_v5/gestor_continuidad.py` |

---

## 7. Puente Operativo con el Protocolo 1.0 (Reglas Anteriores Reemplazadas)

Algunas prácticas anteriores registradas en la skill global `~/.gemini/config/skills/el-brian-produccion/SKILL.md` quedan **reemplazadas** por `AGENTS.md`, `GEMINI.md` y `coordinacion/PROTOCOLO_TRABAJO.md`:
- **Temporales y cachés:** **NO** ejecutar `--clean-temp` ni borrar respaldos o temporales de forma rutinaria sin autorización explícita (en pruebas usar salidas aisladas por `ID` y entrega).
- **Canon:** **NO** ejecutar `--confirm-canon` ni alterar `universo_canon.json` o `CONTINUIDAD_EPISODIOS.json` sin autorización explícita de Manuel.
- **Autocertificación:** ningún reporte técnico de éxito sustituye la inspección visual ni cierra una tarea; la verificación independiente y cierre corresponden a **Codex**.
- **Pendientes técnicos ya identificados (fuera de alcance hasta habilitación `LISTA`):** `EB-T-0002` (lectura de `angulo_yaw` en `T06_DESPERTAR_SALON` + revisión completa de `T09_CANCHA_RETA`, ver `EB-A-0001`), `EB-T-0003` (caché/reanudación aislada), `EB-T-0004` (ensamblado/reportes obsoletos), `EB-T-0005` (progreso visible en tomas largas) y futura actualización de la skill global `el-brian-produccion/SKILL.md`.
