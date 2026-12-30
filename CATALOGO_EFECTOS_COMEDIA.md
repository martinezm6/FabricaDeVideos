# CATÁLOGO DE EFECTOS DE COMEDIA, HUD Y MUNDO INTERIOR v3.0 — "El Brian"

> **Módulos:** `personajes/fx_comedia.py`, `personajes/fx_narrativos.py`, `personajes/hud_comedia.py`, `personajes/mundo_interior.py`

## 1. Efectos 3D de Reacción (`fx_comedia.py` — 17 recursos)
| Recurso | Función / ID | Uso narrativo | Estado |
|---|---|---|---|
| Signo de exclamación `!` | `add_signo_exclamacion` | Sorpresa / descubierto | **IMPLEMENTADO Y VALIDADO** |
| Signo de interrogación `?` | `add_signo_interrogacion` | Duda / desconcierto | **IMPLEMENTADO Y VALIDADO** |
| Triple interrogación `???` | `add_triple_interrogacion` | Confusión extrema | **IMPLEMENTADO Y VALIDADO** |
| Gota de sudor | `add_gota_sudor` | Nerviosismo / pánico | **IMPLEMENTADO Y VALIDADO** |
| Nube de polvo | `add_nube_polvo` | Arranque rápido o frenón | **IMPLEMENTADO Y VALIDADO** |
| Líneas de sorpresa | `add_lineas_sorpresa` | Impacto repentino | **IMPLEMENTADO Y VALIDADO** |
| Estrellas cómicas | `add_estrellas_comicas` | Mareo leve / golpe cómico | **IMPLEMENTADO Y VALIDADO** |
| Indicador de confusión | `add_indicador_confusion` | Espiral de enredo mental | **IMPLEMENTADO Y VALIDADO** |
| Líneas de preocupación | `add_lineas_preocupacion` | Estrés / agobio cayendo sobre la frente | **IMPLEMENTADO Y VALIDADO** |
| Líneas de velocidad | `add_lineas_velocidad` | Carrera veloz / huida | **IMPLEMENTADO Y VALIDADO** |
| Líneas de impacto | `add_lineas_impacto` | Remate visual de choque/revelación | **IMPLEMENTADO Y VALIDADO** |
| Ojos abiertos / pupilas reducidas / mirada perdida | `set_ojos_reaccion` (`ojos_abiertos`, `pupilas_reducidas`, `mirada_perdida`) | Terror cómico, shock o mente en blanco | **IMPLEMENTADO Y VALIDADO** |
| Sombra dramática en rostro | `add_sombra_rostro` | Descubierto / tragedia cómica | **IMPLEMENTADO Y VALIDADO** |
| Cambio temporal de color facial | `set_color_facial_temporal` (`sonrojo`, `palido`, `morado`, `verde`) | Vergüenza, susto o coraje | **IMPLEMENTADO Y VALIDADO** |
| Fondos dramáticos 3D | `add_fondo_dramatico` (`oscuro`, `blanco`, `radial`) | Aislamiento cómico de revelación | **IMPLEMENTADO Y VALIDADO** |
| Temblor corporal cómico | `apply_temblor_comico` | Vibración de miedo/nervios | **IMPLEMENTADO Y VALIDADO** |

## 2. Efectos Temporales y Narrativos (`fx_narrativos.py`)
- **Temporales:** `congelamiento_imagen` (con texto opcional), `camara_lenta`, `camara_rapida`, `rebobinado` (`<< REBOBINANDO` + líneas VHS), `repeticion_instantanea` (con rótulo rojo deportivo), `tarjeta_narrativa` (`"3 HORAS DESPUÉS..."`, saltos temporales).
- **Narrativos:** `pantalla_dividida` (arriba vs abajo: *Expectativa vs Realidad*, *Antes y Después*, *2 versiones*), `estampar_etiqueta_narrativa` (*Versión de Brian*, *Versión de Kevin*, *Versión de un Adulto*, *Lo que Realmente Pasó*, *Mentira #3*, presentación de personaje).

## 3. Interfaces Cómicas, Estadísticas y Misiones (`hud_comedia.py`)
Respeta estrictamente áreas seguras `9:16` (`>250 px` arriba y `>400 px` abajo), con soporte completo para español (`áéíóúñ¿¡`), valores negativos (ej. `-15%`) y sobrecargas (`>100%`, ej. `185% ¡SOBRECARGA!`):
- **16 Barras oficiales (`draw_stat_bars`):** `Hambre`, `Sueño`, `Confianza`, `Inteligencia`, `Vergüenza`, `Miedo`, `Responsabilidad`, `Paciencia de Mamá`, `Probabilidad de Regaño`, `Probabilidad de Salir a Jugar`, `Credibilidad de Mentira`, `Dinero Disponible`, `Energía`, `Popularidad`, `Nivel de Preocupación`, `Capacidad de Improvisación` + cualquier nombre personalizado.
- **Misiones y RPG (`draw_mission_panel`, `draw_achievement_toast`, `draw_inventory_money`):** Misión principal/secundaria, objetivos `[✓]`/`[✗]`/`[ ]`, tiempo, dificultad, recompensa, estados `COMPLETADA`/`FALLIDA`/`IMPOSIBLE`/`ABANDONADA`, dinero `$MXN`, inventario de bolsillos y notificaciones de logro/objeto desbloqueado.
- **Celular y Anotaciones (`draw_phone_message`, `draw_annotation_arrow`, `draw_minimap_colonia`):** Mensajes de chat ficticios, llamadas entrantes (`MAMÁ 📞`), flechas amarillas con texto y minimapa de *Colonia San Judas del Sur* con ruta.

## 4. Mundo Interior y Copias Mentales (`mundo_interior.py`)
- **`build_mente_interior(origin, modo="sala_control"|"vacia", alerta_roja, bsod, inteligencia_pct)`:**
  - `sala_control`: consola semicircular de botones, botón rojo de emergencia, alarmas rojas giratorias, medidor 3D de inteligencia, pantalla gigante de visión, computadora mental (con modo pantalla azul `bsod=True`), estantería *"Archivo de Excusas / Biblioteca de Recuerdos"*.
  - `vacia`: habitación gris completamente vacía con una bolita de polvo para cuando el personaje se queda sin respuesta.
- **`spawn_copias_mentales(realidad_temporal, char_id, origin, roles)`:** genera 2–5 copias independientes y riggeadas del personaje que actúan al mismo tiempo con emociones distintas y se eliminan automáticamente al salir de `RealidadTemporal`.
