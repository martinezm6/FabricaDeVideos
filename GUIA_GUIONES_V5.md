# GUÍA DEFINITIVA DE GUIONES DECLARATIVOS — EL BRIAN V5.0

Esta guía describe exactamente cómo debe escribir un guion en formato JSON cualquier IA guionista o persona para que el motor universal `producir_episodio.py` lo convierta automáticamente en un video 3D terminado **sin escribir código Python por episodio**.

> **Compatibilidad garantizada:** Todos los guiones escritos bajo el formato v4 (incluido `ejemplo_guion_v4.json`) compilan y se producen directamente sin modificaciones.

---

## 1. Estructura raíz del episodio

| Campo | Tipo | Obligatorio | Valor por defecto | Descripción |
|---|---|---|---|---|
| `episodio_id` | `string` | Sí | — | Identificador único del episodio (p. ej. `"EP001_LA_TANDA"`). Define la carpeta en `producciones/<episodio_id>/`. |
| `titulo` | `string` | Sí | — | Título visible del episodio (soporta acentos, `ñ`, `¿¡`). |
| `tomas` | `array<Toma>` | Sí | — | Lista ordenada de tomas (mínimo 1). |
| `tipo_continuidad` | `enum` | No | `"AUTOCONCLUSIVO"` | `"AUTOCONCLUSIVO"`, `"CONTINUIDAD_PARCIAL"` o `"CONTINUIDAD_TOTAL"`. |
| `sinopsis` | `string` | No | `""` | Resumen breve del episodio. |
| `consecuencias_permanentes` | `array<string>` | No | `[]` | Consecuencias candidatas (solo se aplican al canon mediante `--confirm-canon`). |
| `censura_subtitulos` | `enum` | No | `"sin_censura"` | `"sin_censura"`, `"parcial"`, `"asteriscos"`, `"pitido_visual"`. |
| `fps` | `integer` | No | `30` | Fotogramas por segundo (estándar oficial `30`). |
| `semilla` | `integer` | No | hash de `episodio_id` | Semilla determinista para reacciones de oyentes y generación de incidentales. |
| `referencias_temporales_externas` | `object` | No | `{}` | Mapa opcional `{dialogo_id: duracion_segundos}` proveniente de grabaciones externas. |

---

## 2. Estructura de cada Toma (`tomas[i]`)

### 2.1 Campos obligatorios
- `id` (`string`, único en el episodio): p. ej. `"T01_AV_PLAN"`.
- `duracion_segundos` (`number > 0`): duración nominal en segundos.
- `escenario` (`string`): ID exacto registrado en `RECURSOS_GUIONISTA_V5.json` (`91` escenarios: 6 zonas de Colonia, 10 interiores modulares, 2 mente interior, 1 estudio neutro, 72 escenarios v4).

