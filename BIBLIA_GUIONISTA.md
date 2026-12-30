# BIBLIA DE CONTEXTO v4.0 — Serie Animada 3D "El Brian" (CDMX)

> **Dirección creativa:** Comedia animada irreverente y sátira mexicana en CDMX (ver [BIBLIA_HUMOR_Y_SATIRA.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/BIBLIA_HUMOR_Y_SATIRA.md)).
> **Fuentes de datos v4.0:** [universo_canon.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/universo_canon.json) (canon intacto) · [PERSONALIDADES_PERSONAJES.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/PERSONALIDADES_PERSONAJES.json) (34 perfiles × 48 campos) · [RELACIONES_PERSONAJES.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/RELACIONES_PERSONAJES.json) · [CONTINUIDAD_EPISODIOS.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CONTINUIDAD_EPISODIOS.json) · [CATALOGO_VESTUARIO.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_VESTUARIO.json) · [RECURSOS_GUIONISTA.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/RECURSOS_GUIONISTA.json)
> **Catálogos v4.0:** [Personajes Secundarios (10+17)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_PERSONAJES_SECUNDARIOS.md) · [Escenarios y Transporte (90+20)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_ESCENARIOS.md) · [Props (57)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_PROPS.md) · [Actuaciones (133)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_ACTUACIONES.md) · [Recursos Cómicos y Sátira](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_RECURSOS_COMICOS.md) · [Chistes de Corte](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/GUIA_CHISTES_DE_CORTE.md) · [Guiones v4.0](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/GUIA_GUIONES_V4.md) · [Estilos (21)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_ESTILOS_NARRATIVOS.md) · [Cámaras (40)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_CAMARAS_ESPECIALES.md) · [Transiciones (29)](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_TRANSICIONES.md)
> **Validaciones v4.0:** [validacion_K_vestuario_360.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_K_vestuario_360.mp4) · [validacion_L_personalidades.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_L_personalidades.mp4) · [validacion_M_inauguracion_bache.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_M_inauguracion_bache.mp4) · [validacion_N_cutaways.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_N_cutaways.mp4) · [validacion_O_barrio_vivo.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_O_barrio_vivo.mp4) · [validacion_P_nuevos_personajes.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_P_nuevos_personajes.mp4) · [REPORTE_VALIDACION_V4.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/REPORTE_VALIDACION_V4.md)
> **Estado:** **Expansión Integral v4.0 implementada** conservando 100% el estilo low-poly/mid-poly facetado oficial, los 24 personajes canónicos, 94 viviendas y `universo_canon.json`. Listo para integrar voces definitivas CDMX y producir temporadas completas.

---

## 1. Descripción Oficial del Universo
**El Brian** es una comedia animada 3D sobre la vida cotidiana en **Colonia San Judas del Sur**, una colonia popular viva, cálida y colorida de la Ciudad de México. El humor nace de las relaciones humanas, malentendidos de barrio, miradas, silencios, rivalidades amistosas y rupturas de cuarta pared (nunca usando características físicas de los personajes como el motivo principal de las bromas, ni convirtiendo problemas personales/adicciones en el chiste o atractivo central).

**Duración variable (sin límite de 1 minuto):**
El estudio soporta historias de cualquier duración con el mismo estilo visual:
- Cortos de **30–65 s** (Reels/Shorts).
- Capítulos medianos de **2–3 min**.
- Capítulos largos de **5–10 min**, especiales o historias divididas en varias partes.
- *Ganchos iniciales y preguntas CTA son opcionales* (se usan solo cuando beneficien al episodio). No acelerar diálogos artificialmente.

---

## 2. Plano Maestro Actualizado (`Colonia San Judas del Sur v3`)
- **Dimensiones:** `260 × 210 m` (`personajes/colonia_cdmx_v3.py`).
- **Vialidades principales (2 carriles completos, banquetas angostas `1.65 m` segmentadas sin encimes en cruces, pasos peatonales, baches irregulares, grietas finas, topes amarillos y carros subidos a la banqueta):**
  - `av_insurgentes` *(propuesta de rótulo visible: "Avenida San Judas", manteniendo alias interno compatible)* — `7.8 m`, E–O (`y = 0`).
  - `calle_zapata` (`y = +32`), `calle_16sept` (`y = -32`), `calle_madero` (`x = -56`), `calle_juarez` (`x = 0`), `calle_hidalgo` (`x = +56`) — `6.8 m`.
  - **2 calles diagonales:** `Diagonal San Judas` (`+26°`) y `Calle del Cerro` (`-19°`) con lotes trapezoidales.
