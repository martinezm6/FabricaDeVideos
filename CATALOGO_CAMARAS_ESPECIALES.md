# CATÁLOGO DE CÁMARAS ESPECIALES v3.0 — "El Brian"

> **Módulos:** `personajes/camaras_preset.py` (10 presets base + 7 variantes de encuadre) + `personajes/camaras_especiales.py` (**40 presets cinematográficos especiales**) + `personajes/validar_camaras.py` (excepciones narrativas explícitas y auditables).

## Excepciones Narrativas Explícitas en `validar_camaras.py`
Nunca se desactivan globalmente los controles de seguridad visual. Cada excepción debe declararse explícitamente y queda registrada en `universos_temporales`:
- `POV_FIRST_PERSON`: exime comprobar si el dueño del POV está dentro del encuadre.
- `DETAIL_CROP_OK`: permite recorte intencional de cabeza en planos detalle de ojos, manos u objetos.
- `INTERIOR_ENCLOSURE_OK`: permite cámara dentro de refrigerador, mochila, auto o asomándose por puerta/ventana.
- `DREAM_SURREAL_OK`: permite distorsiones espaciales en sueño/pesadilla.
- `CLOSE_EFFECT_OK`: permite planos cercanos de efectos visuales intencionales.

## Los 40 Presets Especiales (`camaras_especiales.SPECIAL_CAMERA_PRESETS`)
| # | Identificador | Uso narrativo | Lente | Movimiento / Nota | Excepciones |
|---|---|---|---|---|---|
| 1 | `pov_brian` | Primera persona de Brian | 24 mm | Altura ojos Brian | `POV_FIRST_PERSON` |
| 2 | `pov_kevin` | Primera persona de Kevin | 24 mm | Altura ojos Kevin | `POV_FIRST_PERSON` |
| 3 | `pov_adulto` | Primera persona de un adulto | 26 mm | Altura ojos adulto | `POV_FIRST_PERSON` |
| 4 | `pov_solovino` | Primera persona de Solovino | 22 mm | Altura hocico perro | `POV_FIRST_PERSON` |
| 5 | `altura_nino` | A la altura de los ojos de un niño | 28 mm | Empatía infantil | — |
| 6 | `ras_de_suelo` | Cámara pegada al pavimento | 24 mm | Pasos, mascotas, pelotas | — |
| 7 | `interior_refrigerador` | Desde dentro del refri viendo abrir | 20 mm | Comedia de antojo | `INTERIOR_ENCLOSURE_OK`, `DETAIL_CROP_OK` |
| 8 | `interior_mochila` | Desde dentro de la mochila | 20 mm | Buscar tarea/examen | `INTERIOR_ENCLOSURE_OK`, `DETAIL_CROP_OK` |
| 9 | `interior_automovil` | Desde el tablero de un auto | 22 mm | Escenas en taxi/pesero | `INTERIOR_ENCLOSURE_OK` |
| 10 | `detras_de_puerta` | Asomándose tras marco de puerta | 34 mm | Espiar / escuchar | `INTERIOR_ENCLOSURE_OK` |
| 11 | `desde_ventana` | Observando la calle desde ventana | 36 mm | Doña Meche / chisme | `INTERIOR_ENCLOSURE_OK` |
| 12 | `escondida_pared` | Oculta tras una esquina/barda | 35 mm | Plan secreto | — |
| 13 | `camara_seguridad` | CCTV elevada fija gran angular | 20 mm | Combina con `CAMARA_SEGURIDAD` | — |
| 14 | `camara_celular` | Grabación vertical en mano | 26 mm | Temblor suave (`0.035`) | — |
| 15 | `camara_documental` | Cámara al hombro mockumentary | 34 mm | Balanceo orgánico (`0.022`) | — |
| 16 | `camara_entrevista` | Retrato lateral de entrevista | 40 mm | DOF marcado (`f/4.0`) | — |
| 17 | `camara_deportiva` | Toma abierta elevada de cancha | 28 mm | Retas y jugadas | — |
| 18 | `aerea_barrio` | Vista panorámica de la colonia | 24 mm | Establecimiento general | — |
| 19 | `cenital` | Vista 90° desde arriba | 26 mm | Caídas, mesas, mapas | — |
| 20 | `orbital` | Giro orbital cinematográfico | 30 mm | Movimiento `orbital` | — |
| 21 | `acercamiento_dramatico` | Push-in lento progresivo | 34 mm | Movimiento `push_in` | — |
| 22 | `alejamiento_revelacion` | Pull-out que revela el contexto | 28 mm | Movimiento `pull_out` | — |
| 23 | `zoom_comico_repentino` | Snap zoom rápido al rostro | 26→52 mm | Movimiento `snap_zoom` | — |
| 24 | `contrapicado_heroico` | Ángulo bajo engrandecedor | 24 mm | Combina con `FANTASIA_EPICA` | — |
| 25 | `picado_vulnerabilidad` | Ángulo alto achicando al sujeto | 28 mm | Regaño / susto | — |
| 26 | `plano_detalle_objeto` | Primerísimo plano de prop | 45 mm | Monedas, examen, coca | `DETAIL_CROP_OK` |
| 27 | `plano_detalle_ojos` | Súper primer plano de ojos | 56 mm | Shock / sospecha | `DETAIL_CROP_OK` |
| 28 | `plano_detalle_manos` | Primer plano de manos/agarre | 44 mm | Entrega de objetos | `DETAIL_CROP_OK` |
| 29 | `seguimiento_lateral` | Tracking paralelo de costado | 28 mm | Caminata / carrera | — |
| 30 | `seguimiento_atras` | Tracking detrás del personaje | 26 mm | Entrada a un lugar | — |
| 31 | `persecucion` | Tracking agitado en huida | 24 mm | Shake `0.055` | — |
| 32 | `temblorosa_controlada` | Temblor dramático / sismo cómico | 30 mm | Shake `0.060` | — |
| 33 | `inclinacion_dramatica` | Plano holandés (`14°`) | 26 mm | Pesadilla / desequilibrio | — |
| 34 | `videojuego_lateral` | Perspectiva 2.5D de plataforma | 36 mm | Combina con `VIDEOJUEGO_RETRO` | — |
| 35 | `isometrica` | Perspectiva isométrica RPG | 38 mm | Videojuego / estrategia | — |
| 36 | `plano_contraplano` | Diálogo clásico alternado | 35 mm | Conversaciones | — |
| 37 | `transferencia_enfoque` | Rack focus primer→segundo plano | 38 mm | Movimiento `rack_focus` (`f/2.4`) | — |
| 38 | `plano_secuencia_barrio` | Recorrido continuo por banqueta | 24 mm | Transiciones de calle | — |
| 39 | `silencio_incomodo` | Cámara 100% fija sin cortes | 32 mm | Remates de silencio | — |
| 40 | `revelacion_oculto` | Deslizamiento lateral revelador | 30 mm | Movimiento `reveal_slide` | — |
