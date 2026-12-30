# CATÁLOGO OFICIAL DE ESTILOS NARRATIVOS v3.0 — "El Brian"

> **Módulo:** `personajes/estilos_narrativos.py` + `personajes/universos_temporales.py`
> **Principio rector:** Todos los estilos son opcionales, reversibles y ejecutables por toma, escena o episodio completo sin alterar `REALIDAD` ni `universo_canon.json`.

| # | Nombre narrativo | Identificador técnico | Descripción visual | Res. interna → final | FPS percibidos | Reducción real de triángulos (Prueba J) | Coste aprox. / frame | Estado |
|---|---|---|---|---|---|---|---|---|
| 1 | Realidad Oficial | `REALIDAD` | Estética low-poly/mid-poly facetada oficial (`AgX - Punchy`, `atardecer_cdmx`). | `1080×1920` | 30 | `0%` (`94,088 tris`) | ~0.32 s | **IMPLEMENTADO Y VALIDADO** |
| 2 | Sueño Leve | `SUENO_LEVE` | Ligero LOD, luz pastel lavanda, neblina suave y suavizado onírico. | `540×960` → `1080×1920` | 20 | `-16.0%` total | ~0.22 s | **IMPLEMENTADO Y VALIDADO** |
| 3 | Sueño Low-Poly Retro | `SUENO_RETRO` | Estética PS1/N64: bevels desactivados, Decimate no destructivo protegiendo caras/gorras, materiales planos, cielo/niebla retro, upscale *nearest* pixelado. | `360×640` → `1080×1920` | 15 | `-30.1%` total / `-40.1%` personajes | ~0.12 s | **IMPLEMENTADO Y VALIDADO** |
| 4 | Sueño Retro Extremo | `SUENO_RETRO_EXTREMO` | Versión 1996 ultra angular y pixelada, sin bevels, movimiento escalonado a 10 fps. | `270×480` → `1080×1920` | 10 | `-36.5%` total / `-55.0%` personajes | ~0.09 s | **IMPLEMENTADO Y VALIDADO** |
| 5 | Pesadilla | `PESADILLA` | Terror cómico infantil: paleta morada/carmesí/oscura, sombras alargadas, casas/paredes estiradas, neblina profunda y LOD angular. | `360×640` → `1080×1920` | 12 | `-31.3%` total / `-40.9%` personajes | ~0.13 s | **IMPLEMENTADO Y VALIDADO** |
| 6 | Recuerdo Reciente | `RECUERDO_RECIENTE` | Desaturación sutil (`0.68`), contraste limpio, conserva detalle total. | `1080×1920` | 30 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |
| 7 | Recuerdo de Infancia | `RECUERDO_INFANCIA` | Tonos dorados cálidos, bloom suave, grano fino y viñeta nostálgica. | `1080×1920` | 30 | `0%` | ~0.31 s | **IMPLEMENTADO Y VALIDADO** |
| 8 | Recuerdo Antiguo | `RECUERDO_ANTIGUO` | Sepia deslavado, grano de película, 18 fps y marco `4:3` dentro de `9:16`. | `720×1280` → `1080×1920` | 18 | `0%` | ~0.22 s | **IMPLEMENTADO Y VALIDADO** |
| 9 | Recuerdo Incierto | `RECUERDO_INCIERTO` | Fondo difuminado/simplificado y detalles que pueden cambiar mientras se cuenta. | `810×1440` → `1080×1920` | 24 | `-16.0%` | ~0.24 s | **IMPLEMENTADO Y VALIDADO** |
| 10 | Imaginación de Cuaderno | `IMAGINACION_CUADERNO` | Hoja de cuaderno cuadriculada con espiral, sol/nubes infantiles 3D, colores crayola y notas de plan maestro. | `1080×1920` | 12 | `-16.0%` | ~0.24 s | **IMPLEMENTADO Y VALIDADO** |
| 11 | Fantasía Épica | `FANTASIA_EPICA` | Contrapicado heroico, contraluz dorado potente, rayos de luz 3D, partículas doradas y bloom épico. | `1080×1920` | 30 | `0%` | ~0.34 s | **IMPLEMENTADO Y VALIDADO** |
| 12 | Estilo Cómic | `COMIC` | Marco de viñeta negra, líneas radiales, colores hiper-saturados y onomatopeyas en español (`¡ÓRALE!`, `¡ZAS!`). | `1080×1920` | 15 | `0%` | ~0.26 s | **IMPLEMENTADO Y VALIDADO** |
| 13 | Videojuego Retro | `VIDEOJUEGO_RETRO` | Pixelado 16/32-bit, cámara isométrica/lateral, monedas doradas 3D flotantes y HUD de vidas/monedas/XP/misión. | `360×640` → `1080×1920` | 15 | `-30.1%` total | ~0.13 s | **IMPLEMENTADO Y VALIDADO** |
| 14 | Cine Policiaco / Noir | `DETECTIVE_NOIR` | Blanco y negro alto contraste, foco superior de interrogatorio y rejilla de persianas 3D. | `1080×1920` | 24 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |
| 15 | Telenovela | `TELENOVELA` | Brillo romántico-dramático, acercamiento progresivo/repentino y viñeta melodramática. | `1080×1920` | 30 | `0%` | ~0.32 s | **IMPLEMENTADO Y VALIDADO** |
| 16 | Falso Documental | `DOCUMENTAL` | Cámara al hombro simulada, color naturalista y rótulo inferior de entrevista (nombre, apodo, ocupación). | `1080×1920` | 30 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |
| 17 | Cámara de Seguridad | `CAMARA_SEGURIDAD` | Gran angular elevada fija, tinte verdoso, scanlines, `REC CAM-04`, fecha/hora y 10 fps. | `540×960` → `1080×1920` | 10 | `0%` | ~0.14 s | **IMPLEMENTADO Y VALIDADO** |
| 18 | Grabación de Celular | `CELULAR` | Movimiento de mano vertical, marcas de enfoque automático e interfaz limpia de cámara móvil. | `1080×1920` | 30 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |
| 19 | Video Casero (VHS) | `VIDEO_CASERO` | Ruido VHS, tonos deslavados, `PLAY ►` y sello de fecha noventera configurable. | `540×960` → `1080×1920` | 20 | `0%` | ~0.18 s | **IMPLEMENTADO Y VALIDADO** |
| 20 | Noticiero | `NOTICIERO` | Plantilla original `"NOTICIAS DEL SUR CDMX — ÚLTIMA HORA"`, indicador `EN VIVO` y cintillo configurable (sin logos reales). | `1080×1920` | 30 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |
| 21 | Transmisión Deportiva | `TRANSMISION_DEPORTIVA` | Marcador ficticio configurable, reloj de partido, flechas tácticas y modo repetición instantánea. | `1080×1920` | 30 | `0%` | ~0.30 s | **IMPLEMENTADO Y VALIDADO** |

