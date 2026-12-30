# CATÁLOGO DE TRANSICIONES NARRATIVAS v3.0 — "El Brian"

> **Módulo:** `personajes/transiciones_narrativas.py` (integrado con `produccion_larga.py`)
> **Configuración:** Todas aceptan duración en segundos (`dur_s`) o en frames (`dur_frames` @ 30 fps).

| # | Identificador | Tipo | Duración base | Uso narrativo sugerido |
|---|---|---|---|---|
| 1 | `corte_directo` | Corte seco | 0 s | Ritmo ágil estándar |
| 2 | `corte_abrupto_comico` | Corte seco | 0 s | Remate de fantasía → realidad |
| 3 | `fundido_negro` | XFade `fadeblack` | 0.45 s | Cierre de escena / noche |
| 4 | `fundido_blanco` | XFade `fadewhite` | 0.45 s | Revelación / despertar luminoso |
| 5 | `disolucion` | XFade `fade` | 0.55 s | Paso de tiempo suave |
| 6 | `barrido_lateral` | XFade `wipeleft` | 0.35 s | Cambio de locación en la colonia |
| 7 | `barrido_vertical` | XFade `wipeup` | 0.35 s | Cambio de piso / cielo a calle |
| 8 | `barrido_rapido_camara` | XFade `slideleft` | 0.18 s | Whip-pan dinámico |
| 9 | `objeto_wipe` | XFade `wiperight` | 0.32 s | Paso por detrás de un objeto/poste |
| 10 | `puerta` | XFade `vertopen` | 0.45 s | Abrir puerta a escenario imposible |
| 11 | `ventana` | XFade `rectcrop` | 0.45 s | Asomarse de exterior a interior |
| 12 | `cerrar_ojos` | Párpados cerrándose/abriendo | 0.70 s | Dormirse → entrar al sueño retro |
| 13 | `parpadeo` | Párpados rápidos | 0.28 s | Cambio sutil / déjà vu |
| 14 | `entrada_pensamiento` | XFade `circleopen` | 0.50 s | Entrar a la Sala de Control Mental |
| 15 | `salida_pensamiento` | XFade `circleclose` | 0.45 s | Volver del mundo interior |
| 16 | `entrada_sueno` | XFade `radial` | 0.65 s | Transición onírica |
| 17 | `despertar_repentino` | Flash corte blanco | 0.14 s | Despertar sobresaltado en cama |
| 18 | `entrada_pesadilla` | XFade `dissolve` | 0.55 s | Sueño retro → pesadilla |
| 19 | `despertar_pesadilla` | Flash corte negro | 0.14 s | Corte brusco de pesadilla a realidad |
| 20 | `entrada_flashback` | XFade `fadewhite` | 0.55 s | Entrada a recuerdo |
| 21 | `salida_flashback` | XFade `fadewhite` | 0.45 s | Regreso del recuerdo |
| 22 | `entrada_dibujo` | XFade `diagtl` | 0.45 s | Entrada a imaginación de cuaderno |
| 23 | `salida_dibujo` | XFade `diagbr` | 0.40 s | Salida del cuaderno |
| 24 | `videojuego` | XFade `pixelize` | 0.48 s | Entrada/salida a `VIDEOJUEGO_RETRO` |
| 25 | `pagina_comic` | XFade `slidedown` | 0.36 s | Paso de viñeta de cómic |
| 26 | `rebobinado` | XFade `hlslice` | 0.35 s | Retroceso temporal cómico |
| 27 | `cambio_canal` | Estática TV generada | 0.26 s | Zapping / noticiero / deportes |
| 28 | `pantalla_dividida` | XFade `horzopen` | 0.40 s | Entrada a expectativa vs realidad |
| 29 | `cambio_version_historia` | XFade `smoothleft` | 0.38 s | Versión de Brian → lo que pasó |