### 2.2 Campos opcionales y valores por defecto
- `estilo` (`string`, defecto `"REALIDAD"`): uno de los **21 estilos narrativos** (`REALIDAD`, `SUENO_LEVE`, `SUENO_RETRO`, `SUENO_RETRO_EXTREMO`, `PESADILLA`, `RECUERDO_RECIENTE`, `RECUERDO_INFANCIA`, `RECUERDO_ANTIGUO`, `RECUERDO_INCIERTO`, `IMAGINACION_CUADERNO`, `FANTASIA_EPICA`, `COMIC`, `VIDEOJUEGO_RETRO`, `DETECTIVE_NOIR`, `TELENOVELA`, `DOCUMENTAL`, `CAMARA_SEGURIDAD`, `CELULAR`, `VIDEO_CASERO`, `NOTICIERO`, `TRANSMISION_DEPORTIVA`).
- `hora` (`enum`, defecto `"atardecer"`): `"manana"`, `"mediodia"`, `"tarde"`, `"atardecer"`, `"noche"`.
- `clima` (`enum`, defecto `"despejado"`): `"despejado"`, `"lluvia"`, `"nublado"`, `"dia_de_muertos"`, `"navidad"`, `"primavera_jacarandas"`, `"papel_picado"`.
- `camara` (`string` o `object`, defecto `"AUTO"`): cualquiera de las **58 cámaras** (`"AUTO"`, 10 `PRESETS`, 7 `FRAMING_VARIANTS`, 40 `SPECIAL_CAMERA_PRESETS`). Como objeto admite:
  ```json
  {
    "tipo": "contrapicado_heroico",
    "objetivo": "ElBrian",
    "lente": 24,
    "distancia": 3.4,
    "angulo_yaw": null,
    "altura_offset": 0.0,
    "look_room": 0.15,
    "excepciones": []
  }
  ```
  - **`angulo_yaw`** (`number | null`, defecto `null`, unidad: **radianes**): ángulo azimutal opcional desde el cual se coloca la cámara alrededor del sujeto/escena, alineado con la convención de `yaw` del motor (`0.0` = cámara en `-Y` mirando hacia `+Y`; `3.1416` / `π` = cámara en `+Y` mirando hacia `-Y`; `+1.5708` / `+π/2` = cámara en `+X` mirando hacia `-X`; `-1.5708` / `-π/2` = cámara en `-X` mirando hacia `+X`). Si es `null`, el motor resuelve la orientación automáticamente según el escenario y la orientación real del sujeto enfocado (evitando filmar espaldas en planos cerrados/reacción sin romper el eje de 180°). En presets cerrados/reacción (`reaccion`, `reaccion_cercana`, `primer_plano`, `mirada_camara`, `cuarta_pared`, `camara_entrevista`, `plano_detalle_ojos`, `plano_detalle_manos`), si `objetivo` se omite y hay varios personajes, el motor enfoca automáticamente al protagonista de la reacción.
- `personajes` (`array`): cada elemento puede ser un ID string o un objeto:
  ```json
  {
    "id": "ElBrian",
    "pos": "banqueta_norte_centro",
    "mirada": "ElKevin",
    "yaw": null,
    "sentado": false,
    "escala": null,
    "vehiculo": null,
    "asiento_idx": 0
  }
  ```
  *IDs válidos:* 24 humanos canon, 10 satíricos v4, 6 animales cuadrúpedos o incidentales paramétricos con formato `Inc_<rol>_<numero>` (ej. `"Inc_reportero_1"`).
- `vestuario` (`object {char_id: outfit_id}`, defecto `{}`):
  - Variantes universales (solo humanos): `"base"`, `"uniforme_escolar"`, `"uniforme_conalep"`, `"deportivo"`, `"pijama"`, `"invierno"`, `"fiesta"`, `"jersey"`, `"trabajo"`, `"ropa_casa"`, `"lluvia"`, `"elegante"`, `"disfraz_superheroe"`.
  - Outfits de referencia exclusivos (24): `bryan_01..04` (solo `ElBrian`), `kevin_01..04` (solo `ElKevin`), `valeria_01..04` (solo `LaValeria`), `yuli_01..04` (solo `LaYuli`), `mike_01..02` (solo `ElMike`), `guero_01..02` (solo `ElGuero`), `ximena_01..02` (solo `Ximena`), `chayo_01..02` (solo `LaChayo`).
  - **Restricción estricta:** asignar un outfit exclusivo a otro personaje o ropa humana a un animal genera error `INCOMPATIBLE_OUTFIT`.
- `props` (`array`):
  ```json
  {"id": "refresco", "instancia_id": "soda_01", "portador": "DonaLety", "mano": "hand_R"}
  ```
  - Si `portador` es `null`, se apoya en `pos`/`superficie` (p. ej. `"superficie_mostrador"`).
  - Dos props en la misma persona y misma mano (`hand_R` o `hand_L`) generan error `PROP_HAND_CONFLICT`.
- `transferencias_props` (`array`):
  ```json
  {"prop_id": "refresco", "instancia_id": "soda_01", "de": "DonaLety", "a": "ElBrian", "mano": "hand_R", "tiempo_s": 3.0}
  ```
  Permite pasar un objeto de mano a mostrador (`"a": "superficie_mostrador"`), de mostrador a mano o entre personajes; la continuidad automática conserva el nuevo portador en las tomas siguientes.