- **Hitos urbanos:**
  - **Placita triangular del monumento** (`x=35.8, y=41.4`, triángulo `Zapata / Diagonal San Judas / Hidalgo`): monumento, 4 bancas, 3 faroles, elotes, bici de tacos de canasta, tambo azul, macetas, bici y 4 árboles/jacarandas.
  - **Callejón del Aguacate** (`x = -26.0`, `y = 5.65..26.8`): callejón estrecho encerrado entre bardas altas sucias, 12 grafitis individuales transparentes, basura, baches irregulares, fogata en tambo (`y = 16.8`) y *El Punto* (`y = 22.4`).
  - **Plaza con Kiosco** (`25, -22`), **Cancha de Fútbol Rápido** (`19, 21.5`), **Ladera Norte** (2 terrazas con calles reales y 24 casas bien asentadas) y **Cablebús** cruzando los cerros al fondo.

---

## 3. Inventario Oficial de las 94 Viviendas (Inconsistencia Resuelta)
En [universo_canon.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/universo_canon.json) están registradas las **94 viviendas exactas** con ID permanente, número exterior, plantas, uso y familia:
- **70 inmuebles en cuadras principales:** `6 pudientes` (revueltas entre casas populares) + `51 medias / mixtas` + `13 pobres`.
- **24 viviendas en la ladera norte:** 2 terrazas con calle (`LADERA_N1_01..12` y `LADERA_N2_01..12`).
- **Total verificado sin doble conteo:** `70 + 24 = 94`.

---

## 4. Direcciones Oficiales de Personajes y Continuidad Espacial
| ID Inmueble | Dirección | Habitantes / Uso | Interior |
|---|---|---|---|
| `CASA_AV01_205` | Av. Principal #205 | **Familia Ramírez López** (Brian, Doña Rosaura, Don Ricardo, Ximena, Tyson) | IMPLEMENTADO |
| `CASA_AV01_201` | Av. Principal #201 | **Familia Hernández** (Kevin y sus papás) | IMPLEMENTADO |
| `COMERCIO_AV01_199` | Av. Principal #199 | **Tío Rafa** — Taller de Bicicletas *"El Rayo"* | IMPLEMENTADO |
| `COMERCIO_AV01_204` | Av. Principal #204 | **Doña Lety** — Abarrotes *"La Guadalupana"* (frente a Brian + El Micho) | IMPLEMENTADO |
| `COMERCIO_AV01_206` | Av. Principal #206 | **Familia Cruz** (Mike, su mamá Carmen en *Estética Karen*, hermano Giovani) | IMPLEMENTADO |
| `COMERCIO_AV01_210` | Av. Principal #210 | **La Yuli** (depto arriba de tlapalería) | Planeado |
| `COMERCIO_AV01_212` | Av. Principal #212 | **Don Toño** — Tortillería *"La Espiga"* | IMPLEMENTADO |
| `COMERCIO_AV01_214` | Av. Principal #214 | **Señora Patricia** — Papelería *"El Estudiante"* | IMPLEMENTADO |
| `CASA_AV01_215` | Av. Principal #215 | **Valeria Ortiz** (+ La Princesa, casa pudiente revuelta) | Planeado |
| `CASA_AV01_217` | Av. Principal #217 | **El Santi** (vecino inmediato de Valeria) | Planeado |
| `COMERCIO_AV01_222` | Av. Principal #222 | **Tío Beto ("El Pollero")** | Planeado |
| `CASA_MAD_102` | Fco. I. Madero #102 | **Familia Mendoza** (La Chayo, 4 hermanos mayores, La Manchitas) | Planeado |
| `CASA_MAD_106` | Fco. I. Madero #106 | **Doña Meche** | Planeado |
| `CASA_MAD_110` | Fco. I. Madero #110 | **Abue Lupita** | Planeado |
| `CASA_MAD_118` | Fco. I. Madero #118 | **Familia Gómez** (El Güero, papás Héctor y Silvia, cotorro) | Planeado |
| `CASA_ZAP_108` | Emiliano Zapata #108 | **Don Chepe** | Planeado |
| `CASA_ZAP_124` | Emiliano Zapata #124 | **Maestra Vero** | Planeado |

*(Las 77 viviendas restantes tienen familias ficticias asignadas con ID permanente en `universo_canon.json`).*

---

## 5. Registro de Familias y Personajes (24 Humanos Implementados en 3D)