## Lógica de los Sueños (`estilos_narrativos.py`)
Funciones surrealistas reversibles compatibles con `SUENO_LEVE`, `SUENO_RETRO`, `SUENO_RETRO_EXTREMO` y `PESADILLA`:
- `deslizar_sin_caminar` — Personaje se desplaza sin mover piernas.
- `correr_sin_avanzar` — Corre desesperado en el mismo punto.
- `flotar_gravedad_baja` — Flotación suave (ej. Solovino flotando).
- `salto_gravedad_reducida` — Salto parabólico exageradamente alto y lento.
- `caminar_en_el_aire` — Caminata normal suspendida sobre el suelo.
- `calle_interminable_loop` — Bucle infinito frente al mismo negocio.
- `aparecer_o_desaparecer_objeto` — Desaparición instantánea (ej. puerta del salón).
- `sustituir_personaje_en_corte` — Cambio instantáneo entre personajes (ej. Maestra Vero → Doña Rosaura).
- `cambiar_tamano_progresivo` — Escala absurda de objetos (ej. examen gigante).
- `casas_flotando` y `paredes_creciendo_pesadilla` — Alteraciones espaciales temporales.

## Parámetros, Compatibilidades y Limitaciones
- **Parámetros comunes:** `estilo`, `intensidad` (`0.0–1.0`), `subject_loc`, `banner_label` (opcional), `hud_extra` (diccionario de textos personalizados: `titular`, `marcador`, `reloj`, `persona`, `rol`, `onomatopeya`, `nota`, `fecha`, `mision`).
- **Compatibilidades:** 100% compatible con `rig_vivo.py` v2.1, `rig_animal.py`, `variantes_ropa.py` v2, `RealidadTemporal` (incluyendo anidamiento) y sincronización labial Rhubarb futura (la duración exacta en segundos se preserva aunque el estilo baje a 10–15 fps).
- **Incompatibilidades:** No activar dos estilos simultáneos en el mismo frame sin anidar `RealidadTemporal`; `DETECTIVE_NOIR` anula color en pantalla (evitar chistes basados en cambio de color facial dentro de Noir).
- **Limitaciones:** La hoja de cuaderno en `IMAGINACION_CUADERNO` usa composición 2D + props 3D infantiles (no trazos dibujados cuadro a cuadro a mano con Grease Pencil); en `SUENO_RETRO_EXTREMO` las piezas faciales/gorras se mantienen protegidas por diseño para garantizar reconocimiento inmediato.