- `movimientos` (`array`):
  ```json
  {"personaje": "ElBrian", "tipo": "caminar", "de": "puerta_umbral", "a": "cliente_mostrador_1", "inicio_s": 0.2, "fin_s": 2.4, "puerta": "guad_door_pivot", "yaw_final": 2.45}
  ```
  Tipos: `"caminar"`, `"correr"`, `"entrar"`, `"salir"`, `"deslizar"`, `"girar"`.
- `acciones` (`array`):
  ```json
  {"personaje": "ElBrian", "accion": "explicar_idea", "inicio_s": 0.0, "fin_s": 4.5, "intensidad": 1.0, "direccion": 0.0, "prioridad": 10, "transicion_pose": "smooth"}
  ```
  - `inicio_s` y `fin_s` **deben** estar dentro de `[0, duracion_segundos]` y cumplir `fin_s >= inicio_s`.
  - Si un personaje no tiene acción explícita mientras otro habla, el motor activa automáticamente reacciones de oyente según `PERSONALIDADES_PERSONAJES.json`.
  - Las acciones de cuarta pared (`camara_post_estupidez`, `mirar_camara`, `mirar_camara_cine`, `mirar_camara_ayuda`, `mirar_camara_decepcionado`, `mirar_camara_mentira`) giran automáticamente cuerpo y pupilas hacia la cámara activa.
- `cambios_mirada` (`array`): `[{"personaje": "ElBrian", "mirada": "camara", "tiempo_s": 3.0}]`.
- `dialogos` (`array`, solo referencia narrativa/temporal — **no genera audio**):
  ```json
  {"id": "T01_D01", "personaje": "ElBrian", "inicio_s": 0.4, "modo": "presumido", "texto": "Mira Kevin...", "intencion": "convencer", "emocion": "orgullo", "pausa_despues_s": 0.2, "interrumpe": false}
  ```
- `realidad_temporal` (`object | null`):
  ```json
  {"accion": "aislada", "tipo": "cutaway", "nombre": "fantasia_brian", "revertir_al_salir": true}
  ```
  - `accion`: `"aislada"` (entra y revierte en la misma toma), `"entrar"` (abre realidad multinivel), `"mantener"`, `"salir"` (cierra la realidad activa; intentar salir sin realidad abierta produce error `EXIT_NONEXISTENT_REALITY`).
- `hud` (`object | null`): soporta `stats` (acepta negativos y `>100`, p. ej. `195` y `-20`), `mission`, `inventory`, `achievement`, `phone`, `minimap`.
- `fx_comedia` (`array`): 23 FX 3D (`gota_sudor`, `signo_exclamacion`, `triple_interrogacion`, `lineas_sorpresa`, `temblor_comico`, `sonrojo`, etc.).
- `efectos_temporales` (`array`): `congelamiento`, `camara_lenta`, `camara_rapida`, `rebobinado`, `repeticion`, `etiqueta_narrativa`.
- `cuarta_pared` (`array`): `modo_malla`, `revelar_estudio`, `senalar_subtitulo`, `senalar_hud`.
- `satira_grafica` (`object | array`): `lona_3d`, `periodico`, `grafica`, `red_social`, `boleta`.
- `gags_fondo` (`array`): 13 IDs registrados (`GAG_01_ESTACIONANDO`, `GAG_05_BACHE_CRECIENTE`, `GAG_06_OBRA_ABANDONADA` y `GAG_09_DONA_CUBETAS` generan geometría 3D real; los otros 9 son registro de estado lógico).
- `ritmo_comico` (`string | null`): 10 beats (`silencio_post_remate`, `pausa_incomoda`, etc.).
- `transicion_entrada` / `transicion_salida` (`string`, defecto `"corte_directo"`): cualquiera de las **29 transiciones**. Si la salida de una toma y la entrada de la siguiente coinciden, se deduplican automáticamente y quedan contenidas dentro de la duración exacta del episodio.

---

## 3. Prioridades de las 6 capas de animación