### A. 17 Personajes Existentes (Preservados 100% intactos)
1. **El Brian** (`12`, escala `1.00`, 6° primaria, América): gorra roja, playera blanca, cangurera negra, shorts mezclilla, tenis rojos. Presumido, rompe la 4ta pared; dueño de **El Tyson**.
2. **El Kevin** (`11`, escala `0.86`, 5° primaria, Pumas): gorra azul, playera amarilla, shorts oscuros. Mejor amigo, prudente y observador.
3. **Doña Lety** (`50`, escala `1.06`, Cruz Azul): pelo café largo, lentes, blusa magenta, mandil blanco. Dueña de *La Guadalupana* y libreta de fiado; hijos adultos Arturo (taxista) y Lupita; gata/gato **El Micho**.
4. **Doña Rosaura (Mamá)** (`38`, escala `1.03`, América): blusa salmón, mandil verde. Mamá de Brian y Ximena, esposa de Don Ricardo.
5. **El Güero** (`13`, escala `1.10`, 1° secundaria, Santos Laguna): jersey rayado verde/blanco, de Torreón.
6. **El Mike** (`13`, escala `1.12`, 1° secundaria, Chivas): piel muy negra, jersey rayado rojo/blanco. Vive arriba de *Estética Karen* con su mamá Carmen y hermano Giovani.
7. **La Chayo** (`12`, escala `0.86`, 6° primaria, Toluca): pelo oscuro largo, blusa lila, 4 hermanos mayores (Beto, Hugo, Memo, Saúl); gata **La Manchitas**.
8. **La Valeria** (`19`, escala `1.06`): pelirroja intensa, creadora de contenido, sobrina de Tía Karen; vecina adulta con convivencia vecinal apropiada; chihuahua **La Princesa**.
9. **El Santi** (`14`, escala `0.88`): lentes, playera azul cielo, vecino de Valeria, experto en datos/gadgets.
10. **La Yuli** (`18`, escala `1.00`): cabello negro con mechón rosa, estudiante de prepa/diseño.
11. **Tío Beto ("El Pollero")** (`49`, escala `1.04`): gorra y playera azul, bigote *(siempre diferenciar de Don Beto)*.
12. **Abue Lupita** (`71`, escala `0.84`): pelo blanco en chongo, blusa lila, vecina entre Chayo y Güero.
13. **Don Chepe** (`66`, escala `0.98`): sombrero café y bigote, vecino de calle Zapata.
14. **Don Beto** (`62`, escala `0.98`, Callejón del Aguacate): conocedor de la historia de la colonia (40 años), cuenta anécdotas sabias.
15. **El Flaco** (`36`, escala `1.00`, Callejón): sabe reparaciones sencillas de cables, radios y bicis.
16. **El Chuy** (`48`, escala `0.94`, Callejón): observador, cuida palomas y perros comunitarios.
17. **El Güicho** (`41`, escala `0.96`, Callejón): cuenta historias exageradas de deportes y anima las retas.

### B. 7 Personajes Nuevos — **IMPLEMENTADOS** (`personajes/build_nuevos_7_canon.py`)
18. **Don Ricardo** (`40`, escala `1.14`): papá de Brian y Ximena, chofer de transporte público. Camisa azul claro, pantalón gris, bigote, llavero metálico; la motoneta familiar se asocia a él. Humor seco y práctico.
19. **Ximena** (`7`, escala `0.69`, 2° primaria): hermana menor de Brian. Cabello recogido con accesorios amarillos, playera turquesa, mezclilla, tenis blanco/rosa, mochilita. Curiosa, inteligente y traviesa.
20. **Don Toño** (`46`, escala `1.11`): dueño de *Tortillería La Espiga*. Cabello con canas, bigote, playera blanca, mandil beige, pantalón café. Directo y trabajador.
21. **Doña Meche** (`64`, escala `0.96`): cabello corto entrecano, lentes, blusa verde estampada, falda café, bolsa de mandado. Sociable e informada de todo.
22. **Maestra Vero** (`32`, escala `1.07`): maestra de 6° en *Primaria Rosario Castellanos*. Cabello negro recogido, blusa azul, pantalón beige, carpeta de asistencia. Paciente y con sentido del humor.
23. **Tío Rafa** (`34`, escala `1.13`): tío de Kevin, mecánico de bicis en *Taller El Rayo*. Barba corta, playera verde oscura, mezclilla, gorra, trapo rojo. Creativo y tranquilo.
24. **Señora Patricia** (`42`, escala `1.04`): dueña de *Papelería El Estudiante*. Lentes rectangulares, blusa naranja, mandil azul, cuaderno de pedidos.

---

