# CATÁLOGO DE RECURSOS CÓMICOS, SÁTIRA Y CUARTA PARED v4.0 — "EL BRIAN"

> Combina los recursos de v3.0 (`fx_comedia.py`, `fx_narrativos.py`, `hud_comedia.py`, `mundo_interior.py`) con los 4 nuevos sistemas de v4.0 (`gags_fondo.py`, `satira_grafica.py`, `cuarta_pared.py`, `ritmo_comico.py`).

---

## 1. Chistes de Fondo Persistentes (`personajes/gags_fondo.py` — 13)
Todos son activables/desactivables manualmente (`activar_gag(id, True/False)`) para nunca contradecir un guion:
1. `GAG_01_ESTACIONANDO` — Vecino que nunca termina de estacionarse (animable cuadro a cuadro).
2. `GAG_02_ALARMA_AUTO` — Automóvil con alarma intermitente eterna.
3. `GAG_03_PERRO_REPARTIDOR` — Solovino persiguiendo al mismo repartidor.
4. `GAG_04_PINTOR_PARED` — Trabajador que nunca termina de pintar una pared.
5. `GAG_05_BACHE_CRECIENTE` — Bache de Av. Principal que crece entre episodios pese a ser inaugurado.
6. `GAG_06_OBRA_ABANDONADA` — Obra pública abandonada con 4 conos y 0 trabajadores.
7. `GAG_07_LOCAL_CAMBIANTE` — Local comercial que cambia de giro cada episodio.
8. `GAG_08_ANUNCIO_POLITICO` — Anuncio del Lic. Trujillo que se deteriora.
9. `GAG_09_DONA_CUBETAS` — Doña Cubetas agregando más cubetas y sillas a su banqueta.
10. `GAG_10_ANTENA_MOVIL` — Antena de azotea que cambia de ángulo en cada corte.
11. `GAG_11_VECINO_BARRIENDO` — Vecino barriendo eternamente la misma basura hacia la casa de al lado.
12. `GAG_12_MECANICO_ETERNO` — Señor desarmando el mismo coche toda la temporada.
13. `GAG_13_BICI_DESVALIJADA` — Bicicleta encadenada perdiendo piezas episodio tras episodio.

## 2. Sátira Gráfica Dinámica (`personajes/satira_grafica.py`)
Todos admiten texto dinámico en español mexicano sin marcas ni partidos reales:
- **Partidos ficticios:** `MPT` (*Movimiento Progreso Total*), `PBC` (*Partido del Bache Continuo*), `PFA` (*Frente de Aplausos*).
- **Generadores PNG + soporte 3D (`crear_lona_3d`):**
  - `generar_lona_obra()` — Lonas de obra pública, campaña y promesas ("Segunda Etapa").
  - `generar_periodico()` — Portadas del diario ficticio *EL CHISMOSO DEL SUR*.
  - `generar_grafica_manipulada()` — Encuestas y barras absurdas (ej. `99.4%` aprobación propia).
  - `generar_red_social()` — Publicaciones y transmisiones en vivo con comentarios vecinales.
  - `generar_boleta()` — Boletas escolares, diplomas ridículos y documentos burocráticos.

## 3. Ruptura de la Cuarta Pared y Meta-Comedia (`personajes/cuarta_pared.py`)
Todos etiquetados explícitamente como `NARRATIVE_INTENTIONAL_FX` (100% reversibles):
- `senalar_hacia_ui(rig, ..., zona="subtitulo"|"hud")` — El personaje señala/mira subtítulos o barras HUD.
- `activar_modo_malla_temporal(objetos, realidad)` — Cambia temporalmente mallas a modo wireframe cian.
- `revelar_estudio_fondo(scene, keep_roots, realidad)` — Oculta la colonia revelando estudio gris "sin presupuesto".
- `crear_encuentro_lowpoly(realidad, char_id)` — Encuentro del personaje con su clon ultra low-poly.

## 4. Ritmo Cómico Programable (`personajes/ritmo_comico.py`)
`pausa_incomoda` (`1.4 s`), `pausa_pre_insulto` (`0.45 s`), `silencio_post_remate` (`1.0 s`), `reaccion_tardia` (`0.85 s`), `corte_post_palabra` (`2 frames`), `aceleracion_discusion`, `desaceleracion_drama`, `plano_sostenido` (`2.2 s`), `remate_fuera_cuadro`, `remate_post_creditos` (`3.5 s`).

## 5. Subtítulos y Censura Opcional (`personajes/preparacion_voces_v4.py`)
- 12 modos de entrega de voz: `normal`, `grito`, `susurro`, `risa`, `suspiro`, `carraspeo`, `off_camera`, `narrador`, `pensamiento_interno`, `television`, `celular`, `otra_habitacion`.
- Censura no destructiva de subtítulos: `sin_censura` | `asteriscos` | `beep_tag` (el texto original del guion nunca se modifica).