1. **Capa 1 — Reposo orgánico:** respiración, balanceo de peso, parpadeo automático (calibrado por personalidad).
2. **Capa 2 — Locomoción:** trayectorias `movimientos`, contacto real con el suelo y apertura de puertas.
3. **Capa 3 — Postura principal y gestos:** acciones explícitas del JSON (gana mayor `prioridad`) > hablante automático > oyente automático.
4. **Capa 4 — Manipulación de objetos:** preserva automáticamente la pose de agarre del brazo que sostiene un prop (`hand_R`/`hand_L`) y anima las transferencias sin clipping.
5. **Capa 5 — Cabeza y miradas:** cuarta pared > transferencia de prop > `cambios_mirada` > `accion.mirada` > `personaje.mirada` > hablante activo.
6. **Capa 6 — Expresión, cejas y boca:** boca en reposo `"X"` salvo que existan `fonemas` externos.

---

## 4. Ejemplos válidos vs. ejemplos inválidos

### Ejemplos válidos incluidos en el proyecto
- `TRANSFERENCIA_GUIONISTA_V4/ejemplo_guion_v4.json` (retrocompatibilidad v4 íntegra).
- `EJEMPLO_EPISODIO_COMPLETO_V5.json` (plan, cutaway, HUD extremo, sátira, cuarta pared).
- `EJEMPLO_INTERACCION_OBJETOS.json` (mostrador, transferencia de refresco, herencia entre tomas).
- `EJEMPLO_REALIDADES_TEMPORALES.json` (realidad anidada: Realidad → Sueño → Pesadilla → Sueño → Realidad).

### Ejemplos inválidos (rechazados automáticamente con ruta JSON y sugerencias)
- Personaje inexistente: `{"id": "ElGoku"}` → `UNKNOWN_CHARACTER`.
- Vestuario incompatible: `"ElKevin": "bryan_01"` o `"Tyson_Pitbull": "pijama"` → `INCOMPATIBLE_OUTFIT`.
- Acción fuera de rango: `duracion_segundos: 4.0` con `fin_s: 6.5` → `ACTION_OUT_OF_RANGE`.
- Dos objetos en misma mano: `refresco` y `celular` ambos en `ElBrian` (`hand_R`) → `PROP_HAND_CONFLICT`.
- Dos personajes en la misma posición sin excepción: ambos en `"izquierda"` → `OVERLAPPING_CHARACTERS`.
- Salir de realidad no abierta: `{"accion": "salir", "nombre": "sueno"}` en toma 1 → `EXIT_NONEXISTENT_REALITY`.
- Código embebido: `"python": "import os"` → `ARBITRARY_CODE_FORBIDDEN`.

---

## 5. Qué está totalmente automatizado vs. qué requiere intervención manual

### Totalmente automatizado en V5.0
- Validación estricta de esquema, recursos, intervalos, conflictos de mano y pila de realidades.
- Cálculo de línea temporal en frames exactos, handles de transición y `timeline_dialogos.json`.
- Construcción independiente por toma, posicionamiento semántico, vestuario, props y transferencias.
- Actuación de hablantes y oyentes guiada por `PERSONALIDADES_PERSONAJES.json`.
- Cámara `AUTO` y 57 presets con validación multi-frame y recuperación automática de hasta 7 pasos.
- Render reanudable por toma y por frame, caché SHA-256 selectiva, postproceso de 21 estilos, HUD, ensamblaje sin audio y control de calidad automático con hoja de contacto.

### Requiere intervención o desarrollo adicional
- **Audio, voces, música y SFX:** separados intencionalmente; se integrarán usando `timeline_dialogos.json`.
- **39 escenarios v4 de plantilla genérica:** ejecutables automáticamente, pero si alguno es locación protagónica recurrente conviene detallarlo en `escenarios_v4.py`.
- **9 gags de fondo solo lógicos:** activan estado en catálogo pero aún no tienen geometría 3D propia (los 4 con visual 3D real son `GAG_01`, `GAG_05`, `GAG_06`, `GAG_09`).
- **Coreografías físicas complejas personalizadas** (p. ej. acrobacias múltiples o interacción con manos de dedos individuales): fuera del alcance del rig de manoplas low-poly.