## 6. Variantes de Vestimenta, Objetos y Animales
- **Mangas, variedad de prendas y variantes temporales restaurables (`personajes/ropa_y_mangas.py` + `personajes/variantes_ropa.py` + `personajes/cabeza_accesorios.py` — IMPLEMENTADO):**
  - **Prendas base variadas con mangas articuladas (`pAL/pAR`, `pEL/pER`, `pKL/pKR`):** manga corta (Brian, Kevin, Güero, Mike, Santi, Don Toño, Tío Beto, Tío Rafa), manga abombada (Chayo, Ximena), manga 3/4 remangada (Doña Lety, Doña Rosaura, Don Ricardo, Sra. Patricia), manga larga con puño (Maestra Vero, Doña Meche, Abue Lupita con cárdigan, Don Chepe con camisa de botones, La Yuli con chamarra abierta, y los 4 del Callejón), tirantes de verano (Valeria); variedad inferior entre shorts, pantalón largo, falda y vestido.
  - **Variantes temporales restaurables (`restaurar_ropa_base()`):**
    - `uniforme_escolar`: **Secundaria Diurna CDMX** (suéter verde botella cuello V manga larga, camisa blanca, escudo SEP, pantalón largo gris o falda gris + calcetas blancas en alumnas, zapatos negros, sin gorra ni mariconera; en `LaYuli` aplica CONALEP automáticamente).
    - `uniforme_conalep`: **CONALEP CDMX** (verde petróleo con cuello/franja blanca, parche CONALEP, pantalón gris oscuro y zapatos negros).
    - `jersey`: **Jersey oficial del equipo Liga MX de cada personaje** con mangas a juego (`América`: Brian/Rosaura/Don Ricardo/Ximena; `Pumas UNAM`: Kevin/Tío Rafa; `Cruz Azul`: Doña Lety/Don Chepe/Doña Meche/Abue Lupita; `Santos Laguna`: El Güero; `Chivas`: El Mike/Don Toño/Tío Beto; `Toluca`: La Chayo; `Selección MX` por defecto en el resto).
    - `pijama`: pijama manga larga + pantalón largo (tonos variados por personaje) que **oculta automáticamente TODAS las mochilas, mariconeras, bolsas, cadenas, mandiles y gorras** (y muestra el cabello 360° debajo).
    - `invierno`, `deportivo`, `fiesta`, `trabajo`: con mangas y perneras acordes y restauración exacta del diseño base + accesorios + gorra.
- **Anclajes de mano y poses de agarre calibradas (`rig_vivo.PROP_GRIPS`, `attach_prop`, `detach_prop`, `make_prop_mano` — IMPLEMENTADO):** `bolsa_tortillas`, `celular`, `mochila`, `balon`, `cuaderno`, `vaso`, `refresco`, `bolsa_mandado`, `carpeta`, `juguete` — adaptados a manos tipo manopla (cero flotación, compensación automática de orientación vertical al doblar el codo) y anclables a `hand_L`, `hand_R` o `back`.
- **Mobiliario con anclajes sin intersecciones (`personajes/escena_produccion.py` — IMPLEMENTADO):** puntos calibrados para sillas de plástico, bancas, camas, sofás, mostradores (*La Guadalupana*, *Tortillería*), mesas, escritorios/pupitres, porterías y puertas batientes (`set_door_angle`, `colocar_sobre_superficie`).
- **Mascotas, fauna y vehículos (IMPLEMENTADO):** Tyson, La Princesa, El Micho, La Manchitas, Solovino, Prieto, rata, moscas, palomas/zanates/gorriones en cables, 6 terciarios con vehículo y 20 modelos de tráfico aleatorio (`build_trafico_cdmx.py`).

---

## 7. Capacidades Reales de Animación, Catálogo de Actuaciones y Limitaciones
- **Humanos (`personajes/rig_vivo.py` v2.1 — IMPLEMENTADO):**
  - Codos (`pEL`/`pER`), rodillas (`pKL`/`pKR`, sentado 90°), pupilas móviles paralelas (cero bizquera), cejas, parpadeo automático/manual y lip-sync 2D Rhubarb (`A–H/X`).
  - **Reposo orgánico discreto controlable (`idle_intensity=0.0..1.0`):** respiración desfasada por personaje, micro-inclinaciones de cabeza, transferencia sutil de peso entre piernas, relajación de hombros y micro-miradas ocasionales.
  - **Sistema de miradas 3D (`look_target` + `head_follow`):** permite apuntar mirada hacia otro personaje (altura de ojos), un objeto, una coordenada XYZ o la cámara activa. En conversaciones, los personajes se miran entre sí; la cuarta pared se reserva a remates intencionados (especialmente Brian).
  - **Contacto de pies con el suelo (`ground_z_at` + `walk_phase_for_distance`):** medición real de cota Z en banquetas, calles, interiores y canchas, más fase de pasos sincronizada a la distancia recorrida para eliminar el patinaje.
- **7 Perfiles de personalidad corporal (`biblioteca_actuacion.PERFILES_PERSONAJE` — IMPLEMENTADO):**
  - `ElBrian` (postura erguida/confiada, gestos amplios, cambios rápidos, 4ta pared), `ElKevin` (contenido, ladeo de cabeza en duda, reacciones anticipadas), `DonaLety` (serena/firme, brazos cruzados, cejas arriba), `DonaRosaura` (directa, sospecha/instrucciones), `ElMike` (dinámico/deportivo), `ElGuero` (competitivo/retas) y `LaChayo` (decidida, brazos cruzados/desaprobación).
- **Catálogo de actuaciones reutilizables (`personajes/biblioteca_actuacion.py` — 83 actuaciones IMPLEMENTADAS):**
  - **19 emociones base:** `reposo`, `brazos_cruzados`, `incredulidad`, `confusion`, `orgullo`, `sospecha`, `curiosidad`, `preocupacion`, `alegria`, `enojo`, `tristeza_moderada`, `verguenza`, `mirada_reojo`, `mirada_camara`, `silencio_incomodo`, `parpadeo_lento`, `disimular`, `reaccion_exagerada`, `sorpresa_contenida`.
  - **16 actuaciones cinematográficas (con `intensidad`, `direccion` y `perfil`):** `presumir`, `explicar_idea`, `escuchar_atento`, `dudar_explicacion`, `intentar_disimular`, `descubrir_mentira`, `esperar_respuesta`, `reclamar`, `celebrar`, `mostrar_preocupacion`, `equivocarse`, `contener_risa`, `mirar_camara_cine`, `alejarse_decepcionado`, `saludar_vecino`, `entregar_objeto`.
  - **48 actuaciones narrativas v3.0 (`ACTUACIONES_V3`):** `despertar_lento`, `despertar_sobresaltado`, `quedarse_dormido`, `tener_sueno`, `bostezar`, `estirarse`, `roncar`, `fingir_dormido`, `fingir_enfermo`, `pensar_intenso`, `tener_idea`, `recordar_repentino`, `inventar_excusa`, `mentir_nervioso`, `mentir_confiado`, `ser_descubierto`, `cambiar_tema`, `hacerse_desentendido`, `mirar_ambos_lados`, `espiar`, `esconderse`, `escuchar_puerta`, `aguantar_risa`, `reir_exagerado`, `reir_incomodo`, `sentirse_ofendido`, `verguenza_ajena`, `pedir_permiso`, `suplicar`, `negociar`, `arrepentirse`, `aceptar_derrota`, `presumir_dinero`, `contar_monedas`, `revisar_bolsillos`, `buscar_perdido`, `encontrar_inesperado`, `caminar_puntitas`, `correr_miedo`, `huir_disimulado`, `correr_sueno`, `celebrar_prematuro`, `posar_heroico`, `explicacion_absurda`, `mirar_camara_ayuda`, `mirar_camara_decepcionado`, `mirar_camara_mentira`, `inmovil_sorpresa`.
  - **Transiciones suaves y envolventes (`apply_acting_transition`, `gesture_envelope`):** interpolación cúbica (`smooth`), `overshoot` orgánico, `comic_snap` para remates rápidos, y control de anticipación/sostenido/recuperación.
  - **Reacciones secuenciales de oyentes (`apply_listener_reaction`):** secuencias con retraso individual (`delay_s`) que encadenan escuchar → levantar ceja → mirar objeto → regresar mirada → cruzar brazos → incredulidad.
- **Animales (`personajes/rig_animal.py` — IMPLEMENTADO):** `caminar` (cuadrúpeda diagonal real), `reposo`, `sentarse`, `acostarse`, `levantarse`, `mirar_sonido`, `inclinar_cabeza`, `olfatear`, `mover_cola`, `estirarse`, `dormir`, `rodear_personaje`.
- **FX cómicos 3D (`personajes/fx_comedia.py` — 17 recursos IMPLEMENTADOS):** `!`, `?`, `???`, gota de sudor, nube de polvo, líneas de sorpresa, estrellas cómicas, indicador de confusión, líneas de preocupación, líneas de velocidad, líneas de impacto, ojos de reacción (`abiertos`/`pupilas_chicas`/`perdida`/`espiral`), sombra dramática sobre rostro, cambio temporal de color facial (`sonrojo`/`palido`/`verde_asco`/`morado_miedo`/`furia`), fondo dramático (`oscuro`/`blanco_sorpresa`/`radial_revelacion`) y temblor corporal cómico.
- **Limitaciones técnicas actuales (respetar al escribir guiones):**
  - **Sin dedos individuales articulados** (manos tipo manopla low-poly): escribir acciones claras (sostener, señalar, entregar, abrazar, cruzar brazos, manos en cintura, empujar, jalar, levantar).
  - **Sin simulación física de tela ni cabello** (ropa y cabello son rígidos low-poly).
  - **Expresión bucal estilizada 2D** (formas Rhubarb `A–H/X`, sin mandíbula/dientes articulados complejos).
  - **Sin IK completo de pies en escaleras muy empinadas** (en escalones altos preferir corte de plano o llegada al descanso).
  - **Sin animación Grease Pencil cuadro-a-cuadro dibujada a mano** (`IMAGINACION_CUADERNO` usa Freestyle + sombreado crayola + papel cuadriculado/rayado y diagramas vectoriales).

---

## 8. Suite Narrativa y Cinematográfica v3.0 (IMPLEMENTADO Y VALIDADO)
Todos los recursos de v3.0 son **opcionales, reversibles y no destructivos** — un episodio que no los invoque conserva exactamente el aspecto oficial de `REALIDAD`.

- **21 Estilos Narrativos Alternativos (`personajes/estilos_narrativos.py` → [CATALOGO_ESTILOS_NARRATIVOS.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_ESTILOS_NARRATIVOS.md)):**
  - *Base:* `REALIDAD` (1080×1920, 30 fps, `AgX - Punchy`, `atardecer_cdmx`).
  - *Sueños y Pesadillas con reducción geométrica real y verificable (protegiendo ojos, pupilas, cejas, bocas, cabello, gorras y anclajes):* `SUENO_LEVE` (`-16.0%` tris, 540×960, 20 fps), `SUENO_RETRO` (`-30.1%` total / **`-40.1%` personajes**, 360×640, 15 fps nearest-neighbor), `SUENO_RETRO_EXTREMO` (`-36.5%` total / **`-55.0%` personajes**, 270×480, 10 fps nearest-neighbor) y `PESADILLA` (`-31.3%` total / **`-40.9%` personajes**, paleta morada/oscura, niebla vertical degradada suave, casas alargadas).
  - *Recuerdos:* `RECUERDO_RECIENTE`, `RECUERDO_INFANCIA`, `RECUERDO_ANTIGUO` (con marco 4:3 opcional), `RECUERDO_INCIERTO`.
  - *Imaginación, Fantasía y Géneros:* `IMAGINACION_CUADERNO` (cuaderno cuadriculado/rayado + crayola + Freestyle + garabatos), `FANTASIA_EPICA` (contrapicado heroico + rayos + cámara lenta + corte abrupto a realidad), `COMIC` (contornos, halftone, onomatopeyas, viñetas), `VIDEOJUEGO_RETRO` (pixelado + HUD de vidas/monedas/misión), `DETECTIVE_NOIR` (B&N + persianas + luz cenital + tablero de pistas), `TELENOVELA` (zoom dramático + reacciones encadenadas), `DOCUMENTAL` (cámara al hombro + entrevista + lower-third).
  - *Cámaras y Pantallas:* `CAMARA_SEGURIDAD` (CCTV fecha/hora/REC + baja fluidez), `CELULAR` (mano simulada + interfaz REC), `VIDEO_CASERO` (VHS/cinta familiar), `NOTICIERO` (banner *ÚLTIMA HORA* + ticker original sin logos reales) y `TRANSMISION_DEPORTIVA` (marcador, cronómetro y análisis táctico).
- **Lógica de Sueños (`estilos_narrativos.py`):** correr sin avanzar, deslizarse sin caminar, gravedad baja/flotar, saltos larguísimos, caminar en el aire, calle interminable, aparecer/desaparecer objetos, sustituir personajes en un corte, cambiar tamaño progresivo, casas flotando y paredes creciendo en pesadilla.
- **Realidades Temporales Anidables (`personajes/universos_temporales.py`):** pila de estados `RealidadTemporal` con recuperación garantizada ante excepciones (soporta anidar un recuerdo dentro de un sueño o imaginación dentro de un recuerdo sin modificar jamás `universo_canon.json`), clonación temporal de personajes (`duplicar_personaje`), cambios temporales de escala/vestuario/edificios/clima y registro auditable de excepciones narrativas.
- **Mundo Interior / Mente de los Personajes (`personajes/mundo_interior.py`):** `mente_sala_control` (sala de control con consola de 3 palancas, botones, pantalla gigante y copias mentales como `BRIAN_CONFIADO`, `BRIAN_MIEDOSO`, `BRIAN_FLOJO`, `BRIAN_HAMBRIENTO`) y `mente_vacia` (espacio minimalista con 1 sola idea o foco apagado).
- **HUD de Comedia y Efectos Temporales/Narrativos (`personajes/hud_comedia.py` + `personajes/fx_narrativos.py` → [CATALOGO_EFECTOS_COMEDIA.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_EFECTOS_COMEDIA.md)):**
  - 16 barras humorísticas con valores negativos y >100% (`Hambre`, `Sueño`, `Confianza`, `Inteligencia`, `Vergüenza`, `Miedo`, `Responsabilidad`, `Paciencia de Mamá`, `Probabilidad de Regaño`, `Probabilidad de Salir a Jugar`, `Credibilidad de Mentira`, `Dinero Disponible`, `Energía`, `Popularidad`, `Nivel de Preocupación`, `Capacidad de Improvisación`).
  - Paneles de misión (iniciada/completada/fallida), logros desbloqueados, inventario/monedas, pantalla de celular con mensajes/llamadas en español, flechas/anotaciones y minimapa de *Colonia San Judas del Sur*.
  - Efectos temporales y narrativos: congelamiento con etiqueta, cámara lenta/rápida, rebobinado con indicador `<< REW`, repetición instantánea, tarjetas narrativas (`3 MINUTOS DESPUÉS`, `LO QUE REALMENTE PASÓ`) y pantalla dividida (`EXPECTATIVA` vs `REALIDAD`, versiones encontradas).
- **40 Cámaras Especiales (`personajes/camaras_especiales.py` → [CATALOGO_CAMARAS_ESPECIALES.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_CAMARAS_ESPECIALES.md)):** POV (`pov_brian`, `pov_kevin`, `pov_adulto`, `pov_solovino`), contenedores (`interior_refrigerador`, `interior_mochila`, `interior_automovil`), espía/observación (`detras_de_puerta`, `desde_ventana`, `escondida_pared`), cinematográficas (`orbital`, `acercamiento_dramatico`, `zoom_comico_repentino`, `contrapicado_heroico`, `picado_vulnerabilidad`, `transferencia_enfoque`, `revelacion_oculto`), videojuego (`videojuego_lateral`, `isometrica`), seguimiento y más — todas compatibles con `validar_camaras.py` mediante excepciones narrativas explícitas y auditables.
- **29 Transiciones Narrativas (`personajes/transiciones_narrativas.py` → [CATALOGO_TRANSICIONES.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_TRANSICIONES.md)):** corte directo, corte abrupto cómico, fundidos, barridos, parpadeo, cerrar ojos, entrada/salida de sueño, pesadilla, pensamiento, flashback, dibujo, videojuego, página de cómic, rebobinado, cambio de canal, pantalla dividida y cambio de versión — integradas en `produccion_larga.py`.
- **Guiones Declarativos JSON (`personajes/guion_declarativo.py` → [GUIA_FORMATO_GUIONES.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/GUIA_FORMATO_GUIONES.md)):** formato estructurado de episodios que valida automáticamente personajes, escenarios, estilos, cámaras, transiciones, vestuario y actuaciones antes de renderizar.

---

## 9. Escenarios, Cámaras, Clima, Calidad Visual y Pipeline Largo
- **Interiores modulares con paredes ocultables (`personajes/interiores_modulares.py` — IMPLEMENTADO):** `interior_tortilleria`, `interior_casa_brian_sala_cocina`, `interior_la_guadalupana` *(con puerta batiente animable, estantes con productos, libreta de fiado y vitroleros)*, `interior_salon_clases` (*Escuela Primaria Rosario Castellanos*), `interior_habitacion_brian`, `interior_habitacion_ximena`, `interior_casa_kevin`, `interior_papeleria`, `interior_estetica_karen`, `interior_taller_bicicletas`.
- **Presets y composición vertical `9:16` (`personajes/camaras_preset.py` — IMPLEMENTADO):** 10 presets base (`plano_abierto`, `plano_medio`, `primer_plano`, `sobre_hombro`, `reaccion`, `dos_personajes`, `altura_brian`, `altura_adulto`, `establecimiento`, `mirada_camara`) + `make_framing_camera()` con 7 variantes para distintas estaturas y `look_room` (`conversacion_dos`, `nino_adulto`, `mostrador_dos`, `reaccion_cercana`, `cuarta_pared`, `seguimiento_caminata`, `grupo_tres_mas`). Priorizar planos medios y primeros planos en conversaciones/reacciones (`22–42 mm`, márgenes `250 px` arriba / `400 px` abajo).
- **Control de calidad automático (`validar_camaras.py` + `escena_produccion.py` — IMPLEMENTADO):**
  - Validador preventivo de cámaras: bloquea renders si detecta cámara dentro de sólidos, obstrucción de vista, grafitis/texturas demasiado cerca, personajes fuera de cuadro o colisión en movimiento de cámara.
  - Validador de continuidad entre tomas (`RegistroContinuidad`): rastrea posición, escala, vestimenta, props sostenidos, expresión, mirada, ubicación, horario y clima.
  - Iluminación auxiliar discreta de personajes (`setup_char_lighting` / `aim_char_lighting`) + auditoría no destructiva de materiales/ojos/grafitis (`auditar_materiales_y_grafitis`).
  - Movimiento ambiental discreto activable/desactivable (`animar_ambiente_discreto`: papel picado, árboles, pájaros, Cablebús, tráfico lejano, perro caminando, vecinos/vendedores).
- **Horarios y clima no destructivos (`personajes/ambiente_modular.py` — IMPLEMENTADO):** `manana`, `mediodia`, `tarde`, `atardecer`, `noche` + `despejado`, `lluvia`, `nublado`, `dia_de_muertos`, `navidad`, `primavera_jacarandas`, `papel_picado`.
- **Audio:** Diálogo como protagonista + Rhubarb lip-sync + Faster-Whisper karaoke + ambientes/SFX separados (**sin música de fondo por ahora**; voces definitivas CDMX listas para integrarse en la siguiente etapa).
- **Producción larga reanudable (`personajes/produccion_larga.py` — IMPLEMENTADO):** render por toma/escena independiente, reanudación automática, modo borrador/animatic, puerta `validate_before_render` y ensamblado final vía FFmpeg.

---

## 10. Recursos Planeados (Pendientes) y Historial de Versiones
- **Pendientes / planeados:** grabación e integración de voces definitivas CDMX (`assets/voces_ref/` + `voces_cast.json`, infraestructura multi-hablante y censura ya listas en `preparacion_voces_v4.py`), música de fondo opcional, modelos 3D de familiares solo mencionados y posible rótulo visible *"Avenida San Judas"*.
- **Cambios en v4.0 (Universo de Comedia Irreverente, Sátira Mexicana y Producción Narrativa):** respaldo pre-v4 (`_backups/v3.0_pre_expansion_v4/`, 88 archivos), dirección creativa de sátira/humor irreverente (`BIBLIA_HUMOR_Y_SATIRA.md`), base de datos de **34 personalidades × 48 campos** (`PERSONALIDADES_PERSONAJES.json` + `personalidades.py`), relaciones y continuidad en 3 modos (`RELACIONES_PERSONAJES.json`, `CONTINUIDAD_EPISODIOS.json`), **24 outfits de referencia modulares** con estampados procedurales + 4 cotidianas extra (`vestuario_v4.py` + `CATALOGO_VESTUARIO.json` + 8 hojas de contacto), **10 personajes secundarios satíricos** (`build_satiricos_10.py`), **generador de incidentales de 17 roles sin clones** (`generador_incidentales.py`), **72 escenarios modulares bajo demanda** (`escenarios_v4.py`), **20 vehículos urbanos interactivos** con puerta/ruedas/luces/pasajeros (`transporte_v4.py`), **57 props calibrados** (`props_v4.py`), **+50 actuaciones irreverentes y humor físico** (**133 totales** en `biblioteca_actuacion.py`), **chistes de corte reversibles** (`cutaways_comedia.py`), **13 gags de fondo persistentes** (`gags_fondo.py`), **sátira gráfica mexicana dinámica** (`satira_grafica.py`), **ruptura de la cuarta pared** (`cuarta_pared.py`), **ritmo cómico programable** (`ritmo_comico.py`), **preparación de voces multi-hablante y censura opcional** (`preparacion_voces_v4.py`), **guiones declarativos v4.0** (`guion_declarativo.py`) y 6 suites de validación visual (`K`, `L`, `M`, `N`, `O`, `P`).
- **Cambios en v3.0 (Expansión Narrativa y Cinematográfica):** respaldo completo pre-v3 (`_backups/v2.3_pre_expansion_v3/`), `universos_temporales.py`, `estilos_narrativos.py` (21 modos visuales + LOD real hasta `-55%` + lógica de sueños), `fx_comedia.py` (17 FX 3D), `fx_narrativos.py`, `mundo_interior.py`, `hud_comedia.py`, `camaras_especiales.py` (40 cámaras), `transiciones_narrativas.py` (29 transiciones), `biblioteca_actuacion.py` (83 actuaciones), `guion_declarativo.py` y pruebas G, H, I y J (`MAE = 0.0149/255`).
- **Cambios en v2.1 (cierre de actuación y calidad visual):** reposo orgánico discreto, 7 perfiles de personalidad corporal, sistema de miradas 3D sin bizquera, reacciones secuenciales de oyentes, transiciones suaves con anticipación/recuperación, contacto de pies con el suelo y caminata sin patinaje, 10 poses de agarre calibradas, anclajes de mobiliario y puerta batiente en *La Guadalupana*, iluminación auxiliar discreta de personajes, auditoría de materiales/ojos/grafitis, movimiento ambiental discreto, composición vertical por estaturas (`make_framing_camera`), validador preventivo de cámaras (`validar_camaras.py`), validador de continuidad (`RegistroContinuidad`) y 16 actuaciones cinematográficas completas validadas en Prueba F.
- **Cambios en v2.2 (auditoría 360° de modelos, cabello y accesorios):** módulo `personajes/cabeza_accesorios.py` integrado en todos los generadores originales (gorras completas de 6 paneles con copa, botón, broche trasero y visera curva; gorro tejido de El Flaco; sombrero moldeado de Don Chepe; lentes con varillas apoyadas en orejas; cabello envolvente 360° completo en los 24 personajes + peinado completo debajo de gorras con `set_headwear_visible()`), parentesco completo de cabeza en `rig_vivo.py`, colas articuladas en Tyson y La Princesa, catálogo visual oficial en `catalogo_personajes/`, 9 lineups oficiales a escala real y 3 showcases 360° (`showcase_personajes_360.mp4`, `showcase_animales_360.mp4`, `showcase_variantes_ropa.mp4`).
- **Cambios en v2.3 (mangas, variedad de ropa, jerseys por equipo y uniformes CDMX):** nuevo módulo `personajes/ropa_y_mangas.py` integrado en `rig_vivo.py` y todos los constructores base (mangas cortas/abombadas/3-4/largas articuladas con codos, pantalones largos/faldas/cárdigan/chamarra/camisas de botones/polos), `variantes_ropa.py` v2 con uniformes auténticos de Secundaria Diurna CDMX (suéter verde + pantalón/falda gris) y CONALEP, jerseys oficiales Liga MX acordes al equipo de cada personaje (`América`, `Pumas`, `Cruz Azul`, `Santos`, `Chivas`, `Toluca`), ocultamiento automático de mochilas/mariconeras/bolsas/cadenas/mandiles/gorras en pijama, y regeneración de lineups + `showcase_variantes_ropa.mp4`.
