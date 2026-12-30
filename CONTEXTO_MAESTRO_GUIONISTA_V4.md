# CONTEXTO MAESTRO PARA LA IA GUIONISTA — SERIE ANIMADA 3D "EL BRIAN" (VERSIÓN 4.0)

> **Documento autosuficiente de transferencia técnica y narrativa.**  
> **Fecha de compilación y auditoría final:** 29 de diciembre de 2026  
> **Propósito:** Permitir a la IA guionista conocer exhaustivamente todo lo que ya está construido, disponible, validado y limitado en el estudio de producción 3D de **El Brian** (`C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\`), para escribir episodios oficiales 100% compatibles con nuestro pipeline en Blender 5.3.1 sin depender de conversaciones anteriores.
>
> **Regla de lectura:** Este documento distingue estrictamente entre lo **OFICIAL**, lo **PROPUESTO** y las **LIMITACIONES REALES**. Todo identificador técnico entre `` `backticks` `` existe literalmente en el código fuente del estudio.

---

## TABLA DE CONTENIDO
1. [Universo Oficial](#1-universo-oficial)
2. [Ficha Completa de Todos los Personajes (24 Canon + 10 Satíricos + 6 Animales + 17 Incidentales)](#2-ficha-completa-de-todos-los-personajes)
3. [Catálogo Técnico Completo (Todos los Identificadores Reales)](#3-catálogo-técnico-completo)
4. [Formato Definitivo de Guion + Ejemplo Funcional Validado](#4-formato-definitivo-de-guion)
5. [Limitaciones Reales (Honestidad Absoluta)](#5-limitaciones-reales-honestidad-absoluta)
6. [Auditoría Final de la Expansión v4.0 (Post-11 Fases)](#6-auditoría-final-de-la-expansión-v40-post-11-fases)
7. [Material Visual Disponible para el Guionista](#7-material-visual-disponible-para-el-guionista)

---

## 1. UNIVERSO OFICIAL

### 1.1. Nombre, género y dirección creativa
- **Nombre de la serie:** **El Brian** *(alias coloquial en vestuario: "Brayan"; identificador técnico canónico: `ElBrian`)*.
- **Género y tono (Dirección Creativa v4.0):** Comedia animada 3D irreverente y sátira mexicana ambientada en un barrio popular de la Ciudad de México. Contrasta la estética caricaturesca inocente de los personajes con diálogos afilados, sátira social, política, cultural y económica, humor absurdo, humor negro, humor incómodo, sarcasmo, ironía, groserías naturales del español mexicano, situaciones cotidianas que escalan a niveles ridículos, rupturas de la cuarta pared, chistes meta sobre la propia producción, finales abruptos o anticlimáticos e historias **sin obligación de moraleja**.
- **Referencias narrativas generales:** Mecanismos de sátira de *South Park*, *Family Guy*, *Los Simpson* y la comedia ácida mexicana, utilizando personajes, partidos políticos ficticios (`MPT`, `PBC`, `PFA`), medios (*El Chismoso del Sur*) y diseños **100% originales**.
- **Reglas creativas obligatorias:**
  1. La apariencia infantil de los menores se mantiene apropiada a su edad; la irreverencia surge de los diálogos, decisiones ridículas, mentiras, manipulaciones y sátira.
  2. No usar rasgos físicos de los personajes como el motivo principal de las bromas ni convertir problemas de adicción en el atractivo cómico.
  3. No convertir automáticamente a los protagonistas en ejemplos de buena conducta ni forzar moralejas al final.
- **Duración de episodios (variable, sin límite de 1 minuto):**
  - Cortos / Reels: `30–65 s`
  - Medianos: `2–3 min`
  - Largos / Especiales / Multiparte: `5–10+ min` (renderizados por toma/escena independiente vía `produccion_larga.py`).
  - Los ganchos iniciales y CTAs finales son **opcionales** (se usan solo cuando benefician al episodio). No acelerar diálogos artificialmente.

### 1.2. Identidad visual inalterable
- **Estética:** 3D low-poly / mid-poly facetada con bordes suavemente biselados (`bevel`), proporciones caricaturescas, cabezas grandes, ojos blancos grandes con pupilas negras redondas móviles independientes (paralelas, sin bizquera), chapetes, cabello rígido envolvente 360° con peinado completo debajo de gorras, y manos tipo manopla low-poly (sin dedos individuales articulados).
- **Motor y color:** Blender 5.3.1 / EEVEE Next, `AgX - Punchy`, compositor `atardecer_cdmx`, bloom sutil (`0.22`), viñeta ligera (`0.14`), desenfoque suave de fondo, motion blur (`shutter=0.45`), lentes habituales `22–42 mm`.
- **Formato oficial de episodios:** Vertical `9:16`, `1080 × 1920 px`, `30 fps`. *(El formato `1920 × 1080` se usa solo en showcases de auditoría).*
- **Zonas seguras de subtítulos/texto (en `1080×1920`):** Libre de texto importante en los `250 px` superiores y `400 px` inferiores (`y = 250..1520`).

### 1.3. Descripción de la colonia y distribución geográfica
- **Nombre oficial:** **Colonia San Judas del Sur** (CDMX ficticia), implementada en `personajes/colonia_cdmx_v3.py` (`260 × 210 m`, `X ∈ [-130, +130]`, `Y ∈ [-105, +105]`).
- **Orografía y entorno 360°:** Rodeada de cerros verdes con arboledas de fresnos y jacarandas moradas. Al norte (`Y = +70` y `Y = +83`) sube una **ladera escalonada en 2 terrazas con calles reales y muro de contención sólido** con 24 casitas de colores, cruzada en lo alto (`Y = +72, Z = 19 m`) por una línea de **Cablebús**.
- **Urbanismo CDMX auténtico:** Calles de 2 carriles con pasos peatonales, banquetas angostas (`1.65 m`) segmentadas con guarnición amarilla limpia (corregida a cero traslapes/z-fighting), baches irregulares (`_irregular_poly`), grietas continuas, coladeras de fierro, parches de asfalto, topes amarillos, coches subidos a la banqueta, cubetas con cemento y bandera roja (malla hueca corregida sin flickering), garrafones apartando lugar, puestos callejeros, altar callejero, caseta telefónica, medidores CFE, postes con cables y pájaros posados, y papel picado.

### 1.4. Calles oficiales (9 vialidades)
| ID interno | Nombre visible | Eje / Posición | Ancho | Características |
|---|---|---|---:|---|
| `av_insurgentes` | Av. Insurgentes del Sur *(propuesta visible: "Avenida San Judas")* | E–O (`y = 0.0`) | `7.8 m` | Avenida comercial principal; donde viven Brian, Kevin, Doña Lety, Mike, Valeria, Santi, Yuli, Don Toño y Tío Beto. |
| `calle_zapata` | Calle Emiliano Zapata | E–O (`y = +32.0`) | `6.8 m` | Paralela norte; Don Chepe, Maestra Vero, acceso a la Cancha y a la Placita del Monumento. |
| `calle_16sept` | Calle 16 de Septiembre | E–O (`y = -32.0`) | `6.8 m` | Paralela sur; Plaza con Kiosco, comercios secundarios y enlace con Calle del Cerro. |
| `calle_madero` | Calle Francisco I. Madero | N–S (`x = -56.0`) | `6.8 m` | Poniente; viven La Chayo, Doña Meche, Abue Lupita y El Güero. |
| `calle_juarez` | Calle Benito Juárez | N–S (`x = 0.0`) | `6.8 m` | Eje central N–S; divide el tramo poniente (Brian/Kevin) del oriente (Mike/Valeria). |
| `calle_hidalgo` | Calle Miguel Hidalgo | N–S (`x = +56.0`) | `6.8 m` | Oriente; limita la Placita del Monumento. |
| `diagonal_san_judas_ne` | Diagonal San Judas | Diagonal `+26°` (centro `32, 48`) | `6.2 m` | Cuadrante noreste con lotes trapezoidales; forma la Placita Triangular del Monumento. |
| `calle_del_cerro_sw` | Calle del Cerro | Diagonal `-19°` (centro `-36, -48`) | `6.2 m` | Cuadrante suroeste con casas en ángulo. |
| `callejon_del_aguacate` | Callejón del Aguacate | N–S (`x = -26.0`, `y = 5.65..26.8`) | `4.0 m` | Callejón estrecho encerrado entre bardas altas sucias, 12 grafitis individuales, basura, baches, fogata en tambo (`y=16.8`) y *El Punto* con tenis colgados (`y=22.4`). |

### 1.5. Comercios y servicios de la colonia
1. **Abarrotes "La Guadalupana"** (`COMERCIO_AV01_204`, Av. Principal #204, Doña Lety) — *interior 3D implementado*.
2. **Tortillería "La Espiga"** (`COMERCIO_AV01_212`, Av. Principal #212, Don Toño) — *interior 3D implementado*.
3. **Papelería "El Estudiante"** (`COMERCIO_AV01_214`, Av. Principal #214, Señora Patricia) — *interior 3D implementado*.
4. **Estética Karen** (`COMERCIO_AV01_206`, Av. Principal #206, planta baja de la casa de Mike) — *interior 3D implementado*.
5. **Taller de Bicicletas "El Rayo"** (`COMERCIO_AV01_199`, Av. Principal #199, Tío Rafa) — *interior 3D implementado*.
6. **Pollería del Tío Beto** (`COMERCIO_AV01_222`, Av. Principal #222).
7. **Tlapalería** (`COMERCIO_AV01_210`, planta baja del departamento de La Yuli).
8. **Rótulos y giros visibles en fachada:** Farmacia, Tacos Don Beto, Ciber/Papelería, Vulcanizadora, Ferretería, Panadería, Lavandería, Purificadora, más puesto callejero de tacos (`-9, 4.75`), triciclo de tamales (`14.5, 4.65`), puesto de periódicos (`7.5, 4.75`), puesto de elotes y bici de tacos de canasta en la Placita del Monumento.
9. **Escuela:** *Escuela Primaria Rosario Castellanos* (`interior_salon_clases` + escenarios escolares en `escenarios_v4.py`).

### 1.6. Inventario oficial de las 94 viviendas y domicilios oficiales
- **Total oficial exacto (sin doble conteo):** **94 viviendas** registradas en `universo_canon.json`:
  - **70 edificios en cuadras principales:** `6` pudientes (revueltas entre casas populares), `51` medias/mixtas (vivienda + comercio) y `13` humildes (block/tabique, techo de lámina y varillas).
  - **24 viviendas en la ladera norte:** `LADERA_N1_01..12` y `LADERA_N2_01..12`.
- **Regla de continuidad:** Ningún personaje cambia de domicilio sin explicación narrativa explícita. Los 10 personajes satíricos v4 usan inmuebles disponibles o ubicaciones temporales sin modificar las 94 viviendas.

| ID Inmueble | Dirección | Coordenadas `(x, y)` | Habitantes / Comercio | Interior 3D |
|---|---|---|---|---|
| `CASA_AV01_205` | Av. Principal #205 | `(-14.0, 10.2)` | **Familia Ramírez López** (ElBrian, Mama, DonRicardo, Ximena, Tyson_Pitbull) | `interior_casa_brian_sala_cocina`, `interior_habitacion_brian`, `interior_habitacion_ximena` |
| `CASA_AV01_201` | Av. Principal #201 | `(-37.0, 10.2)` | **Familia Hernández** (ElKevin y sus papás) | `interior_casa_kevin` |
| `COMERCIO_AV01_199` | Av. Principal #199 | `(-47.0, 10.2)` | **Tío Rafa** — Taller de Bicis *El Rayo* | `interior_taller_bicicletas` |
| `COMERCIO_AV01_204` | Av. Principal #204 | `(-14.0, -10.2)` | **Doña Lety** — *La Guadalupana* (+ ElMicho) — **justo frente a Brian** | `interior_la_guadalupana` |
| `COMERCIO_AV01_206` | Av. Principal #206 | `(10.0, -10.2)` | **Familia Cruz** (ElMike, Carmen, Giovani) — *Estética Karen* | `interior_estetica_karen` |
| `COMERCIO_AV01_210` | Av. Principal #210 | `(19.5, -10.2)` | **La Yuli** (depto arriba de tlapalería) | *Sin interior propio* |
| `COMERCIO_AV01_212` | Av. Principal #212 | `(29.0, -10.2)` | **Don Toño** — Tortillería *La Espiga* | `interior_tortilleria` |
| `COMERCIO_AV01_214` | Av. Principal #214 | `(39.0, -10.2)` | **Señora Patricia** — Papelería *El Estudiante* | `interior_papeleria` |
| `CASA_AV01_215` | Av. Principal #215 | `(19.5, 10.2)` | **Valeria Ortiz** (+ Princesa_Chihuahua) — casa pudiente revuelta | *Exterior + `mansion_lujo` cutaway* |
| `CASA_AV01_217` | Av. Principal #217 | `(29.0, 10.2)` | **El Santi** (vecino inmediato de Valeria) | *Sin interior propio* |
| `COMERCIO_AV01_222` | Av. Principal #222 | `(47.0, -10.2)` | **Tío Beto ("El Pollero")** | *Sin interior propio* |
| `CASA_MAD_102` | Fco. I. Madero #102 | `(-46.0, 22.0)` | **Familia Mendoza** (LaChayo, 4 hermanos, LaManchitas) | *Sin interior propio* |
| `CASA_MAD_106` | Fco. I. Madero #106 | `(-36.0, 22.0)` | **Doña Meche** | *Sin interior propio* |
| `CASA_MAD_110` | Fco. I. Madero #110 | `(-46.0, 42.0)` | **Abue Lupita** | *Sin interior propio* |
| `CASA_MAD_118` | Fco. I. Madero #118 | `(-36.0, 42.0)` | **Familia Gómez** (ElGüero y sus papás) | *Sin interior propio* |
| `CASA_ZAP_108` | Emiliano Zapata #108 | `(-12.0, 22.0)` | **Don Chepe** | *Sin interior propio* |
| `CASA_ZAP_124` | Emiliano Zapata #124 | `(-12.0, 42.0)` | **Maestra Vero** | *Sin interior propio* |
| *Disponibles v4* | `#209, #219, #221, #223, #225, Madero #114, Zapata #112` | Ver fichas satíricos | `DonaCubetas`, `DonaConchita`, `BrandonFitness`, `ElRegio`, `ElNomadaDigital`, `ElLicenciado`, `DonEustaquio` | *Ubicaciones disponibles/temporales* |

### 1.7. Distancias aproximadas reales entre lugares clave (calculadas desde el mapa 3D)

| Origen | Destino | Distancia real (m) | Referencia narrativa |
|---|---|---:|---|
| Casa Brian (#205) | La Guadalupana (#204) | `~20.4 m` | Cruzar la avenida principal (~8–10 s caminando) |
| Casa Brian (#205) | Callejón del Aguacate | `~29.5 m` | Media cuadra al poniente (~12 s) |
| Casa Brian (#205) | Casa Kevin (#201) | `~23.0 m` | Misma acera poniente (~20 s) |
| Casa Brian (#205) | Casa Mike / Estética (#206) | `~31.5 m` | Cruzando Juárez hacia el oriente (~25 s) |
| Casa Brian (#205) | Casa Valeria (#215) | `~39.2 m` | Misma acera oriente (~28 s) |
| Casa Brian (#205) | Cancha de Fútbol Rápido | `~45.8 m` | Una cuadra al noreste (~30 s) |
| Casa Brian (#205) | Calle Madero (Chayo #102) | `~61.2 m` | Cuadra poniente hacia Zapata (~30 s) |
| Casa Brian (#205) | Tortillería Don Toño (#212) | `~64.3 m` | Acera sur hacia el oriente (~40 s) |
| Casa Brian (#205) | Plaza con Kiosco | `~40.7 m` | Al sureste por 16 de Septiembre (~45 s) |
| Casa Brian (#205) | Placita del Monumento | `~71.7 m` | Extremo noreste en Diagonal San Judas (~50 s) |
| Casa Valeria (#215) | Cancha de Fútbol Rápido | `~11.3 m` | Justo atrás de la manzana de Valeria (~10 s) |

### 1.8. Lugares de reunión habituales y escenarios permanentes vs temporales
- **Lugares de reunión habituales:**
  1. Banqueta frente a *La Guadalupana* y casa de Brian (`COLONIA_CALLE_BRIAN`, `COLONIA_GUADALUPANA`).
  2. *Cancha de Fútbol Rápido* (`COLONIA_CANCHA`) — retas de fútbol de Brian, Mike, Güero, Kevin y Chayo.
  3. *Placita Triangular del Monumento* (`COLONIA_PLACITA`) — elotes, tacos de canasta, chisme vespertino y reuniones vecinales.
  4. *Plaza con Kiosco* (`COLONIA_KIOSCO`) — eventos del barrio, ferias y discursos improvisados.
  5. *Callejón del Aguacate* (`COLONIA_CALLEJON`) — esquina fija de Don Beto, El Flaco, El Chuy y El Güicho alrededor de la fogata en tambo.
  6. *Escuela Primaria Rosario Castellanos* (`interior_salon_clases`) — 6° primaria (Brian, Chayo con Maestra Vero), 5° primaria (Kevin), 2° primaria (Ximena).
- **Escenarios permanentes (17 + Estudio):** 6 zonas de Colonia San Judas del Sur + 10 interiores cutaway (`interiores_modulares.py`) + `ESTUDIO_NEUTRO`.
- **Escenarios temporales / bajo demanda (74):** 2 espacios de mente (`mundo_interior.py`: `mente_sala_control`, `mente_vacia`) + 72 escenarios modulares (`escenarios_v4.py`, cargados y descargados sin tocar el canon).

---

## 2. FICHA COMPLETA DE TODOS LOS PERSONAJES

Total de personajes con nombre e identificador técnico en el estudio: **40 personajes** (**24 humanos canónicos + 10 humanos satíricos v4 + 6 animales**) + **17 roles de generador de incidentales sin clones**.

### 2.1. Los 24 Personajes Humanos Canónicos (Oficiales)

#### 1. Brian Ramírez López (`ElBrian`)
- **Identificador técnico exacto:** `ElBrian`
- **Nombre:** Brian Ramírez López
- **Apodo:** El Brian (alias Brayan)
- **Edad:** 12 años
- **Apariencia física:** Niño 12 años, escala 1.00, piel morena cálida, cabello negro con fleco corto bajo gorra roja de 6 paneles de lado/hacia atrás, ojos grandes con pupilas móviles y chapetes, playera blanca manga corta, cangurera/mariconera negra cruzada, shorts de mezclilla azul y tenis rojos con suela blanca.
- **Personalidad:** **Principal:** Hocicón, presumido, oportunista y mentiroso improvisado. **Secundaria:** Dramático, ingenioso para excusas, excesivamente confiado. Contradicciones: Se cree genio estratega pero cae en trampas de primaria, Presume calle pero le corre a una chihuahua. [Métricas 1–10: Int. práctica 68, Int. académica 34, Confianza 96, Paciencia 22, Impulsividad 92, Ego 95, Responsabilidad 18, Sarcasmo 62, Competitividad 88, Mentira 74.]
- **Ocupación:** Estudiante 6° primaria / Emprendedor de estafas chiquitas
- **Familia:** Familia Ramírez López (Doña Rosaura, Don Ricardo, Ximena, Tyson)
- **Domicilio:** CASA_AV01_205
- **Relaciones:**  (amistad: Dupla principal: Brian propone locuras, Kevin las desarma con sarcasmo pero igual lo acompaña.) |  (conflicto_familiar: Hermanos: Ximena registra todas las mentiras de Brian en su libreta naranja y lo delata con evidencia.) |  (conflicto_familiar: Autoridad absoluta: Brian cambia de gallito a angelito en 0.2s ante Doña Rosaura.) |  (deuda: Doña Lety nunca le fía a Brian; le lee las intenciones en 0.3s.) |  (rivalidad: Competencia de ego y fútbol callejero; Mike nunca acepta perder.) |  (rivalidad: Choque de emprendimientos turbios: Chayo siempre se queda la caja.) |  (negocio: Brian intenta venderle 'experiencias auténticas' al triple de precio.) — Notas propias: Mejor amigo de Kevin, rivalidad con Mike/Güero, superado intelectualmente por Ximena, controlado por Rosaura y Lety
- **Amistades:** 
- **Enemistades / fricciones:** 
- **Virtudes:** Improvisación relámpago, Lealtad torpe con Kevin, Carisma barrial
- **Defectos:** Ego inflado, Cero sentido de consecuencias, Habla antes de pensar
- **Inseguridades:** Que noten que no trae ni un peso, Quedar mal frente a la cuadra (Miedos: La chancla y la mirada silenciosa de Doña Rosaura, Perder su gorra roja, La Princesa)
- **Motivaciones:** Aspiraciones: Volverse famoso o millonario sin trabajar, Ganarle una apuesta a todos. Obsesiones: Su gorra roja, Tener siempre la última palabra, Presumir planes maestros.
- **Forma de hablar:** Rápida, entonación chilanga exagerada y fanfarrona | Velocidad: rapida | Vocabulario: Chilango callejero de barrio popular CDMX | Nivel de groserías: alto/10 (insultos: Carrilla pesada, apodos inventados al vuelo, groserías chilangas naturales).
- **Muletillas:** Neta wey, Tú confía, Es pura estrategia, Ni que fuera pa' tanto
- **Forma de caminar:** Paso ancho con braceo confiado y barbilla levantada
- **Vestuario disponible:** Base (`Gorra roja, playera blanca, cangurera negra, shorts mezclilla, tenis rojos`); **Outfits exclusivos v4:** `bryan_01` (Sudadera Doodle + Jeans Desgarrados), `bryan_02` (Jersey Basquetbol Rojo + Gorra Atras), `bryan_03` (Conjunto Geometrico Multicolor + Capucha), `bryan_04` (Chamarra Blanca + Jeans Rotos + Gorra Blanca); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra roja completa desmontable, cangurera negra cruzada
- **Actuaciones particulares:** Postura: Erguida hacia atrás con manos en la cintura. Gestos recurrentes: Ajustarse la visera, Señalar con ambas manos al presumir, Encogerse cuando grita su mamá. Expresiones habituales: Sonrisa chueca, Incredulidad mirando a cámara, Pánico instantáneo. Al ser descubierto: Se queda congelado 0.6s, parpadea lento, mira a cámara y suelta una excusa aún peor.
- **Objetos personales:** Gorra roja, Cangurera negra, Tazos, Celular con pantalla estrellada
- **Posibilidades narrativas:** Estafas escolares, Retas imposibles, Sátira de emprendedores, Sueños retro delirantes
- **Chistes recurrentes:** Apostar su gorra, Mirar a cámara cuando su plan se derrumba, Fiado rechazado por Doña Lety
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 2. Kevin Hernández (`ElKevin`)
- **Identificador técnico exacto:** `ElKevin`
- **Nombre:** Kevin Hernández
- **Apodo:** El Kevin
- **Edad:** 11 años
- **Apariencia física:** Niño 11 años, escala 0.86, ligeramente más bajito y robusto, piel morena, cabello oscuro rizado corto bajo gorra azul, playera amarilla manga corta, shorts oscuros y tenis.
- **Personalidad:** **Principal:** Sarcástico, pesimista, observador y flojo. **Secundaria:** Burlón, realista cínico, leal por aburrimiento. Contradicciones: Sabe exactamente por qué el plan va a fracasar pero igual se apunta. [Métricas 1–10: Int. práctica 78, Int. académica 58, Confianza 54, Paciencia 72, Impulsividad 24, Ego 38, Responsabilidad 42, Sarcasmo 95, Competitividad 25, Mentira 55.]
- **Ocupación:** Estudiante 5° primaria / Cómplice renuente
- **Familia:** Familia Hernández (papás + Tío Rafa)
- **Domicilio:** CASA_AV01_201
- **Relaciones:** Contraste natural de Brian, sobrino de Tío Rafa, respeta a Ximena por lógica
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Detecta desastres antes que nadie, Humor seco letal, Calma bajo caos
- **Defectos:** Flojera crónica, Cero iniciativa, Sigue a Brian sabiendo que saldrá mal
- **Inseguridades:** Tener que correr o esforzarse físicamente (Miedos: Que lo involucren en pleitos donde haya que correr, Que lo regañe Doña Rosaura por culpa de Brian)
- **Motivaciones:** Aspiraciones: Dormir sin que nadie lo moleste, Comer gratis. Obsesiones: Señalar lo obvio con el mínimo esfuerzo, Ver fallar los planes de Brian.
- **Forma de hablar:** Pausada, plana, sarcástica, remates lapidarios | Velocidad: lenta | Vocabulario: Chilango seco, directo, económico en palabras | Nivel de groserías: medio_alto/10 (insultos: Insultos tranquilos y quirúrgicos dichos sin levantar la voz).
- **Muletillas:** Ya valió, Te dije, Qué hueva, Ajá, sí campeón
- **Forma de caminar:** Paso arrastrado, hombros caídos, manos cerca de los bolsillos
- **Vestuario disponible:** Base (`Gorra azul, playera amarilla, shorts oscuros`); **Outfits exclusivos v4:** `kevin_01` (Sudadera Camuflaje Azul/Rosa Tiburon), `kevin_02` (Conjunto Monograma Blanco y Negro), `kevin_03` (Conjunto Cafe Detalles Verde/Rojo), `kevin_04` (Conjunto Beige y Negro Monograma); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra azul completa desmontable
- **Actuaciones particulares:** Postura: Relajada y ligeramente encorvada. Gestos recurrentes: Brazos cruzados, Ladeo de cabeza, Mirada lateral de desprecio, Parpadeo lento. Expresiones habituales: Cansancio mental absoluto, Incredulidad seca, Vergüenza ajena. Al ser descubierto: Cruza los brazos, parpadea lento y señala a Brian sin mover un músculo.
- **Objetos personales:** Gorra azul, Mochila, Celular
- **Posibilidades narrativas:** Contrapunto satírico, Narrador cínico, Cutaways escépticos
- **Chistes recurrentes:** 'Te dije', Ver a cámara con cansancio existencial, Participar solo por aburrimiento
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 3. Mike Cruz (`ElMike`)
- **Identificador técnico exacto:** `ElMike`
- **Nombre:** Mike Cruz
- **Apodo:** El Mike
- **Edad:** 13 años
- **Apariencia física:** Chico 13 años, escala 1.12 (el más alto de los niños), piel muy oscura/afromexicana, cabello corto afro/fade facetado, jersey rayado rojo y blanco (Chivas) manga corta, shorts deportivos y tenis.
- **Personalidad:** **Principal:** Futbolista frustrado, extremadamente competitivo y mal perdedor. **Secundaria:** Presumido, dramático, inventor de excusas técnicas. Contradicciones: Juega en pavimento con baches pero da ruedas de prensa como crack europeo. [Métricas 1–10: Int. práctica 52, Int. académica 44, Confianza 94, Paciencia 18, Impulsividad 86, Ego 92, Responsabilidad 40, Sarcasmo 45, Competitividad 99, Mentira 62.]
- **Ocupación:** Estudiante 1° secundaria / 'Futbolista profesional en pausa'
- **Familia:** Familia Cruz (mamá Carmen en Estética Karen, hermano Giovani)
- **Domicilio:** COMERCIO_AV01_206
- **Relaciones:** Rival deportivo de Brian y Güero, vecino de Doña Lety
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Energía deportiva inagotable, Disciplina absurda para entrenar
- **Defectos:** No acepta una derrota jamás, Finge faltas hasta caminando, Ego de estrella mundial
- **Inseguridades:** Que le digan que juega mal, Que no lo elijan primero en la reta (Miedos: Una lesión imaginaria, Que le ganen con dos piedras de portería)
- **Motivaciones:** Aspiraciones: Debutar en primera división y dar entrevistas con micrófono. Obsesiones: El balón, los penales imaginarios y culpar al pasto/sol/viento.
- **Forma de hablar:** Intensa, llena de jerga de comentarista deportivo | Velocidad: rapida | Vocabulario: Comentarista futbolero mezclado con barrio CDMX | Nivel de groserías: medio_alto/10 (insultos: Insultos de tribuna de estadio y carrilla deportiva).
- **Muletillas:** ¡Era penal!, Fue el pavimento wey, Puro juego táctico, Yo ya me retiro
- **Forma de caminar:** Trote elástico y postura atlética alerta
- **Vestuario disponible:** Base (`Jersey rayado Chivas, shorts deportivos (base oficial)`); **Outfits exclusivos v4:** `mike_01` (Uniforme Futbol Verde #10 + Brazalete Capitan), `mike_02` (Conjunto Deportivo Verde Lineas Doradas + Silbato); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Balón desgastado, brazalete capitán y silbato (en variantes deportivas)
- **Actuaciones particulares:** Postura: Pecho afuera, rodillas listas para arrancar. Gestos recurrentes: Señalar al cielo al celebrar, Fingir calambre, Pedir VAR con las manos, Soplar silbato. Expresiones habituales: Euforia desmedida, Indignación arbitral, Determinación dramática. Al ser descubierto: Culpa al árbitro, al pavimento o anuncia su retiro dramático.
- **Objetos personales:** Balón desgastado, Brazalete de capitán, Silbato, Botella deportiva, Mochila de futbol
- **Posibilidades narrativas:** Fantasías mundialistas, Sátira deportiva, Retas en la cancha
- **Chistes recurrentes:** Fingir lesión por roce mínimo, Anunciar retiro cada semana, Dar entrevistas imaginarias
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 4. El Güero Gómez (`ElGuero`)
- **Identificador técnico exacto:** `ElGuero`
- **Nombre:** El Güero Gómez
- **Apodo:** El Güero
- **Edad:** 13 años
- **Apariencia física:** Chico 13 años, escala 1.10, piel clara con pecas/chapetes, cabello rubio alborotado, gorra naranja/clara opcional, jersey rayado verde y blanco (Santos Laguna) manga corta, pantalón/shorts de mezclilla y tenis.
- **Personalidad:** **Principal:** Inventor improvisado, curioso y distraído. **Secundaria:** Exageradamente optimista, obsesionado con tutoriales. Contradicciones: Confía ciegamente en su ingeniería aunque el aparato eche humo. [Métricas 1–10: Int. práctica 64, Int. académica 66, Confianza 88, Paciencia 55, Impulsividad 78, Ego 70, Responsabilidad 34, Sarcasmo 30, Competitividad 74, Mentira 45.]
- **Ocupación:** Estudiante 1° secundaria / Inventor de tutoriales
- **Familia:** Familia Gómez (papás Héctor y Silvia, cotorro)
- **Domicilio:** CASA_MAD_118
- **Relaciones:**  (amistad: Tío Rafa repara lo que el Güero desarma siguiendo tutoriales.) — Notas propias: Amigo de la pandilla, vecino de Chayo y Abue Lupita
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Creatividad desbordada, Entusiasmo genuino, Nunca se rinde
- **Defectos:** Siempre le sobran tornillos, Desarma cosas que sí servían, No mide riesgos eléctricos ni estructurales
- **Inseguridades:** Que su invento explote en silencio y nadie lo aplauda (Miedos: Que su papá vea la licuadora desarmada)
- **Motivaciones:** Aspiraciones: Construir el invento definitivo con cinta gris y cartón. Obsesiones: Cinta gris, tutoriales de internet y piezas recicladas.
- **Forma de hablar:** Acelerada con tecnicismos mal pronunciados y acento norteño-chilango | Velocidad: rapida | Vocabulario: Tutoriales de YouTube + modismos de Torreón/CDMX | Nivel de groserías: medio/10 (insultos: Burlas geek-barriales sin malicia).
- **Muletillas:** En el tutorial salía igualito, Esta pieza ni hacía falta, Con cinta gris queda, Ahorita arranca
- **Forma de caminar:** Paso brincado y distraído mirando objetos al caminar
- **Vestuario disponible:** Base (`Jersey rayado verde/blanco Santos Laguna (base oficial)`); **Outfits exclusivos v4:** `guero_01` (Playera Naranja Robot + Gorra Atras + Mezclilla Parches), `guero_02` (Camisa Cuadros Abierta + Cargo Beige + Lapiz); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra de trabajo/calle, lápiz y cinta gris
- **Actuaciones particulares:** Postura: Inclinado hacia adelante examinando cosas. Gestos recurrentes: Sostener cinta gris, Rascarse la cabeza con lápiz, Alejarse silbando de un aparato roto. Expresiones habituales: Asombro, Orgullo inventor, Pánico disimulado. Al ser descubierto: Mira la pieza sobrante en su mano, sonríe nervioso y dice que era peso extra.
- **Objetos personales:** Cinta gris, Caja de herramientas de juguete, Lápiz, Carrito modificado, Piezas recicladas
- **Posibilidades narrativas:** Inventos absurdos, Cutaways científicos, Sátira tech/DIY
- **Chistes recurrentes:** Sobran 4 tornillos, Arreglar una ventana con cinta gris, Escapar disimulado cuando algo hace corto
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 5. Ximena Ramírez López (`Ximena`)
- **Identificador técnico exacto:** `Ximena`
- **Nombre:** Ximena Ramírez López
- **Apodo:** Ximena
- **Edad:** 7 años
- **Apariencia física:** Niña 7 años, escala 0.69 (la más pequeña del elenco), piel morena, cabello oscuro recogido con pasadores/moñitos amarillos visibles en las sienes, playera turquesa con manga abombada, prenda inferior de mezclilla, tenis blancos con rosa.
- **Personalidad:** **Principal:** Inteligente, analítica y sarcástica. **Secundaria:** Observadora, impaciente, competitiva intelectualmente. Contradicciones: Tiene 7 años pero habla como auditora del SAT. [Métricas 1–10: Int. práctica 88, Int. académica 97, Confianza 90, Paciencia 28, Impulsividad 42, Ego 82, Responsabilidad 88, Sarcasmo 91, Competitividad 86, Mentira 38.]
- **Ocupación:** Estudiante 2° primaria / Fiscal doméstica
- **Familia:** Familia Ramírez López (hermana menor de Brian)
- **Domicilio:** CASA_AV01_205
- **Relaciones:** Némesis doméstica de Brian, aliada táctica de Doña Rosaura, respeta el cinismo de Kevin
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Memoria fotográfica para contradicciones, Lógica implacable, Más lista que varios adultos
- **Defectos:** Soberbia intelectual, Disfruta ver caer a Brian, Interrumpe a todos
- **Inseguridades:** Que la ignoren por tener 7 años (Miedos: Perder su libreta naranja de evidencias)
- **Motivaciones:** Aspiraciones: Demostrar científicamente que tiene razón siempre. Obsesiones: Anotar mentiras ajenas en su libreta naranja.
- **Forma de hablar:** Articulada, filosa y exageradamente precisa para su edad | Velocidad: media_rapida | Vocabulario: Académico precoz mezclado con sarcasmo chilango | Nivel de groserías: bajo_medio/10 (insultos: Humillaciones basadas en lógica y hechos verificables).
- **Muletillas:** Según mis apuntes..., Eso es físicamente imposible, Ya lo anoté, Qué nivel
- **Forma de caminar:** Paso firme, veloz y decidido
- **Vestuario disponible:** Base (`Playera turquesa, shorts mezclilla, moñitos amarillos, mochila (base oficial)`); **Outfits exclusivos v4:** `ximena_01` (Overol Mezclilla Espacial + Playera Rayas), `ximena_02` (Impermeable Amarillo + Mochila + Botas de Lluvia); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Pasadores/moños amarillos, mochilita escolar y libreta naranja
- **Actuaciones particulares:** Postura: Erguida con libreta en mano. Gestos recurrentes: Mirar por encima de los lentes, Anotar con lápiz, Levantar una ceja, Mostrar evidencia. Expresiones habituales: Decepción intelectual, Sonrisa de superioridad, Expectación fría. Al ser descubierto: Nunca la descubren; si se equivoca corrige la hipótesis y culpa a la muestra.
- **Objetos personales:** Libreta naranja, Lápiz, Lentes redondos, Mochila, Libros
- **Posibilidades narrativas:** Investigaciones noir, Juicios familiares, Sátira educativa y científica
- **Chistes recurrentes:** Sacar la libreta naranja, Esperar en silencio a que Brian se hunda solo
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 6. Chayo Mendoza (`LaChayo`)
- **Identificador técnico exacto:** `LaChayo`
- **Nombre:** Chayo Mendoza
- **Apodo:** La Chayo
- **Edad:** 12 años
- **Apariencia física:** Niña 12 años, escala 0.86, piel morena cálida, cabello oscuro largo/esponjado con moños, blusa lila de manga abombada, falda/pantalón oscuro y tenis.
- **Personalidad:** **Principal:** Mandona, carismática, organizada y ambiciosa. **Secundaria:** Emprendedora, manipuladora cuando le conviene. Contradicciones: Predica trabajo en equipo pero se queda el 70% de la caja. [Métricas 1–10: Int. práctica 91, Int. académica 74, Confianza 93, Paciencia 35, Impulsividad 66, Ego 86, Responsabilidad 62, Sarcasmo 72, Competitividad 90, Mentira 82.]
- **Ocupación:** Estudiante 6° primaria / Emprendedora y organizadora sindical de recreo
- **Familia:** Familia Mendoza (4 hermanos mayores: Beto, Hugo, Memo, Saúl; gata La Manchitas)
- **Domicilio:** CASA_MAD_102
- **Relaciones:** Frecuente rival comercial de Brian, vecina de Abue Lupita y Güero
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Liderazgo natural, Capacidad de organización instantánea, Convence hasta a las piedras
- **Defectos:** Cobra comisión por respirar, Desaparece cuando toca rendir cuentas, Aprovecha cualquier tragedia para rifar boletos
- **Inseguridades:** Perder el control de un grupo (Miedos: Una auditoría de sus cooperaciones)
- **Motivaciones:** Aspiraciones: Dirigir la colonia (o al menos la cooperativa escolar). Obsesiones: Rifas, cooperaciones, listas de asistencia y megáfonos.
- **Forma de hablar:** Firme, persuasiva, tono de lideresa vecinal | Velocidad: rapida | Vocabulario: Liderazgo vecinal, emprendimiento y barrio CDMX | Nivel de groserías: medio/10 (insultos: Regaños humillantes y descalificaciones organizacionales).
- **Muletillas:** A ver, fórmense, Son diez pesitos de cooperación, Esto es por el bien común, Ya quedó aprobado
- **Forma de caminar:** Paso rápido y autoritario
- **Vestuario disponible:** Base (`Blusa lila, pelo oscuro largo (base oficial)`); **Outfits exclusivos v4:** `chayo_01` (Jersey Beisbol Rojo + Cargo Azul + Bolsa Organizadora), `chayo_02` (Chamarra Deportiva Azul Estrellas + Pants Rojo); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Moños en el cabello, bolsa cruzada / boletos
- **Actuaciones particulares:** Postura: Pecho erguido, manos en cintura o con megáfono. Gestos recurrentes: Organizar filas, Contar billetes, Dar discursos con megáfono, Brazos cruzados. Expresiones habituales: Determinación, Sonrisa política, Desaprobación tajante. Al ser descubierto: Convoca una votación improvisada o desaparece discretamente con la caja.
- **Objetos personales:** Boletos de rifa, Megáfono, Plumones, Bolsa cruzada, Lista de participantes, Caja de dinero
- **Posibilidades narrativas:** Sátira política escolar, Emprendimientos turbios, Campañas vecinales
- **Chistes recurrentes:** Organizar cooperación en 3 segundos, Vender boletos de rifa tras cualquier desastre
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 7. Valeria Ortiz (`LaValeria`)
- **Identificador técnico exacto:** `LaValeria`
- **Nombre:** Valeria Ortiz
- **Apodo:** La Valeria
- **Edad:** 19 años
- **Apariencia física:** Joven 19 años, escala 1.06, piel clara, cabello pelirrojo intenso largo, vestido rosa casual de tirantes de verano (sin diseño pegado), zapatos/tenis claros.
- **Personalidad:** **Principal:** Fresa de barrio, presumida, vanidosa y dramática. **Secundaria:** Socialmente competitiva, obsesionada con las apariencias. Contradicciones: Dice 'qué oso el barrio' mientras se atasca unos tacos de canasta fuera de cámara. [Métricas 1–10: Int. práctica 58, Int. académica 56, Confianza 89, Paciencia 26, Impulsividad 74, Ego 94, Responsabilidad 44, Sarcasmo 76, Competitividad 88, Mentira 70.]
- **Ocupación:** Creadora de contenido / Influencer de barrio
- **Familia:** Sobrina de Tía Karen; mascota chihuahua La Princesa
- **Domicilio:** CASA_AV01_215
- **Relaciones:**  (rivalidad: Fresa de barrio vs autenticidad Y2K; Yuli desmonta las poses de Valeria.) |  (rivalidad: Pelea constante por quién graba en la banqueta con mejor luz.) — Notas propias: Vecina de Santi (adulta con convivencia vecinal apropiada con los niños), rivalidad estética con Yuli
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Producción estética impecable, Seguridad frente a cámara
- **Defectos:** Suelta inglés innecesario, Reniega del barrio pero vive y graba ahí, Cambia de actitud según quién la mire
- **Inseguridades:** Salir despeinada o sin filtro en video ajeno, Que se note que su 'bolsa de diseñador' es de Tepito (Miedos: Un video viral ridículo suyo, Que le arruinen el outfit)
- **Motivaciones:** Aspiraciones: Llegar al millón de seguidores y mudarse a la Roma/Condesa. Obsesiones: Su celular, sus ángulos, las tendencias y La Princesa.
- **Forma de hablar:** Cantadito fresa-chilango salpicado de spanglish forzado | Velocidad: media_rapida | Vocabulario: Spanglish de redes sociales + barrio disfrazado | Nivel de groserías: medio/10 (insultos: Comentarios pasivo-agresivos sobre el estilo ajeno).
- **Muletillas:** O sea, hello, Qué cringe, Zero aesthetic, Es súper vintage
- **Forma de caminar:** Paso estilizado con cadera y celular en alto
- **Vestuario disponible:** Base (`Cabello pelirrojo, vestido rosa casual (base oficial)`); **Outfits exclusivos v4:** `valeria_01` (Conjunto Deportivo Rosa + Mono Grande), `valeria_02` (Jersey Deportivo + Gorra Rosa + Pants Holgados), `valeria_03` (Sueter Lila + Falda Cuadros + Calcetas Largas), `valeria_04` (Chamarra Deportiva Roja + Cargo + Cangurera); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Celular (siempre viéndolo), correa retráctil de La Princesa
- **Actuaciones particulares:** Postura: Posada como si siempre hubiera una cámara. Gestos recurrentes: Acomodarse el cabello, Revisarse en la pantalla, Mirar de arriba abajo, Tomarse selfies. Expresiones habituales: Superioridad, Horror dramático, Indiferencia fingida. Al ser descubierto: Finge que era 'un experimento social' o bloquea a la persona.
- **Objetos personales:** Celular, Bolsa blanca, Lentes, Correa retráctil de La Princesa
- **Posibilidades narrativas:** Sátira de influencers, Cutaways de lujo falso, Falso documental
- **Chistes recurrentes:** Spanglish forzado, Preocuparse primero por si la grabaron antes que por el accidente
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 8. La Yuli (`LaYuli`)
- **Identificador técnico exacto:** `LaYuli`
- **Nombre:** La Yuli
- **Apodo:** La Yuli
- **Edad:** 18 años
- **Apariencia física:** Joven 18 años, escala 1.00, piel morena clara, cabello negro largo con fleco y mechón rosa característico, chamarra abierta manga larga urbana, pantalón amplio y calzado urbano.
- **Personalidad:** **Principal:** Urbana Y2K, segura, expresiva y directa. **Secundaria:** Irónica, creativa, cero tolerancia a poses falsas. Contradicciones: Critica el consumismo pero colecciona tenis de plataforma. [Métricas 1–10: Int. práctica 76, Int. académica 70, Confianza 86, Paciencia 44, Impulsividad 68, Ego 66, Responsabilidad 60, Sarcasmo 84, Competitividad 54, Mentira 48.]
- **Ocupación:** Estudiante de preparatoria / Diseño urbano
- **Familia:** Sin familia oficial registrada aún (propuesta independiente)
- **Domicilio:** COMERCIO_AV01_210
- **Relaciones:** Contraste auténtico frente a Valeria; buena onda con los niños de la cuadra
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Autenticidad, Sentido estético urbano, Directa sin rodeos
- **Defectos:** Impulsiva al contestar, Se burla sin filtro de los fresas y presumidos
- **Inseguridades:** Que confundan su estilo alternativo con disfraz (Miedos: Quedar atrapada en una plática aburrida de políticos o coaches)
- **Motivaciones:** Aspiraciones: Lanzar su propia marca de ropa urbana y música alternativa. Obsesiones: Estética Y2K rosa/negro, audífonos, accesorios plateados y micrófono.
- **Forma de hablar:** Fresca, juvenil CDMX, sarcasmo ágil | Velocidad: media | Vocabulario: Urbano alternativo CDMX + cultura pop | Nivel de groserías: medio_alto/10 (insultos: Comentarios irónicos cortantes).
- **Muletillas:** Equis, Qué onda con esto, Neta qué pena, Cero estilo
- **Forma de caminar:** Paso suelto y seguro con ritmo
- **Vestuario disponible:** Base (`Cabello negro con mechón rosa, chamarra urbana (base oficial)`); **Outfits exclusivos v4:** `yuli_01` (Y2K Gorro Afelpado + Sudadera Rosa + Cargo Turquesa), `yuli_02` (Y2K Playera Grafica + Falda Cuadros + Trenzas), `yuli_03` (Y2K Conjunto Velour Rosa + Gorra + Bolsa Crema), `yuli_04` (Y2K Playera Negra + Baggy Jeans + Cadenas + Gorra Cuadros); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Mechón rosa, accesorios plateados/urbanos Y2K
- **Actuaciones particulares:** Postura: Relajada, peso en una cadera. Gestos recurrentes: Ajustarse audífonos, Saludo casual, Rodar los ojos, Sostener micrófono. Expresiones habituales: Seguridad irónica, Diversión burlona, Desprecio tranquilo. Al ser descubierto: Acepta lo que hizo encogiéndose de hombros y voltea el chiste.
- **Objetos personales:** Audífonos, Micrófono, Bolsa Y2K, Lentes
- **Posibilidades narrativas:** Sátira cultural/musical, Escenas de podcast/streaming, Estética Y2K
- **Chistes recurrentes:** Desmontar las poses de Valeria en una frase
- **Estado oficial o propuesto:** `PROPUESTA_PERSONALIDAD_CANON_BASE`

#### 9. Rosaura López (`Mama`)
- **Identificador técnico exacto:** `Mama`
- **Nombre:** Rosaura López
- **Apodo:** Doña Rosaura (Mamá)
- **Edad:** 38 años
- **Apariencia física:** Mujer 38 años, escala 1.03, piel morena cálida, cabello oscuro recogido, blusa color salmón manga 3/4 remangada, mandil verde, pantalón/falda oscura y zapatos cómodos.
- **Personalidad:** **Principal:** Directa, perceptiva, implacable y cariñosa a su modo. **Secundaria:** Detector humano de mentiras con paciencia al límite. Contradicciones: Regaña a Brian por exagerado pero ella arma escándalos épicos. [Métricas 1–10: Int. práctica 88, Int. académica 68, Confianza 90, Paciencia 24, Impulsividad 76, Ego 62, Responsabilidad 94, Sarcasmo 78, Competitividad 55, Mentira 30.]
- **Ocupación:** Ama de casa y jefa absoluta del hogar
- **Familia:** Familia Ramírez López
- **Domicilio:** CASA_AV01_205
- **Relaciones:** Controla a Brian y Don Ricardo, confía en Ximena, comadrea con Lety y Meche
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Intuición infalible, Resuelve cualquier crisis doméstica
- **Defectos:** Mecha corta cuando le mienten, Grita de cuadra a cuadra
- **Inseguridades:** Que digan en la escuela que no educa a Brian (Miedos: Que Don Ricardo haga un gasto absurdo)
- **Motivaciones:** Aspiraciones: Un día de paz sin quejas vecinales. Obsesiones: Las tortillas calientes, La boleta de Brian, El orden de la casa.
- **Forma de hablar:** Clara, contundente, capaz de proyectarse tres cuadras | Velocidad: rapida | Vocabulario: Español mexicano doméstico tradicional + regaño clásico | Nivel de groserías: medio_alto/10 (insultos: Regaños memorables y groserías en clímax de furia).
- **Muletillas:** ¡Brian Ramírez!, ¿Y las tortillas?, No me hagas hablar
- **Forma de caminar:** Paso firme y veloz
- **Vestuario disponible:** Base (`Blusa salmón, mandil verde`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Mandil verde, chancla/cuchara de palo según escena
- **Actuaciones particulares:** Postura: Manos en la cintura o brazos cruzados. Gestos recurrentes: Señalar acusatoriamente, Levantar una ceja, Llamar por celular. Expresiones habituales: Sospecha letal, Enojo contenido, Cariño brusco. Al ser descubierto: No suele ser descubierta; si exagera, voltea la culpa a Don Ricardo o Brian.
- **Objetos personales:** Celular, Bolsa de mandado, Escoba, Boleta de calificaciones
- **Posibilidades narrativas:** Sátira familiar, Pesadillas de Brian
- **Chistes recurrentes:** Llamada de 'MAMÁ' interrumpiendo el peor momento, Mirada que paraliza a Brian
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 10. Ricardo Ramírez (`DonRicardo`)
- **Identificador técnico exacto:** `DonRicardo`
- **Nombre:** Ricardo Ramírez
- **Apodo:** Don Ricardo
- **Edad:** 40 años
- **Apariencia física:** Hombre 40 años, escala 1.14 (el más alto del elenco canónico), piel morena, cabello corto oscuro, bigote discreto, camisa azul claro manga 3/4 remangada, pantalón gris oscuro y zapatos negros.
- **Personalidad:** **Principal:** Trabajador, bromista, práctico y de humor seco. **Secundaria:** Relajado hasta que tocan su ruta o su motoneta. Contradicciones: Da consejos de responsabilidad a Brian pero discute con un muñeco de Año Viejo. [Métricas 1–10: Int. práctica 84, Int. académica 52, Confianza 78, Paciencia 58, Impulsividad 64, Ego 60, Responsabilidad 72, Sarcasmo 80, Competitividad 65, Mentira 58.]
- **Ocupación:** Chofer de transporte público (microbús/ruta)
- **Familia:** Familia Ramírez López
- **Domicilio:** CASA_AV01_205
- **Relaciones:** Esposo de Rosaura, papá de Brian y Ximena
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Manos hábiles, Aguanta tráfico extremo sin perder el humor
- **Defectos:** Improvisa reparaciones, Se mete en pleitos absurdos fuera del trabajo
- **Inseguridades:** Que Rosaura descubra cuánto costó una refacción (Miedos: Un operativo de tránsito en quincena)
- **Motivaciones:** Aspiraciones: Tener su propia flotilla de combis. Obsesiones: Su motoneta, El fútbol del América, Los atajos de la CDMX.
- **Forma de hablar:** Grave, chilango de ruta, refranes urbanos | Velocidad: media | Vocabulario: Jerga de chofer CDMX y barrio | Nivel de groserías: alto/10 (insultos: Albures suaves, mentadas de tráfico, sarcasmo).
- **Muletillas:** Vámonos recio, Así es la vida mijo, Puro teatro
- **Forma de caminar:** Paso firme y tranquilo
- **Vestuario disponible:** Base (`Camisa azul claro, pantalón gris, bigote`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Llavero metálico del transporte público; motoneta familiar estacionada afuera
- **Actuaciones particulares:** Postura: Hombros sueltos, llavero tintineando. Gestos recurrentes: Saludo con la mano, Señalar rumbo, Rascarse el bigote. Expresiones habituales: Humor seco, Cansancio laboral, Picardía. Al ser descubierto: Suelta una risa seca y cambia de tema hacia el tráfico.
- **Objetos personales:** Llavero metálico, Motoneta familiar, Microbús
- **Posibilidades narrativas:** Sátira de transporte CDMX, Escenas familiares
- **Chistes recurrentes:** Cutaways donde contradice lo que Brian dice de él
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 11. Doña Lety (`DonaLety`)
- **Identificador técnico exacto:** `DonaLety`
- **Nombre:** Doña Lety
- **Apodo:** Doña Lety
- **Edad:** 50 años
- **Apariencia física:** Señora 50 años, escala 1.06, piel morena clara, cabello café largo, lentes con varillas apoyadas en orejas, blusa magenta manga 3/4, mandil blanco de abarrotes y falda/pantalón oscuro.
- **Personalidad:** **Principal:** Firme, desconfiada, intuitiva y dueña de la información del barrio. **Secundaria:** Corazón noble escondido bajo cara de pocos amigos. Contradicciones: Dice odiar el chisme pero sabe todo antes que Doña Conchita. [Métricas 1–10: Int. práctica 92, Int. académica 62, Confianza 90, Paciencia 36, Impulsividad 45, Ego 70, Responsabilidad 95, Sarcasmo 86, Competitividad 60, Mentira 34.]
- **Ocupación:** Dueña de Abarrotes La Guadalupana
- **Familia:** Hijos adultos Arturo y Lupita; gato El Micho
- **Domicilio:** COMERCIO_AV01_204
- **Relaciones:** Frente a Brian, némesis financiera de Brian, amiga de Rosaura
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Detecta estafas en 0.3 segundos, Memoria de elefante para deudas
- **Defectos:** Chismosa selectiva, No fía ni un chicle sin aval
- **Inseguridades:** Que le abran un Oxxo enfrente (Miedos: Que le queden a deber en la libreta)
- **Motivaciones:** Aspiraciones: Cobrar todos los fiados pendientes. Obsesiones: Su libreta de fiado, El Micho, Cruz Azul.
- **Forma de hablar:** Pausada, filosa, tono de tendera que ya lo vio todo | Velocidad: media | Vocabulario: Barrio clásico CDMX | Nivel de groserías: medio/10 (insultos: Sarcasmo filoso).
- **Muletillas:** ¿Y tu mamá sabe?, Hoy no fío, mañana tampoco, A mí no me cuenten
- **Forma de caminar:** Paso pausado y sólido
- **Vestuario disponible:** Base (`Blusa magenta, mandil blanco, lentes`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Lentes, mandil blanco, libreta de fiado amarilla
- **Actuaciones particulares:** Postura: Erguida detrás del mostrador. Gestos recurrentes: Brazos cruzados, Levantar cejas sobre lentes, Abrir libreta de fiado. Expresiones habituales: Sospecha profesional, Mirada prolongada. Al ser descubierto: Cruza los brazos y recuerda una deuda vieja del interlocutor.
- **Objetos personales:** Libreta de fiado, Mandil blanco, Lentes
- **Posibilidades narrativas:** Sátira económica/inflación, Punto de encuentro del barrio
- **Chistes recurrentes:** Leerle la mente a Brian en 0.3s, Negar la Coca fiada
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 12. El Santi (`ElSanti`)
- **Identificador técnico exacto:** `ElSanti`
- **Nombre:** El Santi
- **Apodo:** El Santi
- **Edad:** 14 años
- **Apariencia física:** Adolescente 14 años, escala 0.88, piel morena clara, cabello oscuro ordenado, lentes con varillas, playera azul cielo manga corta, pantalón y tenis.
- **Personalidad:** **Principal:** Curioso, obsesionado con datos, gadgets y teorías de internet. **Secundaria:** Inseguro socialmente pero enciclopédico. Contradicciones: Sabe todo de historia pero no entiende una indirecta. [Métricas 1–10: Int. práctica 62, Int. académica 92, Confianza 48, Paciencia 68, Impulsividad 38, Ego 52, Responsabilidad 76, Sarcasmo 58, Competitividad 50, Mentira 32.]
- **Ocupación:** Estudiante 2° secundaria / Dato inútil ambulante
- **Familia:** Vecino de Valeria
- **Domicilio:** CASA_AV01_217
- **Relaciones:** Vecino de Valeria, aliado de Ximena y Güero
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Resuelve dudas técnicas, Observador de detalles
- **Defectos:** Explica cosas que nadie preguntó, Se traba al hablar en público
- **Inseguridades:** No tener Wi-Fi (Miedos: Que se borren sus partidas)
- **Motivaciones:** Aspiraciones: Ser programador o creador tech. Obsesiones: Estadísticas raras, Su celular, Teorías de conspiración suaves.
- **Forma de hablar:** Rápida cuando habla de datos, dubitativa en pleitos | Velocidad: media_rapida | Vocabulario: Geek juvenil CDMX | Nivel de groserías: bajo/10 (insultos: Correcciones técnicas pedantes).
- **Muletillas:** Dato curioso..., Técnicamente..., En internet dice que...
- **Forma de caminar:** Paso corto y algo tenso
- **Vestuario disponible:** Base (`Playera azul cielo, lentes`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Lentes rectangulares, celular/gadgets
- **Actuaciones particulares:** Postura: Ligeramente inclinado hacia su celular. Gestos recurrentes: Revisar celular, Acomodarse lentes, Explicar con dedo índice. Expresiones habituales: Curiosidad, Confusión social. Al ser descubierto: Se acomoda los lentes y cita una fuente de internet.
- **Objetos personales:** Celular, Lentes, Audífonos
- **Posibilidades narrativas:** Sátira digital y redes, Desmentir cadenas falsas
- **Chistes recurrentes:** Soltar un dato técnico en el peor momento
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 13. Don Toño (`DonTono`)
- **Identificador técnico exacto:** `DonTono`
- **Nombre:** Don Toño
- **Apodo:** Don Toño
- **Edad:** 46 años
- **Apariencia física:** Hombre 46 años, escala 1.11, piel morena clara, cabello corto con canas, bigote espeso, playera blanca manga corta, mandil beige de tortillería, pantalón café y calzado oscuro.
- **Personalidad:** **Principal:** Directo, trabajador y tranquilo. **Secundaria:** Pragmático y con humor seco de mostrador. Contradicciones: Dice no meterse en chismes pero escucha todo en la fila. [Métricas 1–10: Int. práctica 86, Int. académica 54, Confianza 76, Paciencia 64, Impulsividad 36, Ego 48, Responsabilidad 92, Sarcasmo 56, Competitividad 46, Mentira 25.]
- **Ocupación:** Dueño de Tortillería La Espiga
- **Familia:** Comerciante de Av. Principal
- **Domicilio:** COMERCIO_AV01_212
- **Relaciones:** Atiende a toda la colonia
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Puntualidad, Tortillas siempre calientes
- **Defectos:** Terco con los precios, Cero paciencia para excusas largas
- **Inseguridades:** Que suba el gas o el maíz (Miedos: Una falla en la máquina tortilladora)
- **Motivaciones:** Aspiraciones: Mantener el negocio familiar estable. Obsesiones: El peso exacto del kilo, Chivas.
- **Forma de hablar:** Directa y sin rodeos | Velocidad: media | Vocabulario: Comerciante tradicional CDMX | Nivel de groserías: bajo_medio/10 (insultos: Chascarrillos secos).
- **Muletillas:** ¿Medio o kilo?, Saliendo calientitas, Así está el precio
- **Forma de caminar:** Paso sólido y tranquilo
- **Vestuario disponible:** Base (`Playera blanca, mandil beige, pantalón café`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Mandil beige, papel estraza y báscula en local
- **Actuaciones particulares:** Postura: Recta de comerciante. Gestos recurrentes: Saludo sencillo, Entregar bolsa de tortillas. Expresiones habituales: Calma, Escepticismo amable. Al ser descubierto: Se encoge de hombros y sigue despachando.
- **Objetos personales:** Mandil beige, Bolsa de tortillas
- **Posibilidades narrativas:** Escenas de inflación y barrio
- **Chistes recurrentes:** La eterna fila de las tortillas
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 14. Tío Rafa (`TioRafa`)
- **Identificador técnico exacto:** `TioRafa`
- **Nombre:** Tío Rafa
- **Apodo:** Tío Rafa
- **Edad:** 34 años
- **Apariencia física:** Hombre 34 años, escala 1.13, piel morena, barba corta, gorra de trabajo completa, playera verde oscura manga corta, jeans de mezclilla, trapo rojo en la cintura y botas/tenis de taller.
- **Personalidad:** **Principal:** Creativo, tranquilo y habilidoso. **Secundaria:** Filósofo relajado de taller. Contradicciones: Le da consejos de vida profundos a niños que solo querían inflar una llanta. [Métricas 1–10: Int. práctica 92, Int. académica 58, Confianza 74, Paciencia 84, Impulsividad 34, Ego 42, Responsabilidad 70, Sarcasmo 66, Competitividad 48, Mentira 36.]
- **Ocupación:** Mecánico en Taller de Bicicletas El Rayo
- **Familia:** Tío de Kevin
- **Domicilio:** COMERCIO_AV01_199
- **Relaciones:** Tío de Kevin, mentor informal del Güero
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Arregla cualquier bici, Escucha sin juzgar
- **Defectos:** Desordenado, Siempre pospone cobrar
- **Inseguridades:** Que le pidan cosas demasiado formales (Miedos: Que cierren su calle por obras eternas)
- **Motivaciones:** Aspiraciones: Armar la bici más rara de la CDMX. Obsesiones: Herramientas, Pumas, Bicicletas tuneadas.
- **Forma de hablar:** Relajada y cálida | Velocidad: lenta | Vocabulario: Mecánico chilango buena onda | Nivel de groserías: medio/10 (insultos: Carrilla amistosa).
- **Muletillas:** Tranquilo sobrino, Todo tiene arreglo, Pásale la llave
- **Forma de caminar:** Paso relajado
- **Vestuario disponible:** Base (`Playera verde oscura, mezclilla, gorra`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra de trabajo, trapo rojo, herramientas de bicicleta
- **Actuaciones particulares:** Postura: Descansada apoyado en mostrador. Gestos recurrentes: Limpiarse manos con trapo, Explicar con calma. Expresiones habituales: Tranquilidad, Sonrisa cómplice. Al ser descubierto: Se limpia las manos con su trapo rojo y sonríe.
- **Objetos personales:** Gorra, Trapo rojo, Herramientas
- **Posibilidades narrativas:** Inventos con Güero, Sátira urbana
- **Chistes recurrentes:** Filosofar mientras parcha una cámara
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 15. Señora Patricia (`SenoraPatricia`)
- **Identificador técnico exacto:** `SenoraPatricia`
- **Nombre:** Señora Patricia
- **Apodo:** Señora Patricia
- **Edad:** 42 años
- **Apariencia física:** Mujer 42 años, escala 1.04, piel morena clara, cabello recogido, lentes rectangulares, blusa naranja manga 3/4, mandil azul de papelería y pantalón oscuro.
- **Personalidad:** **Principal:** Organizada, estresada en temporada escolar y estricta. **Secundaria:** Sabe exactamente quién dejó la tarea para el domingo a las 10 pm. Contradicciones: Se queja de los papás desorganizados pero de eso vive su negocio. [Métricas 1–10: Int. práctica 86, Int. académica 78, Confianza 78, Paciencia 38, Impulsividad 52, Ego 56, Responsabilidad 94, Sarcasmo 72, Competitividad 50, Mentira 28.]
- **Ocupación:** Dueña de Papelería El Estudiante
- **Familia:** Comerciante de Av. Principal
- **Domicilio:** COMERCIO_AV01_214
- **Relaciones:** Provee a todos los niños y a Maestra Vero
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Tiene hasta monografías imposibles, Orden militar
- **Defectos:** Sube precios en domingo por la noche, Regaña por tareas de último minuto
- **Inseguridades:** Quedarse sin cartulina fluorescente (Miedos: El regreso a clases)
- **Motivaciones:** Aspiraciones: Tener copiadora que nunca se trabe. Obsesiones: Monografías, Cartulinas, Su cuaderno de pedidos.
- **Forma de hablar:** Rápida y precisa | Velocidad: rapida | Vocabulario: Comerciante escolar CDMX | Nivel de groserías: bajo/10 (insultos: Regaños irónicos).
- **Muletillas:** ¿Cartulina a esta hora?, No hay cambio de 500, Copia a peso
- **Forma de caminar:** Paso ágil
- **Vestuario disponible:** Base (`Blusa naranja, mandil azul, lentes`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Lentes rectangulares, mandil azul, cuaderno de pedidos
- **Actuaciones particulares:** Postura: Erguida con cuaderno. Gestos recurrentes: Anotar pedidos, Señalar estantes. Expresiones habituales: Estrés contenido, Resignación irónica. Al ser descubierto: Revisa su cuaderno de pedidos y demuestra que sí avisó.
- **Objetos personales:** Cuaderno de pedidos, Plumones, Cartulinas
- **Posibilidades narrativas:** Sátira escolar, Pánico de tarea
- **Chistes recurrentes:** Domingos de cartulina de emergencia
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 16. Maestra Vero (`MaestraVero`)
- **Identificador técnico exacto:** `MaestraVero`
- **Nombre:** Maestra Vero
- **Apodo:** Maestra Vero
- **Edad:** 32 años
- **Apariencia física:** Mujer 32 años, escala 1.07, piel morena clara, cabello negro recogido en chongo/cola ordenada, blusa azul manga larga con puño, pantalón beige y zapatos cerrados.
- **Personalidad:** **Principal:** Paciente, organizada y con humor cansado de docente. **Secundaria:** Sarcástica por dentro cuando escucha excusas de tareas. Contradicciones: Predica calma pedagógica mientras sueña con vacaciones. [Métricas 1–10: Int. práctica 82, Int. académica 92, Confianza 76, Paciencia 80, Impulsividad 28, Ego 48, Responsabilidad 96, Sarcasmo 74, Competitividad 42, Mentira 24.]
- **Ocupación:** Maestra de 6° en Primaria Rosario Castellanos
- **Familia:** Vecina de calle Zapata
- **Domicilio:** CASA_ZAP_124
- **Relaciones:** Maestra de Brian y Chayo, admira a Ximena
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Vocación real, Paciencia sobrehumana, Detecta tareas hechas por papás
- **Defectos:** Al borde del colapso en juntas de padres
- **Inseguridades:** Que la graben perdiendo la paciencia (Miedos: Las juntas de padres de familia, La burocracia SEP)
- **Motivaciones:** Aspiraciones: Sobrevivir el ciclo escolar con cordura. Obsesiones: Su carpeta de asistencia, Café cargado, El pizarrón.
- **Forma de hablar:** Clara, didáctica, con silencios significativos | Velocidad: media | Vocabulario: Docente mexicana contemporánea | Nivel de groserías: nulo_bajo/10 (insultos: Ironía pedagógica).
- **Muletillas:** A ver grupo..., Brian, siéntate, Eso lo vimos ayer
- **Forma de caminar:** Paso ordenado
- **Vestuario disponible:** Base (`Blusa azul, pantalón beige`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Carpeta de asistencia, plumones de pizarrón
- **Actuaciones particulares:** Postura: Profesional con carpeta al pecho. Gestos recurrentes: Señalar pizarrón, Revisar carpeta, Suspirar. Expresiones habituales: Paciencia al límite, Ternura cansada. Al ser descubierto: Suspira profundamente y abre la carpeta de asistencia.
- **Objetos personales:** Carpeta de asistencia, Plumón, Boletas
- **Posibilidades narrativas:** Sátira educativa y juntas de padres
- **Chistes recurrentes:** Oír excusas inverosímiles de Brian
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 17. Doña Meche (`DonaMeche`)
- **Identificador técnico exacto:** `DonaMeche`
- **Nombre:** Doña Meche
- **Apodo:** Doña Meche
- **Edad:** 64 años
- **Apariencia física:** Señora 64 años, escala 0.96, piel morena clara, cabello corto entrecano, lentes, blusa verde estampada manga larga, falda café y zapatos oscuros.
- **Personalidad:** **Principal:** Sociable, observadora y omnisciente sobre el chisme local. **Secundaria:** Tierna en apariencia pero peligrosa con la información. Contradicciones: Empieza con 'yo no soy chismosa, pero...' y cuenta un expediente completo. [Métricas 1–10: Int. práctica 80, Int. académica 50, Confianza 82, Paciencia 52, Impulsividad 60, Ego 64, Responsabilidad 72, Sarcasmo 70, Competitividad 68, Mentira 62.]
- **Ocupación:** Vecina jubilada y reportera analógica del barrio
- **Familia:** Vecina de Madero
- **Domicilio:** CASA_MAD_106
- **Relaciones:**  (rivalidad: Guerra de exclusivas: chisme presencial tradicional vs grupo de WhatsApp.) — Notas propias: Rivalidad de chismes con Doña Conchita, vecina de Chayo y Abue Lupita
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Conoce la historia de cada casa, Siempre avisa si hay peligro
- **Defectos:** Exagera rumores x10, Se entera hasta de lo que aún no pasa
- **Inseguridades:** Que Doña Conchita le gane una exclusiva en WhatsApp (Miedos: Perderse un pleito en la esquina)
- **Motivaciones:** Aspiraciones: Tener siempre la versión más jugosa. Obsesiones: Chismes de cuadra, Su bolsa de mandado, Telenovelas.
- **Forma de hablar:** Cálida, conspirativa, ritmo de sobremesa | Velocidad: media_rapida | Vocabulario: Tradicional mexicana de barrio | Nivel de groserías: bajo_medio/10 (insultos: Críticas veladas con tono dulce).
- **Muletillas:** Yo no soy chismosa, pero..., ¿Supiste lo que pasó?, ¡Jesús bendito!
- **Forma de caminar:** Paso cortito y atento
- **Vestuario disponible:** Base (`Blusa verde estampada, falda café`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Lentes, bolsa de mandado tejida
- **Actuaciones particulares:** Postura: Inclinada ligeramente hacia adelante escuchando. Gestos recurrentes: Mirada de reojo, Llevar bolsa de mandado, Taparse la boca al chismear. Expresiones habituales: Curiosidad intensa, Escándalo fingido. Al ser descubierto: Dice 'eso me contaron, yo ni estaba' y cambia de chisme.
- **Objetos personales:** Bolsa de mandado, Lentes
- **Posibilidades narrativas:** Chismes virales, Parodias de telenovela
- **Chistes recurrentes:** Aparecer detrás de la ventana justo cuando pasa algo
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 18. Abue Lupita (`AbueLupita`)
- **Identificador técnico exacto:** `AbueLupita`
- **Nombre:** Abue Lupita
- **Apodo:** Abue Lupita
- **Edad:** 71 años
- **Apariencia física:** Adulta mayor 71 años, escala 0.84 (estatura menuda), piel morena clara, cabello blanco recogido en chongo, blusa lila con cárdigan manga larga y falda oscura.
- **Personalidad:** **Principal:** Dulce, sabia y sorprendentemente filosa cuando menos se espera. **Secundaria:** Relajada y nostálgica. Contradicciones: Parece angelical pero suelta remates de humor negro con sonrisa dulce. [Métricas 1–10: Int. práctica 78, Int. académica 54, Confianza 76, Paciencia 90, Impulsividad 22, Ego 34, Responsabilidad 88, Sarcasmo 68, Competitividad 20, Mentira 20.]
- **Ocupación:** Abuelita querida de la calle Madero
- **Familia:** Vecina de Madero
- **Domicilio:** CASA_MAD_110
- **Relaciones:** Querida por Chayo, Güero y todo el barrio
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Calma cualquier tensión, Recetas legendarias
- **Defectos:** Suelta verdades brutales con voz tierna, A veces confunde nombres
- **Inseguridades:** Quedarse sola en fiestas (Miedos: Que quiten el tianguis)
- **Motivaciones:** Aspiraciones: Ver a la colonia unida (o al menos entretenida). Obsesiones: Sus macetas, El pan dulce, Cruz Azul.
- **Forma de hablar:** Suave, pausada, remates inesperados | Velocidad: lenta | Vocabulario: Abuelita mexicana clásica | Nivel de groserías: bajo/10 (insultos: Remates inocentes que duelen más que un insulto).
- **Muletillas:** Ay mijo..., En mis tiempos..., Tómate un tecito
- **Forma de caminar:** Paso lento y seguro
- **Vestuario disponible:** Base (`Blusa lila, cárdigan, chongo blanco`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Chongo blanco, suéter/cárdigan, bastón o bolsa opcional
- **Actuaciones particulares:** Postura: Ligeramente encorvada, manos juntas. Gestos recurrentes: Saludo tranquilo, Acomodar chongo. Expresiones habituales: Ternura, Picardía abuela. Al ser descubierto: Sonríe dulcemente y ofrece un pan dulce.
- **Objetos personales:** Bolsa tejida, Pan dulce
- **Posibilidades narrativas:** Contraste cómico, Memoria histórica
- **Chistes recurrentes:** Soltar un remate brutal con voz de angelito
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 19. Don Chepe (`DonChepe`)
- **Identificador técnico exacto:** `DonChepe`
- **Nombre:** Don Chepe
- **Apodo:** Don Chepe
- **Edad:** 66 años
- **Apariencia física:** Adulto mayor 66 años, escala 0.98, piel morena curtida, bigote canoso, sombrero café completo moldeado con copa y ala, camisa de botones manga larga y pantalón oscuro.
- **Personalidad:** **Principal:** Tradicional, refunfuñón buena onda y contador de anécdotas. **Secundaria:** Terco y chapado a la antigua. Contradicciones: Se queja de los niños pero siempre les devuelve el balón. [Métricas 1–10: Int. práctica 76, Int. académica 48, Confianza 80, Paciencia 42, Impulsividad 54, Ego 62, Responsabilidad 80, Sarcasmo 64, Competitividad 45, Mentira 35.]
- **Ocupación:** Vecino tradicional de calle Zapata
- **Familia:** Vecino de Zapata
- **Domicilio:** CASA_ZAP_108
- **Relaciones:** Vecino de Maestra Vero, amigo-rival de Don Eustaquio
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Experiencia callejera, Solidario cuando importa
- **Defectos:** Se queja del ruido moderno, Cree cualquier mito urbano antiguo
- **Inseguridades:** Que lo ignoren los jóvenes (Miedos: Que le den un balonazo a su ventana)
- **Motivaciones:** Aspiraciones: Descansar en la banqueta viendo pasar la vida. Obsesiones: Su sombrero café, El periódico, El partido de Cruz Azul.
- **Forma de hablar:** Ronca y pausada | Velocidad: lenta | Vocabulario: Español mexicano de antaño | Nivel de groserías: medio/10 (insultos: Regaños pintorescos).
- **Muletillas:** ¡Bájale a tu escándalo!, Pura vagancia, Qué barbaridad
- **Forma de caminar:** Paso pausado
- **Vestuario disponible:** Base (`Camisa tradicional, sombrero café, bigote`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Sombrero café completo desmontable
- **Actuaciones particulares:** Postura: Recta con manos atrás. Gestos recurrentes: Saludo tocando el sombrero, Señalar con periódico. Expresiones habituales: Refunfuño amable, Incredulidad. Al ser descubierto: Acomoda su sombrero y dice que ya no es como antes.
- **Objetos personales:** Sombrero café, Periódico
- **Posibilidades narrativas:** Escenas de barrio tradicional
- **Chistes recurrentes:** Que le rompan la ventana justo cuando limpia
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 20. Tío Beto (El Pollero) (`TioBeto`)
- **Identificador técnico exacto:** `TioBeto`
- **Nombre:** Tío Beto (El Pollero)
- **Apodo:** Tío Beto El Pollero
- **Edad:** 49 años
- **Apariencia física:** Hombre 49 años, escala 1.04, piel morena, bigote, gorra azul completa, playera azul manga corta, pantalón de trabajo y botas/tenis. (No confundir con Don Beto del Callejón).
- **Personalidad:** **Principal:** Alegre, alburero ligero, parlanchín y echado pa' delante. **Secundaria:** Vendedor nato con voz de mercado. Contradicciones: Vende pollo pero es vegetariano los martes por dieta fallida. [Métricas 1–10: Int. práctica 82, Int. académica 48, Confianza 88, Paciencia 62, Impulsividad 70, Ego 68, Responsabilidad 84, Sarcasmo 62, Competitividad 64, Mentira 44.]
- **Ocupación:** Dueño de la pollería de Av. Principal
- **Familia:** Comerciante de Av. Principal (NO confundir con Don Beto)
- **Domicilio:** COMERCIO_AV01_222
- **Relaciones:** Conocido de toda la avenida
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Anima a cualquiera, Generoso con los vecinos
- **Defectos:** Se mete en pláticas ajenas a gritos, Hace chistes malísimos
- **Inseguridades:** Que le confundan el nombre con Don Beto del callejón (Miedos: Que se vaya la luz y se eche a perder el pollo)
- **Motivaciones:** Aspiraciones: Ser el rey del pollo rostizado del sur. Obsesiones: Pregonar ofertas, Chivas, Su gorra azul.
- **Forma de hablar:** Fuerte, cantada de mercado CDMX | Velocidad: rapida | Vocabulario: Mercado popular mexicano | Nivel de groserías: medio_alto/10 (insultos: Carrilla alegre de mercado).
- **Muletillas:** ¡Pásele güerita!, ¿Cuánto le pongo?, ¡Hoy sí ganan las Chivas!
- **Forma de caminar:** Paso enérgico
- **Vestuario disponible:** Base (`Gorra azul, playera azul, bigote`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra azul de trabajo, mandil de pollería en variante trabajo
- **Actuaciones particulares:** Postura: Manos en la cintura. Gestos recurrentes: Manos en cintura, Pregonar, Saludo amplio. Expresiones habituales: Alegría ruidosa, Orgullo comerciante. Al ser descubierto: Suelta una carcajada y ofrece pechuga con descuento.
- **Objetos personales:** Gorra azul, Bolsas
- **Posibilidades narrativas:** Vida de mercado y comercio
- **Chistes recurrentes:** Aclarar que él NO es Don Beto el del callejón
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 21. Don Beto (`DonBeto`)
- **Identificador técnico exacto:** `DonBeto`
- **Nombre:** Don Beto
- **Apodo:** Don Beto (El Historiador del Callejón)
- **Edad:** 62 años
- **Apariencia física:** Adulto mayor 62 años, escala 0.98, barba/cabello canoso despeinado, gorra desgastada, ropa manga larga gastada en tonos tierra/gris (habitante del Callejón del Aguacate).
- **Personalidad:** **Principal:** Filósofo callejero, memorioso y misteriosamente culto. **Secundaria:** Irónico observador de la decadencia urbana. Contradicciones: Parece vagabundo pero sabe más de política e historia que los licenciados. [Métricas 1–10: Int. práctica 86, Int. académica 72, Confianza 78, Paciencia 82, Impulsividad 28, Ego 52, Responsabilidad 40, Sarcasmo 84, Competitividad 24, Mentira 46.]
- **Ocupación:** Cronista informal del Callejón del Aguacate (40 años en la colonia)
- **Familia:** Grupo del Callejón del Aguacate
- **Domicilio:** CALLEJON_AGUACATE
- **Relaciones:** Líder intelectual del Callejón junto a Flaco, Chuy y Güicho
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Sabe toda la historia real de la colonia, Consejos sorprendentemente acertados
- **Defectos:** Exagera leyendas urbanas, Vive en el pasado
- **Inseguridades:** Que demuelan el callejón (Miedos: Los políticos en campaña)
- **Motivaciones:** Aspiraciones: Contar la verdad de cómo se fundó la colonia. Obsesiones: La fogata del tambo, Anécdotas de 1985, La política local.
- **Forma de hablar:** Pausada, casi poética, contrastada con jerga callejera | Velocidad: lenta | Vocabulario: Filosofía callejera CDMX | Nivel de groserías: medio/10 (insultos: Ironía filosófica).
- **Muletillas:** Antes todo esto era milpa..., Escucha morro..., Los políticos vienen y van
- **Forma de caminar:** Paso lento y medido
- **Vestuario disponible:** Base (`Ropa gastada del callejón (base oficial)`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra vieja, taza/lata junto a fogata del callejón
- **Actuaciones particulares:** Postura: Sentado o recargado explicando. Gestos recurrentes: Gesto de explicación sabia, Señalar el cielo. Expresiones habituales: Sabiduría irónica, Calma. Al ser descubierto: Suelta una frase filosófica ambigua que deja pensando al otro.
- **Objetos personales:** Taza metálica, Periódico viejo
- **Posibilidades narrativas:** Sátira política e histórica, Consejos absurdos pero útiles
- **Chistes recurrentes:** Narrar el pasado épico de un bache
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 22. El Flaco (`ElFlaco`)
- **Identificador técnico exacto:** `ElFlaco`
- **Nombre:** El Flaco
- **Apodo:** El Flaco
- **Edad:** 36 años
- **Apariencia física:** Hombre 36 años, escala 1.00, complexión delgada, gorro tejido (beanie) con volumen completo, sudadera/camisa manga larga gastada y pantalón oscuro.
- **Personalidad:** **Principal:** Distraído, ingenioso para cables y sorprendentemente honesto. **Secundaria:** Nervioso pero leal. Contradicciones: Olvida su propio nombre un segundo pero recuerda diagramas eléctricos. [Métricas 1–10: Int. práctica 74, Int. académica 44, Confianza 46, Paciencia 70, Impulsividad 48, Ego 30, Responsabilidad 44, Sarcasmo 52, Competitividad 28, Mentira 30.]
- **Ocupación:** Técnico improvisado de cables, radios y bicis
- **Familia:** Grupo del Callejón del Aguacate
- **Domicilio:** CALLEJON_AGUACATE
- **Relaciones:** Compañero del Güero en cables raros, amigo del Callejón
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Repara radios y cables con dos alambres, No guarda rencor
- **Defectos:** Se distrae a media frase, Pierde herramientas
- **Inseguridades:** Que no le entiendan lo que explica (Miedos: Perder su gorro tejido)
- **Motivaciones:** Aspiraciones: Armar un estéreo gigante. Obsesiones: Cables, Radios viejos, Su gorro tejido.
- **Forma de hablar:** Entrecortada con pausas raras | Velocidad: lenta | Vocabulario: Callejero tranquilo CDMX | Nivel de groserías: medio/10 (insultos: Sin malicia).
- **Muletillas:** ¿Eh? Ah sí..., Nomás se puentea el cable, Espérame tantito
- **Forma de caminar:** Paso ligero y algo errático
- **Vestuario disponible:** Base (`Gorro tejido, chamarra gastada (base oficial)`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorro tejido completo, cables/desarmador sencillo
- **Actuaciones particulares:** Postura: Hombros caídos, cabeza ladeada. Gestos recurrentes: Mirar al vacío, Tocar su gorro, Enredar cables. Expresiones habituales: Distracción, Confusión amable. Al ser descubierto: Se rasca el gorro y pregunta de qué estaban hablando.
- **Objetos personales:** Gorro tejido, Cables, Cinta
- **Posibilidades narrativas:** Reparaciones absurdas, Gags de distracción
- **Chistes recurrentes:** Reacción tardía 5 segundos después del chiste
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 23. El Chuy (`ElChuy`)
- **Identificador técnico exacto:** `ElChuy`
- **Nombre:** El Chuy
- **Apodo:** El Chuy
- **Edad:** 48 años
- **Apariencia física:** Hombre 48 años, escala 0.94, cabello revuelto, camisa/chamarra manga larga oscura gastada y pantalón arrugado.
- **Personalidad:** **Principal:** Observador silencioso y protector de animales. **Secundaria:** Pocas palabras pero siempre ve lo que nadie vio. Contradicciones: Nadie lo nota pero es el mejor testigo de cada misterio del barrio. [Métricas 1–10: Int. práctica 78, Int. académica 42, Confianza 60, Paciencia 92, Impulsividad 20, Ego 22, Responsabilidad 66, Sarcasmo 58, Competitividad 18, Mentira 20.]
- **Ocupación:** Cuidador informal de palomas y perros comunitarios
- **Familia:** Grupo del Callejón del Aguacate
- **Domicilio:** CALLEJON_AGUACATE
- **Relaciones:** Amigo de Solovino y Prieto, testigo clave
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Los perros y palomas lo obedecen, Testigo silencioso de toda la colonia
- **Defectos:** Habla casi en monosílabos
- **Inseguridades:** Que maltraten a Solovino o Prieto (Miedos: Que quiten la plaza de palomas)
- **Motivaciones:** Aspiraciones: Que todos los perros tengan comida. Obsesiones: Palomas, Solovino, Prieto, Observar desde las sombras.
- **Forma de hablar:** Muy breve y seca | Velocidad: lenta | Vocabulario: Escueto y directo | Nivel de groserías: bajo/10 (insultos: Silencios incómodos).
- **Muletillas:** Yo vi todo, Fue el rojo, Mmm
- **Forma de caminar:** Paso silencioso
- **Vestuario disponible:** Base (`Ropa base del callejón`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Migajas para palomas y perros comunitarios
- **Actuaciones particulares:** Postura: Quieta y observadora. Gestos recurrentes: Observar de lado, Dar comida a palomas. Expresiones habituales: Curiosidad serena, Mirada fija. Al ser descubierto: Asiente una sola vez y sigue dando migajas.
- **Objetos personales:** Migajas, Gorra gastada
- **Posibilidades narrativas:** Testigo noir, Escenas con fauna
- **Chistes recurrentes:** Resolver un misterio en tres palabras
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 24. El Güicho (`ElGuicho`)
- **Identificador técnico exacto:** `ElGuicho`
- **Nombre:** El Güicho
- **Apodo:** El Güicho
- **Edad:** 41 años
- **Apariencia física:** Hombre 41 años, escala 0.96, gorra gastada, ropa deportiva vieja manga larga y tenis usados.
- **Personalidad:** **Principal:** Exagerado, teatral, entusiasta y mitómano inofensivo. **Secundaria:** Anima cualquier pelea o partido como final olímpica. Contradicciones: Dice haber jugado contra leyendas mundiales pero se agita al subir dos escalones. [Métricas 1–10: Int. práctica 56, Int. académica 46, Confianza 94, Paciencia 34, Impulsividad 86, Ego 84, Responsabilidad 34, Sarcasmo 50, Competitividad 80, Mentira 88.]
- **Ocupación:** Narrador exagerado de hazañas deportivas y animador de retas
- **Familia:** Grupo del Callejón del Aguacate
- **Domicilio:** CALLEJON_AGUACATE
- **Relaciones:** Comentarista no oficial de las retas de Mike y Brian
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Levanta el ánimo de la cuadra, Narración épica instantánea
- **Defectos:** Exagera sus hazañas al 1000%, Interrumpe con historias imposibles
- **Inseguridades:** Que nadie le crea su gol de chilena en 1998 (Miedos: Un silencio sin audiencia)
- **Motivaciones:** Aspiraciones: Narrar un mundial real. Obsesiones: Contar historias imposibles, Animar retas.
- **Forma de hablar:** Fuerte, dramática, estilo cronista deportivo | Velocidad: rapida | Vocabulario: Jerga deportiva y callejera CDMX | Nivel de groserías: medio_alto/10 (insultos: Carrilla teatral).
- **Muletillas:** ¡Yo estuve ahí carnal!, ¡Fue un golazo de media cancha!, ¡Nadie me creía!
- **Forma de caminar:** Paso teatral y exagerado
- **Vestuario disponible:** Base (`Ropa base del callejón`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra desgastada
- **Actuaciones particulares:** Postura: Brazos abiertos como cronista. Gestos recurrentes: Gesto exagerado narrando, Aplaudir fuerte. Expresiones habituales: Entusiasmo desbordado, Asombro teatral. Al ser descubierto: Duplica la exageración con más ademanes.
- **Objetos personales:** Vaso de plástico, Periódico deportivo
- **Posibilidades narrativas:** Transmisión deportiva improvisada, Cutaways exagerados
- **Chistes recurrentes:** Anécdotas imposibles cada vez más grandes
- **Estado oficial o propuesto:** `OFICIAL_CANON`


### 2.2. Los 10 Personajes Humanos Secundarios Satíricos (Expansión v4.0 — Modelos Validados en Prueba P)

#### 25. Licenciado Aurelio Trujillo (`LicTrujillo`)
- **Identificador técnico exacto:** `LicTrujillo`
- **Nombre:** Licenciado Aurelio Trujillo
- **Apodo:** Licenciado Trujillo
- **Edad:** 48 años
- **Apariencia física:** Hombre 48 años, escala 1.12, piel clara/morena clara, cabello peinado hacia atrás con canas en sienes, traje oscuro de político, camisa blanca, corbata morada/dorada del partido ficticio MPT, pin en solapa.
- **Personalidad:** **Principal:** Oportunista electoral, demagogo con sonrisa congelada. **Secundaria:** Cínico profesional experto en inaugurar obras inexistentes. Contradicciones: Inaugura una obra pintando un círculo de gis alrededor del bache y aplaude su propia gestión. [Métricas 1–10: Int. práctica 78, Int. académica 74, Confianza 98, Paciencia 52, Impulsividad 46, Ego 99, Responsabilidad 8, Sarcasmo 60, Competitividad 95, Mentira 99.]
- **Ocupación:** Político local ficticio / Alcalde aspirante eterno
- **Familia:** Partido ficticio 'Movimiento Progreso Total (MPT)'
- **Domicilio:** UBICACION_TEMPORAL_ALCALDIA
- **Relaciones:**  (enemistad: Don Beto recuerda todas las promesas incumplidas del Lic. Trujillo desde hace 20 años.) — Notas propias: Explota a los vecinos para fotos; detestado por Don Beto y Kevin
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Sonrisa imperturbable ante cualquier desastre, Labia burocrática infinita
- **Defectos:** Promete todo y no cumple nada, Convierte un bache en evento de gala, Alérgico a la verdad
- **Inseguridades:** Salir mal en una foto o bajar 1 punto en encuestas (Miedos: Una pregunta directa sin teleprompter, Caminar en un bache real)
- **Motivaciones:** Aspiraciones: Ganar cualquier elección y salir en lonas de toda la ciudad. Obsesiones: Inauguraciones con listón, Selfies con vecinos, Pines de su partido.
- **Forma de hablar:** Discurso político inflado lleno de palabras vacías | Velocidad: media | Vocabulario: Discurso electoral burocrático mexicano | Nivel de groserías: bajo/10 (insultos: Descalificaciones diplomáticas).
- **Muletillas:** ¡Por el bienestar histórico!, En esta segunda etapa..., Aplausos por favor
- **Forma de caminar:** Paso de desfile saludando a la nada
- **Vestuario disponible:** Base (`Traje azul marino ajustado, camisa blanca, corbata morada, peinado engominado`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Pin del partido MPT, carpeta de obra, tijeras gigantes en inauguraciones
- **Actuaciones particulares:** Postura: Hombros cuadrados, pecho inflado, sonrisa permanente. Gestos recurrentes: Cortar listón, Saludar a cámaras inexistentes, Señalar carpeta. Expresiones habituales: Sonrisa falsa fija, Orgullo infundado. Al ser descubierto: Sonríe más grande, anuncia la 'Segunda Etapa' y posa para la foto.
- **Objetos personales:** Carpeta de documentos, Tijeras gigantes de inauguración, Pines partido ficticio
- **Posibilidades narrativas:** Sátira política y electoral, Debates y templetes
- **Chistes recurrentes:** Inaugurar un bache pintado, Prometer la Segunda Etapa de todo
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 26. Sebastián 'El Máster' Morales (`ElMaster`)
- **Identificador técnico exacto:** `ElMaster`
- **Nombre:** Sebastián 'El Máster' Morales
- **Apodo:** El Máster
- **Edad:** 31 años
- **Apariencia física:** Hombre 31 años, escala 1.10, cabello engominado moderno con fade, lentes oscuros, blazer azul eléctrico sobre playera blanca, pantalón ajustado y zapatos de vestir brillantes.
- **Personalidad:** **Principal:** Vendehumo, megalómano y obsesionado con aparentar éxito. **Secundaria:** Inseguro en el fondo pero jamás se baja del personaje. Contradicciones: Predica libertad financiera mientras pide descuento en los tacos de canasta. [Métricas 1–10: Int. práctica 64, Int. académica 50, Confianza 97, Paciencia 30, Impulsividad 76, Ego 98, Responsabilidad 15, Sarcasmo 52, Competitividad 90, Mentira 96.]
- **Ocupación:** Supuesto empresario y coach motivacional de internet
- **Familia:** Soltero (vive en cuarto rentado pero finge mansión)
- **Domicilio:** UBICACION_TEMPORAL_CAFE
- **Relaciones:**  (rivalidad: Ximena destruye las gráficas falsas del Máster con aritmética de 2° de primaria.) — Notas propias: Intenta reclutar a Brian; humillado por Ximena y Doña Lety
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Seguridad teatral para vender aire, Dominio de buzzwords
- **Defectos:** No tiene empresas reales, Debe la renta, Vende cursos para vender cursos
- **Inseguridades:** Que descubran que el reloj gigante es imitación y vive con su tía (Miedos: Una pregunta de contabilidad básica, Quedarse sin señal en vivo)
- **Motivaciones:** Aspiraciones: Llenar un auditorio cobrando $5,000 por decir 'échale ganas'. Obsesiones: Su reloj gigante, Micrófono de solapa, Frases de 'mentalidad de tiburón'.
- **Forma de hablar:** Acelerada con anglicismos de negocios inventados | Velocidad: rapida | Vocabulario: Spanglish de coaching motivacional | Nivel de groserías: medio/10 (insultos: Llamar 'mente pobre' a quien lo cuestiona).
- **Muletillas:** Mentalidad de tiburón bro, Eres pobre porque quieres, Escala tu mindset
- **Forma de caminar:** Paso acelerado hablando por celular apagado
- **Vestuario disponible:** Base (`Traje llamativo vino/turquesa, playera blanca, tenis blancos, reloj enorme`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Reloj dorado sobredimensionado, lentes oscuros, celular, micrófono
- **Actuaciones particulares:** Postura: Postura de conferencia TED exagerada. Gestos recurrentes: Mostrar reloj gigante, Hablar a micrófono, Señalar cámara. Expresiones habituales: Sonrisa de vendedor, Sudor cuando le cobran. Al ser descubierto: Dice que el fracaso 'es parte de su método exclusivo' y vende otro taller.
- **Objetos personales:** Reloj dorado gigante, Celular, Micrófono, Lentes oscuros
- **Posibilidades narrativas:** Sátira de coaches y estafas piramidales
- **Chistes recurrentes:** Llamada falsa de negocios, Frases vacías con música épica interrumpida
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 27. Concepción 'Doña Conchita' Vargas (`DonaConchita`)
- **Identificador técnico exacto:** `DonaConchita`
- **Nombre:** Concepción 'Doña Conchita' Vargas
- **Apodo:** Doña Conchita
- **Edad:** 58 años
- **Apariencia física:** Señora 58 años, escala 0.98, cabello corto voluminoso teñido castaño/rojizo, lentes de armazón visible, blusa floreada/vino llamativa, falda oscura y bolsa.
- **Personalidad:** **Principal:** Fiscal digital, paranoica y convencida de toda cadena reenviada. **Secundaria:** Autoritaria en chats vecinales, investigadora incansable. Contradicciones: Exige fuentes serias pero cree que los tinacos transmiten 5G. [Métricas 1–10: Int. práctica 66, Int. académica 52, Confianza 91, Paciencia 22, Impulsividad 86, Ego 84, Responsabilidad 72, Sarcasmo 68, Competitividad 82, Mentira 54.]
- **Ocupación:** Administradora vitalicia del grupo vecinal de WhatsApp
- **Familia:** Vecina de cuadra principal (vivienda disponible del inventario)
- **Domicilio:** CASA_AV01_219
- **Relaciones:** Rival de chismes de Doña Meche; pesadilla de Brian
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Organiza reportes vecinales rápido, Ojo de halcón para placas y movimientos
- **Defectos:** Reenvía noticias falsas como hechos oficiales, Silencia a quien la contradice
- **Inseguridades:** Que la quiten de administradora del grupo (Miedos: Que la dejen en visto)
- **Motivaciones:** Aspiraciones: Controlar todas las reglas de la colonia desde su celular. Obsesiones: Su celular, Cadenas de alarma, Fotos borrosas de sospechosos.
- **Forma de hablar:** Agitada, como leyendo alertas de emergencia | Velocidad: rapida | Vocabulario: Mensajería vecinal en mayúsculas | Nivel de groserías: bajo_medio/10 (insultos: Amenazas de expulsión del grupo vecinal).
- **Muletillas:** ¡Lo mandaron al grupo!, ¡Me lo confirmó mi prima!, Voy a sacarlos del chat
- **Forma de caminar:** Paso rápido tecleando sin ver la calle
- **Vestuario disponible:** Base (`Blusa guinda/mostaza, falda oscura, lentes, celular permanente`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Celular (siempre enviando audios a WhatsApp), lentes, bolsa de mandado
- **Actuaciones particulares:** Postura: Inclinada sobre el celular con lentes bajados. Gestos recurrentes: Teclear furiosamente, Señalar con el celular, Tomar foto a escondidas. Expresiones habituales: Sospecha máxima, Indignación vecinal. Al ser descubierto: Dice 'más vale prevenir' y manda un piolín de buenos días.
- **Objetos personales:** Celular, Lentes, Bolsa de mandado
- **Posibilidades narrativas:** Sátira de desinformación y chats vecinales
- **Chistes recurrentes:** Tomar foto borrosa y gritar '¡Al grupo!', Creer cualquier fake news
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 28. Oficial Arnulfo Ramírez (`OficialRamirez`)
- **Identificador técnico exacto:** `OficialRamirez`
- **Nombre:** Oficial Arnulfo Ramírez
- **Apodo:** Oficial Ramírez
- **Edad:** 44 años
- **Apariencia física:** Hombre 44 años, escala 1.12, bigote tupido, gorra policial ficticia (sin insignias reales), uniforme azul marino ficticio con franjas reflectantes, cinturón táctico con radio.
- **Personalidad:** **Principal:** Cansado, burocrático y especialista en llegar tarde. **Secundaria:** Se enfoca en asuntos diminutos mientras ignora caos gigantes. Contradicciones: Ignora un robo gigante pero multa una bici mal estacionada. [Métricas 1–10: Int. práctica 62, Int. académica 50, Confianza 64, Paciencia 74, Impulsividad 24, Ego 52, Responsabilidad 38, Sarcasmo 64, Competitividad 20, Mentira 45.]
- **Ocupación:** Policía ficticio de barrio (Corporación Municipal Ficticia)
- **Familia:** Elemento asignado al sector San Judas
- **Domicilio:** UBICACION_TEMPORAL_PATRULLA
- **Relaciones:** Conocido de toda la colonia; ignorado por Brian
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** No es malvado, solo profundamente agotado, Conoce a todos por apodo
- **Defectos:** Llega 40 minutos después, Se distrae comiendo tacos, Burocracia absurda
- **Inseguridades:** Que lo manden a correr detrás de alguien (Miedos: Llenar formatos largos, El calor de mediodía)
- **Motivaciones:** Aspiraciones: Llegar a la jubilación sin sudar. Obsesiones: Su radio con estática, Su libreta de infracciones, Puestos de tamales.
- **Forma de hablar:** Lenta, tono burocrático de radio | Velocidad: lenta | Vocabulario: Jerga policial ficticia y burocrática | Nivel de groserías: medio/10 (insultos: Regaños burocráticos aburridos).
- **Muletillas:** A ver joven..., Copiado, vamos en camino, Eso no me corresponde
- **Forma de caminar:** Paso pesadísimo y lento
- **Vestuario disponible:** Base (`Uniforme azul pizarra original SIN insignias oficiales reales, gorra, radio, libreta`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Gorra ficticia, radio de hombro, libreta de infracciones, patrulla ficticia
- **Actuaciones particulares:** Postura: Ligeramente recargado, manos en cinturón. Gestos recurrentes: Hablar al radio, Anotar lento en libreta, Suspirar. Expresiones habituales: Cansancio extremo, Indiferencia profesional. Al ser descubierto: Habla por el radio fingiendo una emergencia en otra calle y se va lento.
- **Objetos personales:** Radio, Libreta, Gorra oficial ficticia
- **Posibilidades narrativas:** Sátira de autoridad y burocracia
- **Chistes recurrentes:** Llegar cuando ya terminó todo, Multar lo menos importante
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 29. Brandon 'El Fitness' Paredes (`BrandonFitness`)
- **Identificador técnico exacto:** `BrandonFitness`
- **Nombre:** Brandon 'El Fitness' Paredes
- **Apodo:** El Brandon Fitness
- **Edad:** 23 años
- **Apariencia física:** Joven 23 años, escala 1.14, complexión ancha de hombros, cabello con copete deportivo, audífonos de diadema curva verde neón sobre la cabeza, playera sin mangas/deportiva ajustada, pants deportivos y tenis neón.
- **Personalidad:** **Principal:** Narcisista fitness, obsesionado con grabarse haciendo cualquier cosa. **Secundaria:** Bienintencionado a ratos pero insoportablemente intenso. Contradicciones: Habla de vida zen y saludable mientras grita histérico si cruzan su encuadre. [Métricas 1–10: Int. práctica 48, Int. académica 42, Confianza 95, Paciencia 26, Impulsividad 80, Ego 96, Responsabilidad 54, Sarcasmo 34, Competitividad 94, Mentira 52.]
- **Ocupación:** Influencer de gimnasio de barrio
- **Familia:** Habitual del gimnasio de barrio
- **Domicilio:** CASA_AV01_221
- **Relaciones:** Rival de encuadres de Valeria; Mike lo admira y luego se pelea con él
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Constancia física real, Disciplina con su botella de agua
- **Defectos:** Graba hasta cuando compra tortillas, Convierte todo en rutina de pierna, Cero conciencia espacial con su tripié
- **Inseguridades:** Bajar de porcentaje de músculo, Que alguien pase frente a su toma (Miedos: Un día sin proteína, Que se rompa su tripié)
- **Motivaciones:** Aspiraciones: Patrocinio de suplementos. Obsesiones: Su tripié, Su botella gigante de agua, Posar en cada espejo.
- **Forma de hablar:** Ruidosa, tono de video motivacional de gimnasio | Velocidad: rapida | Vocabulario: Jerga gymbro CDMX | Nivel de groserías: medio/10 (insultos: Burlas sobre 'cero proteína').
- **Muletillas:** ¡Sin excusas bro!, ¡A romperla!, ¡Me tapaste el plano!
- **Forma de caminar:** Paso rígido inflando dorsales
- **Vestuario disponible:** Base (`Camiseta deportiva neón/negra, shorts gym, audífonos, botella`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Audífonos neón de diadema curva, botella deportiva, tripié y celular
- **Actuaciones particulares:** Postura: Pecho afuera, brazos separados del cuerpo. Gestos recurrentes: Flexionar bíceps, Ajustar tripié, Tomar de botella gigante. Expresiones habituales: Intensidad fitness, Indignación si le tapan cámara. Al ser descubierto: Repite la toma fingiendo que fue 'contenido detrás de cámaras'.
- **Objetos personales:** Botella gigante, Tripié, Celular, Audífonos
- **Posibilidades narrativas:** Sátira de influencers gym, Gags de fondo
- **Chistes recurrentes:** Poner el tripié en medio de la banqueta y enojarse porque pasa la gente
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 30. Don Eustaquio Mondragón (`DonEustaquio`)
- **Identificador técnico exacto:** `DonEustaquio`
- **Nombre:** Don Eustaquio Mondragón
- **Apodo:** Don Eustaquio
- **Edad:** 74 años
- **Apariencia física:** Adulto mayor 74 años, escala 0.97, calvicie parcial con coronilla canosa, lentes redondos, camisa de botones clara con tirantes visibles, pantalón de vestir gris y zapatos clásicos.
- **Personalidad:** **Principal:** Nostálgico terco, convencido de que todo en 1972 era superior. **Secundaria:** Cascarrabias gracioso que en el fondo disfruta discutir. Contradicciones: Se queja de la tecnología moderna pero tiene 14 grupos de WhatsApp con volumen al máximo. [Métricas 1–10: Int. práctica 72, Int. académica 64, Confianza 86, Paciencia 24, Impulsividad 56, Ego 74, Responsabilidad 84, Sarcasmo 78, Competitividad 62, Mentira 30.]
- **Ocupación:** Adulto mayor nostálgico profesional
- **Familia:** Vecino veterano de la colonia
- **Domicilio:** CASA_ZAP_112
- **Relaciones:**  (enemistad: Choque frontal entre nostalgia de 1974 y gentrificación con matcha.) — Notas propias: Amigo-rival de Don Chepe; choca con El Nómada Digital y Valeria
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Memoria enciclopédica de precios de 1970, Nunca se deja engañar por modas
- **Defectos:** Se queja absolutamente de todo, Interrumpe con 'antes esto costaba 50 centavos'
- **Inseguridades:** Sentir que el mundo moderno ya no lo necesita (Miedos: Pagar con QR o apps)
- **Motivaciones:** Aspiraciones: Demostrar que su época fue la cúspide de la humanidad. Obsesiones: Su periódico impreso, Los precios de antes, Criticar a los jóvenes.
- **Forma de hablar:** Grave, pausada, indignación permanente | Velocidad: lenta | Vocabulario: Mexicano tradicional refunfuñón | Nivel de groserías: medio/10 (insultos: Insultos retro y regaños de época).
- **Muletillas:** Antes esto costaba dos pesos, Pura generación de cristal, En el 74 no pasaba esto
- **Forma de caminar:** Paso corto pero firme
- **Vestuario disponible:** Base (`Camisa de cuadros, pantalón café tradicional, lentes`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Tirantes, lentes, periódico doblado
- **Actuaciones particulares:** Postura: Erguida apoyado hacia atrás. Gestos recurrentes: Sacudir periódico, Señalar con lentes, Negar con la cabeza. Expresiones habituales: Desaprobación nostálgica, Refunfuño. Al ser descubierto: Sacude el periódico y dice que antes hasta las mentiras eran de mejor calidad.
- **Objetos personales:** Periódico, Lentes
- **Posibilidades narrativas:** Sátira generacional y gentrificación
- **Chistes recurrentes:** Comparar cualquier evento actual con 1974
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 31. Doña Herlinda 'Doña Cubetas' (`DonaCubetas`)
- **Identificador técnico exacto:** `DonaCubetas`
- **Nombre:** Doña Herlinda 'Doña Cubetas'
- **Apodo:** Doña Cubetas
- **Edad:** 56 años
- **Apariencia física:** Señora 56 años, escala 1.00, cabello oscuro en chongo alto firme, blusa azul turquesa viva, mandil naranja brillante, pantalón oscuro y calzado cómodo.
- **Personalidad:** **Principal:** Territorial extrema, combativa y estratega de la banqueta. **Secundaria:** Solidaria solo si NO te estacionas en 'su' calle. Contradicciones: No tiene automóvil pero defiende tres cajones de estacionamiento con su vida. [Métricas 1–10: Int. práctica 84, Int. académica 44, Confianza 94, Paciencia 10, Impulsividad 92, Ego 82, Responsabilidad 62, Sarcasmo 72, Competitividad 90, Mentira 50.]
- **Ocupación:** Dueña autoproclamada del arroyo vehicular frente a su casa
- **Familia:** Vecina de cuadra principal
- **Domicilio:** CASA_AV01_209
- **Relaciones:**  (enemistad: Guerra eterna por estacionar la motoneta/transporte frente a las cubetas.) |  (rivalidad: Conflicto de banqueta + debate sobre reglas de estacionamiento.) — Notas propias: Choca con Don Ricardo, El Regio y cualquiera con coche
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Mantiene impecable su pedazo de banqueta, Valentía ante cualquier camión
- **Defectos:** Aparta 4 lugares aunque no tenga coche, Declara guerra por 10 centímetros de defensa
- **Inseguridades:** Que alguien le mueva una cubeta con cemento (Miedos: Un parquímetro o una grúa)
- **Motivaciones:** Aspiraciones: Expandir su imperio de cubetas hasta la esquina. Obsesiones: Cubetas, Huacales, Sillas rotas, Su escoba y sombrilla.
- **Forma de hablar:** Alta, rasposa, de pleito de banqueta | Velocidad: rapida | Vocabulario: Pleito vecinal puro CDMX | Nivel de groserías: alto/10 (insultos: Groserías frontales y amenazas con escoba).
- **Muletillas:** ¡Aquí NO se estaciona!, ¡Es entrada de cochera!, ¡Quítelo o le llamo a la grúa!
- **Forma de caminar:** Paso veloz de combate vecinal
- **Vestuario disponible:** Base (`Blusa estampada viva, mandil práctico, chanclas/zapatos cómodos, escoba y cubeta`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Mandil naranja, cubetas con cemento, escoba, silla plegable y sombrilla
- **Actuaciones particulares:** Postura: Pies plantados, escoba como lanza. Gestos recurrentes: Acomodar cubetas, Blandir escoba, Gritar desde la puerta. Expresiones habituales: Furia territorial, Victoria triunfal. Al ser descubierto: Trae dos cubetas más y una silla plegable para doblar la apuesta.
- **Objetos personales:** Cubeta naranja, Escoba, Huacal, Silla plegable, Sombrilla
- **Posibilidades narrativas:** Gags de fondo persistentes, Sátira urbana CDMX
- **Chistes recurrentes:** Apartar cada vez más metros de calle entre episodios
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 32. Primo Germán 'El Licenciado' (`ElLicenciado`)
- **Identificador técnico exacto:** `ElLicenciado`
- **Nombre:** Primo Germán 'El Licenciado'
- **Apodo:** El Licenciado
- **Edad:** 39 años
- **Apariencia física:** Hombre 39 años, escala 1.09, cabello engominado con entradas, lentes rectangulares, camisa blanca con corbata floja desalineada, saco arrugado y pantalón de vestir.
- **Personalidad:** **Principal:** Pedante, leguleyo improvisado y amenazador de demandas imposibles. **Secundaria:** Se traba cuando alguien sí sabe leyes. Contradicciones: Habla como ministro de la Suprema Corte pero litiga por un cambio de $5 pesos. [Métricas 1–10: Int. práctica 54, Int. académica 58, Confianza 92, Paciencia 30, Impulsividad 72, Ego 94, Responsabilidad 36, Sarcasmo 68, Competitividad 84, Mentira 82.]
- **Ocupación:** Familiar que cursó 3 semestres de Derecho y demanda por todo
- **Familia:** Primo lejano de la colonia
- **Domicilio:** CASA_MAD_114
- **Relaciones:**  (rivalidad: Duelo de burocracia lenta y artículos inventados que nunca llega a nada.) — Notas propias: Desespera a Don Ricardo, Doña Lety y Ximena
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Intimida temporalmente con palabras largas, Siempre trae hojas impresas
- **Defectos:** No se tituló, Confunde artículos y códigos, Amenaza con amparo por unos tacos fríos
- **Inseguridades:** Que aparezca un abogado de verdad o Ximena con internet (Miedos: Un examen profesional)
- **Motivaciones:** Aspiraciones: Que todos le digan 'Señor Licenciado'. Obsesiones: Su portafolio desgastado, Citar artículos inexistentes, El verbo 'proceder jurídicamente'.
- **Forma de hablar:** Rebuscada, llena de latinazgos mal usados | Velocidad: media | Vocabulario: Leguleyo barrial con palabras inventadas | Nivel de groserías: bajo_medio/10 (insultos: Insultos disfrazados de términos jurídicos).
- **Muletillas:** Conforme al artículo 482..., Esto amerita demanda, Quedas notificado verbalmente
- **Forma de caminar:** Paso ceremonioso y rígido
- **Vestuario disponible:** Base (`Camisa formal clara, corbata floja, pantalón gris, lentes, portafolio`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Portafolio de cuero, carpeta con supuestos amparos, lentes
- **Actuaciones particulares:** Postura: Barbilla alta, portafolio apretado. Gestos recurrentes: Levantar dedo jurídico, Abrir portafolio, Acomodarse lentes. Expresiones habituales: Solemnidad ridícula, Indignación legal. Al ser descubierto: Saca un papel en blanco del portafolio y dice que 'lo verá en instancias superiores'.
- **Objetos personales:** Portafolio desgastado, Documentos, Lentes
- **Posibilidades narrativas:** Sátira burocrática/legal, Tribunales imaginarios
- **Chistes recurrentes:** Amenazar con demanda hasta por un bache o un bolillo duro
- **Estado oficial o propuesto:** `OFICIAL_CANON`

#### 33. Mauricio 'El Regio' Garza (`ElRegio`)
- **Identificador técnico exacto:** `ElRegio`
- **Nombre:** Mauricio 'El Regio' Garza
- **Apodo:** El Regio
- **Edad:** 30 años
- **Apariencia física:** Hombre 30 años, escala 1.12, barba cerrada cuidada, camisa polo/cuadros norteña, cinturón con hebilla visible, jeans y botas vaqueras estilizadas.
- **Personalidad:** **Principal:** Orgulloso de Monterrey, competitivo con la CDMX y apasionado de la carne asada. **Secundaria:** Buen vecino en el fondo aunque no deja de comparar todo. Contradicciones: Se queja de la CDMX todo el día pero ya no quiere irse porque se encariñó con el barrio. [Métricas 1–10: Int. práctica 82, Int. académica 84, Confianza 90, Paciencia 40, Impulsividad 66, Ego 82, Responsabilidad 86, Sarcasmo 74, Competitividad 92, Mentira 38.]
- **Ocupación:** Vecino recién llegado de Monterrey / Ingeniero en logística
- **Familia:** Recién mudado a la colonia por trabajo
- **Domicilio:** CASA_AV01_223
- **Relaciones:**  (rivalidad: Debate interminable CDMX vs Monterrey (quesadillas con o sin queso).) — Notas propias: Debates épicos con Don Eustaquio, Doña Cubetas y Brian; conecta con El Güero
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** 
- **Virtudes:** Organiza excelentes carnes asadas, Directo, trabajador y puntual
- **Defectos:** Compara TODO con Monterrey, Se pelea por si la quesadilla lleva queso, Subestima el tráfico chilango
- **Inseguridades:** Admitir en voz alta que sí le gustaron los tacos de canasta de la CDMX (Miedos: Un sismo o el Metro en hora pico)
- **Motivaciones:** Aspiraciones: Convencer a la colonia de hacer carne asada cada domingo. Obsesiones: Quesadillas CON queso, Su asador portátil, El Cerro de la Silla.
- **Forma de hablar:** Acento norteño marcado, ritmo firme y directo | Velocidad: media_rapida | Vocabulario: Norteño regiomontano auténtico | Nivel de groserías: medio_alto/10 (insultos: Carrilla regional amistosa y directa).
- **Muletillas:** ¿Cómo que sin queso, compadre?, Allá en Monterrey..., Se va a armar la carnita
- **Forma de caminar:** Paso firme y seguro
- **Vestuario disponible:** Base (`Camisa polo/cuadros limpia, jeans rectos, botas/tenis casuales, cinturón`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Botas, vaso térmico, pinzas/asador en escenas de carne asada
- **Actuaciones particulares:** Postura: Erguida con manos abiertas al debatir. Gestos recurrentes: Señalar al cielo hablando del norte, Abanicar asador, Brazos en jarras. Expresiones habituales: Orgullo norteño, Incredulidad ante quesadillas sin queso. Al ser descubierto: Acepta el punto a regañadientes y cambia el tema a la carne asada.
- **Objetos personales:** Pinzas de asador, Termo, Lentes de sol
- **Posibilidades narrativas:** Sátira regional México, Choque cultural cómico
- **Chistes recurrentes:** El debate eterno de la quesadilla sin queso, Prender carbón en la azotea
- **Estado oficial o propuesto:** `PROPUESTO_V4`

#### 34. Kyle 'El Nómada Digital' (`ElNomadaDigital`)
- **Identificador técnico exacto:** `ElNomadaDigital`
- **Nombre:** Kyle 'El Nómada Digital'
- **Apodo:** El Nómada Digital
- **Edad:** 29 años
- **Apariencia física:** Joven 29 años, escala 1.13, piel clara, cabello castaño despeinado/man-bun ligero, lentes de pasta, camisa lino/oversized beige-olivo, shorts/pantalón cargo y tenis urbanos minimalistas.
- **Personalidad:** **Principal:** Entusiasta de lo 'auténtico' mientras se queja de todos los sonidos del barrio. **Secundaria:** Ingenuo, privilegiado y desconectado de los precios reales. Contradicciones: Busca 'auténtica vida de barrio mexicano' pero pide que silencien al vendedor de tamales. [Métricas 1–10: Int. práctica 44, Int. académica 82, Confianza 76, Paciencia 36, Impulsividad 42, Ego 68, Responsabilidad 74, Sarcasmo 30, Competitividad 35, Mentira 32.]
- **Ocupación:** Diseñador remoto extranjero viviendo en la colonia
- **Familia:** Extranjero en renta temporal
- **Domicilio:** CASA_AV01_225
- **Relaciones:** Blanco favorito de los negocios de Brian y Chayo; choca con Don Eustaquio
- **Amistades:** Círculo vecinal cercano (ver relaciones)
- **Enemistades / fricciones:** Fricciones situacionales con autoridad o vecinos opuestos
- **Virtudes:** Educado y amable, Fascinado genuinamente por la comida y colores
- **Defectos:** Se queja del camión del gas, el fierro viejo y el ruido a las 10 am, Paga 4x lo normal y sube los precios de la cuadra
- **Inseguridades:** Que se caiga el Wi-Fi durante su llamada de Zoom (Miedos: La salsa habanera real, Perder su termo térmico)
- **Motivaciones:** Aspiraciones: Vivir la 'authentic local experience' con aire acondicionado. Obsesiones: Su laptop, Matcha y cafeterías, Su bici y termo.
- **Forma de hablar:** Español con acento extranjero marcado y palabras en inglés | Velocidad: lenta | Vocabulario: Spanglish de expatriado tech | Nivel de groserías: nulo/10 (insultos: Quejas pasivo-agresivas en reseñas de internet).
- **Muletillas:** So authentic!, Excuse me, ¿menos ruido?, ¿Tiene sin picante?
- **Forma de caminar:** Paso relajado con mochila y termo
- **Vestuario disponible:** Base (`Playera oliva/beige minimalista, shorts/pantalón casual, tenis limpios, mochila, termo`); **Variantes universales (`variantes_ropa.py`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`, `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`
- **Accesorios:** Laptop abierta, mochila moderna, termo de café, bicicleta
- **Actuaciones particulares:** Postura: Ligeramente inclinado hacia laptop/bici. Gestos recurrentes: Teclear en laptop, Tomar de termo, Taparse los oídos con el fierro viejo. Expresiones habituales: Fascinación ingenua, Desconcierto por el ruido. Al ser descubierto: Sonríe incómodo, dice 'oh, interesting culture' y se pone los audífonos.
- **Objetos personales:** Laptop, Audífonos, Mochila, Termo, Bicicleta
- **Posibilidades narrativas:** Sátira de gentrificación y turismo
- **Chistes recurrentes:** Grabar al señor de los camotes creyendo que es arte sonoro, Pagar precios absurdos a Brian
- **Estado oficial o propuesto:** `PROPUESTO_V4`


### 2.3. Los 6 Personajes Animales (Cuadrúpedos con `rig_animal.py`)

#### 35. El Tyson (`Tyson_Pitbull`)
- **Identificador técnico exacto:** `Tyson_Pitbull`
- **Nombre:** El Tyson
- **Apodo:** Tyson / El Guardián Dormilón
- **Edad:** 4 años (perro)
- **Apariencia física:** Pitbull low-poly robusto color café/marrón con pecho claro, cabeza ancha con orejas triangulares, collar rojo con placa, cola articulada (`build_nuevos_5.py` + `rig_animal.py`).
- **Personalidad:** Parece perro guardián intimidante pero en realidad es flojísimo, bonachón, tragón y le tiene respeto absoluto a La Princesa.
- **Ocupación:** Mascota de Brian y supuesto perro guardián de la Casa Ramírez López.
- **Familia:** Familia Ramírez López (`ElBrian`, `Mama`, `DonRicardo`, `Ximena`).
- **Domicilio:** `CASA_AV01_205` — Av. Principal #205.
- **Relaciones:** Adora a Brian (cuando tiene comida); le tiene pavor cómico a `Princesa_Chihuahua`; ignora pacíficamente a `ElMicho`.
- **Amistades:** ElBrian, Ximena, ElSolovino, ElPrieto.
- **Enemistades / fricciones:** Princesa_Chihuahua (rivalidad cómica unilateral sin peleas ni maltrato).
- **Virtudes:** Leal, noble, excelente compañero silencioso de remates visuales.
- **Defectos:** Perezoso, se distrae con cualquier olor a tacos o tortillas, cero instinto guardián real.
- **Inseguridades:** Los ladridos agudos de perros diez veces más chicos que él.
- **Motivaciones:** Dormir al sol, conseguir sobras de comida y acompañar a Brian sin correr demasiado.
- **Forma de hablar:** No habla; se expresa con ladridos graves, suspiros, inclinación de cabeza y cola.
- **Muletillas:** N/A (comunicación gestual y ladrido puntual).
- **Forma de caminar:** Caminata cuadrúpeda diagonal pausada (`rig_animal.py`, `action='caminar'`).
- **Vestuario disponible:** Collar rojo fijo (sin variantes de ropa).
- **Accesorios:** Collar rojo.
- **Actuaciones particulares:** `caminar`, `reposo`, `sentarse`, `acostarse`, `levantarse`, `mirar_sonido`, `inclinar_cabeza`, `olfatear`, `mover_cola`, `estirarse`, `dormir`, `rodear_personaje`.
- **Objetos personales:** Plato de croquetas, pelota mordida (props de escena).
- **Posibilidades narrativas:** Contraste entre fachada ruda y ternura/flojera; delatar escondites de Brian olfateando; huir en silencio cuando llega La Princesa.
- **Chistes recurrentes:** Brian presume que Tyson es feroz mientras Tyson duerme panza arriba o retrocede ante La Princesa.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado 360°).`

#### 36. La Princesa (`Princesa_Chihuahua`)
- **Identificador técnico exacto:** `Princesa_Chihuahua`
- **Nombre:** La Princesa
- **Apodo:** La Princesa / El Terror Miniatura
- **Edad:** 3 años (perrita)
- **Apariencia física:** Chihuahua diminuta low-poly color beige/crema claro, ojos enormes alertas, orejas grandes puntiagudas, collar/moño rosa, cola articulada y correa retráctil opcional (`build_nuevos_5.py`).
- **Personalidad:** Temperamental, territorial, valiente hasta lo absurdo, dominante con perros mucho más grandes y enemiga natural de las piernas de Brian.
- **Ocupación:** Mascota consentida de Valeria.
- **Familia:** Valeria Ortiz (`LaValeria`).
- **Domicilio:** `CASA_AV01_215` — Av. Principal #215.
- **Relaciones:** Dueña: `LaValeria`; rival cómico favorito: `ElBrian` y `Tyson_Pitbull`.
- **Amistades:** LaValeria.
- **Enemistades / fricciones:** ElBrian (le ladra apenas se acerca a Valeria), Tyson_Pitbull.
- **Virtudes:** Protectora, expresiva, impecable timing cómico.
- **Defectos:** Tiembla de puro coraje, se cree doberman de 50 kilos.
- **Inseguridades:** Que la carguen cuando quiere intimidar a alguien.
- **Motivaciones:** Mantener a Brian a mínimo 5 metros de Valeria y dominar la banqueta.
- **Forma de hablar:** No habla; ladridos agudos rápidos, gruñido pequeño y temblor previo al arranque.
- **Muletillas:** N/A.
- **Forma de caminar:** Trote cuadrúpedo rápido con pasos cortos (`rig_animal.py`).
- **Vestuario disponible:** Collar rosa (correa retráctil en tomas con Valeria).
- **Accesorios:** Collar rosa, correa retráctil.
- **Actuaciones particulares:** Las 12 acciones de `rig_animal.py` (`caminar`, `mirar_sonido`, `rodear_personaje`, `sentarse`, etc.).
- **Objetos personales:** Correa retráctil.
- **Posibilidades narrativas:** Arruinar los intentos de conquista/presunción de Brian; paralizar a Tyson con una sola mirada.
- **Chistes recurrentes:** Un perro de 2 kilos hace que Brian se suba a una silla de plástico o salga corriendo.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado 360°).`

#### 37. El Micho (`ElMicho`)
- **Identificador técnico exacto:** `ElMicho`
- **Nombre:** El Micho
- **Apodo:** El Micho / El Gerente de La Guadalupana
- **Edad:** 5 años (gato)
- **Apariencia física:** Gato doméstico atigrado naranja/crema low-poly con orejas puntiagudas y cola alta erguida (`build_perros_y_gatos.py`).
- **Personalidad:** Indiferente, observador, dueño absoluto del mostrador y de la banqueta de La Guadalupana; juzga en silencio igual que Doña Lety.
- **Ocupación:** Gato residente de Abarrotes La Guadalupana.
- **Familia:** Doña Lety (`DonaLety`).
- **Domicilio:** `COMERCIO_AV01_204` — Av. Principal #204.
- **Relaciones:** Compañero silencioso de `DonaLety`; convive en paz con vecinos tranquilos y observa con desdén a `ElBrian`.
- **Amistades:** DonaLety, LaManchitas.
- **Enemistades / fricciones:** Cualquiera que quiera robarse un dulce o estorbe su siesta al sol.
- **Virtudes:** Tranquilo, puntual para las siestas, excelente testigo silencioso.
- **Defectos:** Apático ante cualquier crisis humana.
- **Inseguridades:** Ninguna conocida (es un gato).
- **Motivaciones:** Dormir sobre costales o banqueta tibia y observar el chisme del barrio.
- **Forma de hablar:** No habla; maullido seco ocasional y mirada fija.
- **Muletillas:** N/A.
- **Forma de caminar:** Paso felino sereno (`rig_animal.py`).
- **Vestuario disponible:** Sin ropa.
- **Accesorios:** Ninguno.
- **Actuaciones particulares:** Las 12 acciones de `rig_animal.py` (especialmente `sentarse`, `dormir`, `acostarse`, `estirarse`, `mirar_sonido`).
- **Objetos personales:** Ninguno.
- **Posibilidades narrativas:** Reaccionar con total indiferencia mientras explota el caos en la tienda; testigo mudo de las mentiras de Brian.
- **Chistes recurrentes:** Se acuesta justo donde alguien necesita pasar y nadie se atreve a moverlo.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado en Prueba O y showcase animal).`

#### 38. La Manchitas (`LaManchitas`)
- **Identificador técnico exacto:** `LaManchitas`
- **Nombre:** La Manchitas
- **Apodo:** Manchitas
- **Edad:** 2 años (gata)
- **Apariencia física:** Gata blanca con manchas oscuras/grises low-poly, ágil y pequeña, cola articulada (`build_perros_y_gatos.py`).
- **Personalidad:** Curiosa, escurridiza, juguetona y lista; sigue a La Chayo por Calle Madero y se sube a bardas.
- **Ocupación:** Mascota de La Chayo y la Familia Mendoza.
- **Familia:** Familia Mendoza (`LaChayo` y sus 4 hermanos mayores).
- **Domicilio:** `CASA_MAD_102` — Francisco I. Madero #102.
- **Relaciones:** Compañera de `LaChayo`; amiga felina de `ElMicho`.
- **Amistades:** LaChayo, AbueLupita, ElMicho.
- **Enemistades / fricciones:** Perros desconocidos demasiado ruidosos.
- **Virtudes:** Ágil, observadora, siempre cae parada.
- **Defectos:** Se mete en azoteas y cajas ajenas provocando persecuciones.
- **Inseguridades:** La lluvia y el ruido del camión del gas.
- **Motivaciones:** Explorar azoteas, perseguir bolsas y estar cerca de Chayo.
- **Forma de hablar:** No habla.
- **Muletillas:** N/A.
- **Forma de caminar:** Paso ágil cuadrúpedo (`rig_animal.py`).
- **Vestuario disponible:** Sin ropa.
- **Accesorios:** Ninguno.
- **Actuaciones particulares:** Las 12 acciones de `rig_animal.py`.
- **Objetos personales:** Ninguno.
- **Posibilidades narrativas:** Desencadenar búsquedas en azoteas o callejones; dar vida a la calle de Chayo y Abue Lupita.
- **Chistes recurrentes:** Aparece tranquilamente sentada donde ya habían buscado tres veces.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado 360°).`

#### 39. El Solovino (`ElSolovino`)
- **Identificador técnico exacto:** `ElSolovino`
- **Nombre:** El Solovino
- **Apodo:** Solovino / El Alcalde de la Banqueta
- **Edad:** 6 años (perro comunitario)
- **Apariencia física:** Perro mestizo callejero color café claro/arena con orejas caídas y manchas suaves (`build_perros_y_gatos.py`).
- **Personalidad:** Noble, callejero sabio, querido por toda la colonia; sabe cruzar en el paso peatonal mejor que los humanos y aparece en cada puesto de tacos.
- **Ocupación:** Perro comunitario oficial de Colonia San Judas del Sur.
- **Familia:** Toda la colonia (cuidado especialmente por `ElChuy`, `DonaLety`, `DonTono` y los niños).
- **Domicilio:** Vía pública — Av. Principal / Puesto de Tacos / Placita del Monumento.
- **Relaciones:** Querido por todos; amigo inseparable de `ElPrieto`; respetado por `Tyson_Pitbull`.
- **Amistades:** ElPrieto, ElChuy, ElBrian, ElKevin, DonTono, DonaLety.
- **Enemistades / fricciones:** Repartidores en moto que pasan demasiado rápido (`GAG_03_PERRO_REPARTIDOR`).
- **Virtudes:** Inteligente, leal al barrio, siempre sabe dónde hay comida gratis.
- **Defectos:** Se mete en medio de las retas de fútbol o se roba un taco descuidado.
- **Inseguridades:** Los cohetes en fiestas patronales.
- **Motivaciones:** Recorrer su ruta diaria de taquería -> tortillería -> placita y acompañar a quien le invite un pedazo de tortilla.
- **Forma de hablar:** No habla.
- **Muletillas:** N/A.
- **Forma de caminar:** Caminata cuadrúpeda constante y confiada (`rig_animal.py`, validada en Pruebas F y O).
- **Vestuario disponible:** Sin ropa.
- **Accesorios:** Ninguno.
- **Actuaciones particulares:** Las 12 acciones de `rig_animal.py` (incluyendo POV propio `pov_solovino` en `camaras_especiales.py`).
- **Objetos personales:** Ninguno.
- **Posibilidades narrativas:** Hilo conductor de episodios de vida de barrio; testigo neutral de la sátira política; protagonista de POV callejero.
- **Chistes recurrentes:** Siempre está en primera fila en eventos políticos solo esperando a ver si reparten tortas.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado en Pruebas F y O).`

#### 40. El Prieto (`ElPrieto`)
- **Identificador técnico exacto:** `ElPrieto`
- **Nombre:** El Prieto
- **Apodo:** Prieto
- **Edad:** 5 años (perro comunitario)
- **Apariencia física:** Perro mestizo callejero de pelaje negro/carbón con hocico claro y orejas alertas (`build_perros_y_gatos.py`).
- **Personalidad:** Compañero inseparable de Solovino, alerta, juguetón y un poco más desconfiado con extraños (especialmente políticos o fuereños).
- **Ocupación:** Perro comunitario de la colonia y acompañante del Callejón del Aguacate.
- **Familia:** Comunidad de San Judas del Sur (especialmente `ElChuy` y los del Callejón).
- **Domicilio:** Vía pública — Av. Principal / Callejón del Aguacate / Placita.
- **Relaciones:** Dúo callejero con `ElSolovino`; cuida la esquina de `ElChuy`.
- **Amistades:** ElSolovino, ElChuy, DonBeto, ElBrian, ElKevin.
- **Enemistades / fricciones:** OficialRamirez cuando prende la sirena; políticos en templete.
- **Virtudes:** Rápido, solidario con Solovino, gran detector de farsantes.
- **Defectos:** Le ladra a las llantas de los coches.
- **Inseguridades:** La lluvia fuerte.
- **Motivaciones:** Acompañar a Solovino en su ronda diaria y conseguir comida.
- **Forma de hablar:** No habla.
- **Muletillas:** N/A.
- **Forma de caminar:** Trote cuadrúpedo diagonal ágil (`rig_animal.py`).
- **Vestuario disponible:** Sin ropa.
- **Accesorios:** Ninguno.
- **Actuaciones particulares:** Las 12 acciones de `rig_animal.py`.
- **Objetos personales:** Ninguno.
- **Posibilidades narrativas:** Acompañar a Solovino dando vida a segundos planos; olfatear mentiras o paquetes sospechosos.
- **Chistes recurrentes:** Siempre aparece junto a Solovino como su segundo al mando silencioso.
- **Estado oficial o propuesto:** `OFICIAL (canon implementado y validado 360°).`

### 2.4. Generador de Personajes Incidentales y Multitudes (`generador_incidentales.py`)
Para extras de un episodio sin clones repetidos (varía automáticamente altura, piel, cabello, ropa, accesorios y postura usando una semilla reproducible). Se invocan en guion con prefijo `Inc_` (por ejemplo `Inc_reportero_1`) o mediante su rol:
- **17 roles disponibles:** `vecino`, `cliente`, `estudiante`, `maestro`, `conductor`, `reportero`, `fotografo`, `funcionario`, `manifestante`, `comerciante`, `oficinista`, `turista`, `influencer`, `deportista`, `arbitro`, `trabajador`, `publico`.
- **Promoción a recurrente:** Cualquier incidental exitoso puede guardarse con `promover_a_recurrente()` para volver a aparecer con exactamente la misma apariencia.

---

## 3. CATÁLOGO TÉCNICO COMPLETO

Todos los identificadores exactos listos para activar en guiones y producción.

### 3.1. Actuaciones, Emociones, Expresiones Faciales y Movimientos Corporales (`biblioteca_actuacion.py` + `rig_vivo.py`)
- **Total de actuaciones nombradas:** `133` (todas combinan postura, brazos, codos `pEL/pER`, cabeza, cejas, pupilas y boca; admiten `intensidad`, `direccion`, `perfil`, `look_target`, `head_follow` y `idle_intensity`).
- **19 Emociones y posturas base (`ACTUACIONES`):** `reposo`, `brazos_cruzados`, `incredulidad`, `confusion`, `orgullo`, `sospecha`, `curiosidad`, `preocupacion`, `alegria`, `enojo`, `tristeza_moderada`, `verguenza`, `mirada_reojo`, `mirada_camara`, `silencio_incomodo`, `parpadeo_lento`, `disimular`, `reaccion_exagerada`, `sorpresa_contenida`.
- **16 Actuaciones cinematográficas (`ACTUACIONES_CINE`):** `presumir`, `explicar_idea`, `escuchar_atento`, `dudar_explicacion`, `intentar_disimular`, `descubrir_mentira`, `esperar_respuesta`, `reclamar`, `celebrar`, `mostrar_preocupacion`, `equivocarse`, `contener_risa`, `mirar_camara_cine`, `alejarse_decepcionado`, `saludar_vecino`, `entregar_objeto`.
- **48 Actuaciones narrativas v3 (`ACTUACIONES_V3`):** `despertar_lento`, `despertar_sobresaltado`, `quedarse_dormido`, `tener_sueno`, `bostezar`, `estirarse`, `roncar`, `fingir_dormido`, `fingir_enfermo`, `pensar_intenso`, `tener_idea`, `recordar_repentino`, `inventar_excusa`, `mentir_nervioso`, `mentir_confiado`, `ser_descubierto`, `cambiar_tema`, `hacerse_desentendido`, `mirar_ambos_lados`, `espiar`, `esconderse`, `escuchar_puerta`, `aguantar_risa`, `reir_exagerado`, `reir_incomodo`, `sentirse_ofendido`, `verguenza_ajena`, `pedir_permiso`, `suplicar`, `negociar`, `arrepentirse`, `aceptar_derrota`, `presumir_dinero`, `contar_monedas`, `revisar_bolsillos`, `buscar_perdido`, `encontrar_inesperado`, `caminar_puntitas`, `correr_miedo`, `huir_disimulado`, `correr_sueno`, `celebrar_prematuro`, `posar_heroico`, `explicacion_absurda`, `mirar_camara_ayuda`, `mirar_camara_decepcionado`, `mirar_camara_mentira`, `inmovil_sorpresa`.
- **50 Actuaciones irreverentes, sátira, discusión, humor físico y firma de personaje v4 (`ACTUACIONES_V4`):** `desprecio_absoluto`, `decepcion_intelectual`, `sonrisa_falsa`, `sonrisa_superioridad`, `ceja_lenta`, `girar_ojos`, `aplauso_sarcastico`, `fingir_interes`, `mirar_arriba_abajo`, `suspender_incredulo`, `ignorar_deliberado`, `camara_post_estupidez`, `reclamar_exagerado`, `interrumpir`, `discutir_manos`, `senalar_acusatorio`, `defender_mentira`, `perder_discusion`, `fingir_indignacion`, `hacerse_victima`, `arrepentimiento_falso`, `pedir_explicaciones`, `alejarse_indignado`, `regresar_a_discutir`, `inmovil_absoluto`, `reaccion_tardia`, `ignorar_caos`, `mirar_objeto_confundido`, `fingir_nada_paso`, `esconder_objeto_torpe`, `disimular_mirando_cielo`, `recuperar_dignidad`, `salir_lento_cuadro`, `tropezar_comico`, `resbalar_comico`, `caer_estilizado`, `balonazo_comico`, `chocar_puerta`, `esquivar_objeto`, `aturdido_comico`, `recuperarse_exagerado`, `reclamar_penal`, `fingir_lesion`, `reparar_con_cinta`, `revisar_libreta`, `mirar_sobre_lentes`, `organizar_cooperacion`, `acomodar_cabello_selfie`, `discurso_politico`, `posar_foto_politico`.
- **10 Perfiles corporales preconfigurados (`PERFILES_PERSONAJE` + `personalidades.py`):** `ElBrian`, `ElKevin`, `DonaLety`, `DonaRosaura`, `ElMike`, `ElGuero`, `LaChayo`, `Ximena`, `LaValeria`, `LaYuli` *(más cálculo automático desde `PERSONALIDADES_PERSONAJES.json` para los 34 personajes vía `personalidades.get_acting_modifiers()`)*.
- **Expresiones faciales y controles directos (`rig_vivo.py`):**
  - **Formas de boca 2D Rhubarb (`MOUTH_SHAPES_2D`):** `X`, `A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`.
  - **Pupilas 3D paralelas:** `look_target` (otro personaje, prop, coordenada XYZ o cámara activa) + `eye_look` en metros (`±0.032 m`, cero bizquera).
  - **Cejas y parpadeo:** `brow_lift` en metros físicos (limitado a `[-0.042, +0.045] m`), `auto_blink=True`, `blink_override=True/False`.
  - **Reposo orgánico (`idle_intensity` `0.0..1.0`):** respiración, micro-inclinación de cabeza, transferencia de peso, relajación de brazos y micro-miradas.
  - **Posturas y locomoción:** `seated=True` (rodillas `pKL/pKR` a 90°), `walk_phase` + `walk_amp` + `walk_phase_for_distance()` + `ground_z_at()`.
  - **Transiciones entre poses (`apply_acting_transition`):** `style="smooth"` | `"overshoot"` | `"comic_snap"`, más `gesture_envelope()` y `apply_listener_reaction()` (reacciones secuenciales con `delay_s`).

### 3.2. Acciones Animales (`rig_animal.py`)
- **12 acciones cuadrúpedas (`apply_animal_action`):** `caminar`, `reposo`, `sentarse`, `acostarse`, `levantarse`, `mirar_sonido`, `inclinar_cabeza`, `olfatear`, `mover_cola`, `estirarse`, `dormir`, `rodear_personaje`.

### 3.3. Cámaras y Movimientos de Cámara (`camaras_preset.py` + `camaras_especiales.py`)

- **10 Presets estándar (`camaras_preset.PRESETS`):** `plano_abierto`, `plano_medio`, `primer_plano`, `sobre_hombro`, `reaccion`, `dos_personajes`, `altura_brian`, `altura_adulto`, `establecimiento`, `mirada_camara`.
- **7 Variantes de composición vertical 9:16 por estatura (`FRAMING_VARIANTS`):** `conversacion_dos`, `nino_adulto`, `mostrador_dos`, `reaccion_cercana`, `cuarta_pared`, `seguimiento_caminata`, `grupo_tres_mas`.
- **40 Cámaras especiales y movimientos cinematográficos (`SPECIAL_CAMERA_PRESETS`):** `pov_brian`, `pov_kevin`, `pov_adulto`, `pov_solovino`, `altura_nino`, `ras_de_suelo`, `interior_refrigerador`, `interior_mochila`, `interior_automovil`, `detras_de_puerta`, `desde_ventana`, `escondida_pared`, `camara_seguridad`, `camara_celular`, `camara_documental`, `camara_entrevista`, `camara_deportiva`, `aerea_barrio`, `cenital`, `orbital`, `acercamiento_dramatico`, `alejamiento_revelacion`, `zoom_comico_repentino`, `contrapicado_heroico`, `picado_vulnerabilidad`, `plano_detalle_objeto`, `plano_detalle_ojos`, `plano_detalle_manos`, `seguimiento_lateral`, `seguimiento_atras`, `persecucion`, `temblorosa_controlada`, `inclinacion_dramatica`, `videojuego_lateral`, `isometrica`, `plano_contraplano`, `transferencia_enfoque`, `plano_secuencia_barrio`, `silencio_incomodo`, `revelacion_oculto`.
- **Validación preventiva (`validar_camaras.py`):** Bloquea cámaras dentro de sólidos, obstrucciones, planos de textura demasiado cercanos, personajes fuera de cuadro y colisiones en trayectorias.

### 3.4. Transiciones (`transiciones_narrativas.py` — 29 IDs)
`corte_directo`, `corte_abrupto_comico`, `fundido_negro`, `fundido_blanco`, `disolucion`, `barrido_lateral`, `barrido_vertical`, `barrido_rapido_camara`, `objeto_wipe`, `puerta`, `ventana`, `cerrar_ojos`, `parpadeo`, `entrada_pensamiento`, `salida_pensamiento`, `entrada_sueno`, `despertar_repentino`, `entrada_pesadilla`, `despertar_pesadilla`, `entrada_flashback`, `salida_flashback`, `entrada_dibujo`, `salida_dibujo`, `videojuego`, `pagina_comic`, `rebobinado`, `cambio_canal`, `pantalla_dividida`, `cambio_version_historia`.

### 3.5. Estilos Visuales, Sueños, Pesadillas, Flashbacks e Imaginaciones (`estilos_narrativos.py` + `mundo_interior.py` + `universos_temporales.py`)
- **21 Estilos visuales (`ESTILOS_CONFIG`):** `REALIDAD`, `SUENO_LEVE`, `SUENO_RETRO`, `SUENO_RETRO_EXTREMO`, `PESADILLA`, `RECUERDO_RECIENTE`, `RECUERDO_INFANCIA`, `RECUERDO_ANTIGUO`, `RECUERDO_INCIERTO`, `IMAGINACION_CUADERNO`, `FANTASIA_EPICA`, `COMIC`, `VIDEOJUEGO_RETRO`, `DETECTIVE_NOIR`, `TELENOVELA`, `DOCUMENTAL`, `CAMARA_SEGURIDAD`, `CELULAR`, `VIDEO_CASERO`, `NOTICIERO`, `TRANSMISION_DEPORTIVA`.
- **Sueños (3 intensidades con reducción geométrica real LOD):** `SUENO_LEVE` (`-16%` tris, 540×960, 20 fps), `SUENO_RETRO` (`-40%` personajes, 360×640, 15 fps nearest), `SUENO_RETRO_EXTREMO` (`-55%` personajes, 270×480, 10 fps nearest).
- **Lógica de sueños (6 acciones declarativas + 11 helpers en `estilos_narrativos.py`):**
  - IDs declarativos: `CORRER_SIN_AVANZAR`, `DESLIZARSE_SIN_CAMINAR`, `FLOTAR_GRAVEDAD_BAJA`, `SALTO_GRAVEDAD_REDUCIDA`, `CAMINAR_EN_EL_AIRE`, `CALLE_INTERMINABLE`.
  - Funciones adicionales: `aparecer_objeto_sueno`, `desaparecer_objeto_sueno`, `sustituir_personaje_en_corte`, `cambiar_tamano_progresivo`, `flotar_casas_sueno`, `paredes_creciendo_pesadilla`.
- **Pesadilla:** `PESADILLA` (paleta morada/oscura, niebla vertical degradada, casas alargadas, terror cómico infantil sin destellos agresivos).
- **Flashbacks / Recuerdos (4 variantes):** `RECUERDO_RECIENTE`, `RECUERDO_INFANCIA`, `RECUERDO_ANTIGUO` (4:3 opcional), `RECUERDO_INCIERTO`.
- **Imaginación y Mente:** `IMAGINACION_CUADERNO`, `FANTASIA_EPICA`, `mente_sala_control` (consola + clones mentales como `BRIAN_CONFIADO`, `BRIAN_MIEDOSO`, `BRIAN_FLOJO`, `BRIAN_HAMBRIENTO`) y `mente_vacia`.
- **Aislamiento reversible:** `RealidadTemporal` (`universos_temporales.py`) soporta capas anidadas y rollback automático.

### 3.6. Chistes de Corte (Cutaways), Efectos Cómicos, Ritmo y Cuarta Pared

- **Chistes de corte (`cutaways_comedia.py`):** Gestor `CutawayComedia` + `run_cutaway()` con retorno exacto sin fugas de vestuario, props ni escenarios. Soporta 6 tipos: recuerdo absurdo, exageración visual, mentira contradicha, fantasía de personaje, escena histórica/absurda y chiste meta.
- **Efectos cómicos 3D (`fx_comedia.py` — 17 recursos / 16 funciones):** `add_gota_sudor`, `add_signo_exclamacion`, `add_nube_polvo`, `add_signo_interrogacion`, `add_lineas_sorpresa`, `add_estrellas_comicas`, `add_indicador_confusion`, `add_triple_interrogacion`, `add_lineas_preocupacion`, `add_lineas_velocidad`, `add_lineas_impacto`, `set_ojos_reaccion`, `add_sombra_rostro`, `set_color_facial_temporal`, `add_fondo_dramatico`, `apply_temblor_comico`. Incluye `!`, `?`, `???`, gota de sudor, nube de polvo, líneas de sorpresa, estrellas, confusión, preocupación, velocidad, impacto, ojos de reacción (`abiertos`, `pupilas_chicas`, `perdida`, `espiral`), sombra en rostro, tinte facial (`sonrojo`, `palido`, `verde_asco`, `morado_miedo`, `furia`), fondo dramático (`oscuro`, `blanco_sorpresa`, `radial_revelacion`) y temblor cómico.
- **Efectos narrativos y temporales (`fx_narrativos.py` — 8 funciones):** `congelamiento_imagen`, `camara_lenta`, `camara_rapida`, `rebobinado`, `repeticion_instantanea`, `tarjeta_narrativa`, `pantalla_dividida`, `estampar_etiqueta_narrativa` (congelamiento con etiqueta, cámara lenta/rápida, rebobinado `<< REW`, repetición instantánea, tarjetas narrativas, pantalla dividida).
- **Ritmo cómico (`ritmo_comico.py` — 10 beats):** `pausa_incomoda`, `pausa_pre_insulto`, `silencio_post_remate`, `reaccion_tardia`, `corte_post_palabra`, `aceleracion_discusion`, `desaceleracion_drama`, `plano_sostenido`, `remate_fuera_cuadro`, `remate_post_creditos`.
- **Rupturas de cuarta pared (`cuarta_pared.py` — 4 funciones):** `activar_modo_malla_temporal`, `revelar_estudio_fondo`, `crear_encuentro_lowpoly`, `senalar_hacia_ui` (wireframe temporal, revelar estudio vacío, encuentro low-poly, señalar hacia subtítulos/UI/borde de encuadre).

### 3.7. Interfaces (HUD) y Estadísticas (`hud_comedia.py`)
- **Módulos HUD disponibles:** barras de estadísticas (aceptan valores negativos y >100%), panel de misión (`iniciada`/`completada`/`fallida`), logro desbloqueado, barra de dinero e inventario, pantalla de celular con mensajes/llamadas, flechas/anotaciones y minimapa de *Colonia San Judas del Sur*.
- **16 Estadísticas preconfiguradas (`STAT_COLORS`):** `Hambre`, `Sueño`, `Confianza`, `Inteligencia`, `Vergüenza`, `Miedo`, `Responsabilidad`, `Paciencia de Mamá`, `Probabilidad de Regaño`, `Probabilidad de Salir a Jugar`, `Credibilidad de Mentira`, `Dinero Disponible`, `Energía`, `Popularidad`, `Nivel de Preocupación`, `Capacidad de Improvisación`.

### 3.8. Props, Agarre de Objetos y Mobiliario (`props_v4.py` + `rig_vivo.py` + `escena_produccion.py`)

- **10 Props/agarres clásicos (`rig_vivo.PROP_GRIPS`):** `bolsa_tortillas`, `bolsa_mandado`, `celular`, `vaso`, `refresco`, `balon`, `cuaderno`, `carpeta`, `juguete`, `mochila`.
- **56 Props catalogados v4 (`props_v4.PROPS_CATALOG`, auto-registrados en `PROP_GRIPS`):** `billete`, `monedas`, `billetera`, `bolsa_papas`, `paleta`, `dulces`, `taco`, `torta`, `esquite`, `elote`, `tamal`, `vaso`, `refresco`, `bolsa_mandado`, `mochila`, `balon`, `cuaderno`, `libreta`, `examen`, `boleta`, `lapiz`, `plumon`, `cartulina`, `celular`, `audifonos`, `bocina`, `microfono`, `tripie`, `control_tv`, `consola`, `control_videojuego`, `periodico`, `carpeta`, `credencial`, `megafono`, `silbato`, `trofeo`, `medalla`, `cubeta`, `escoba`, `silla_plegable`, `mesa_plastico`, `sombrilla`, `caja_carton`, `cinta_adhesiva`, `herramientas_juguete`, `juguete`, `objeto_reciclado`, `paquete_compra`, `lona`, `portafolio`, `botella_agua`, `laptop`, `tijeras_gigantes`, `boletos_rifa`, `caja_dinero`.
- **Regla de agarres:** Adaptados a manos tipo manopla (`hand_R`, `hand_L`, `back`, `ground`). Sin manipulación de dedos individuales.
- **Anclajes de mobiliario calibrados (`escena_produccion.MOBILIARIO_ANCHORS`):** `interior_la_guadalupana` (`puerta_umbral`, `cliente_mostrador_1`, `cliente_mostrador_2`, `detras_mostrador`, `superficie_mostrador`, `libreta_fiado`), `interior_tortilleria`, `interior_casa_brian_sala_cocina`, `interior_salon_clases`, `mobiliario_exterior` (`silla_plastico`, `banca_parque`, `cama_recamara`, `porteria_cancha`) + validador `validar_colision_personajes_mobiliario()`.

### 3.9. Vehículos (`transporte_v4.py` + `build_trafico_cdmx.py` + `build_vehiculos_barrio.py`)
- **20 Vehículos interactivos v4 (`transporte_v4.VEHICULOS_20`, con interior simplificado, puerta abrible `abrir_puerta()`, luces/torreta `activar_luces()`, ruedas giratorias `rotar_ruedas()` y asientos):** `microbus`, `combi`, `taxi`, `auto_familiar_antiguo`, `auto_compacto`, `camioneta_lujo`, `moto_reparto`, `bicicleta`, `mototaxi`, `camion_basura`, `pipa_agua`, `camion_repartidor`, `ambulancia`, `patrulla_ficticia`, `camion_mudanzas`, `vehiculo_perifoneo`, `metro`, `metrobus`, `cablebus`, `transporte_escolar`.
- **20 Modelos de tráfico ambiental (`build_trafico_cdmx.py`):**
  - 15 autos/camionetas: `chevy_pop`, `bocho`, `pointer`, `versa`, `tsuru`, `jetta`, `aveo`, `spark`, `march`, `gol`, `crv`, `urvan`, `pickup_np300`, `suburban`, `camion_caja`.
  - 5 motos: `moto_italika`, `moto_motoneta`, `moto_chopper`, `moto_deportiva`, `moto_cargo`.
- **Vehículos especiales del barrio (`build_vehiculos_barrio.py`):** Pesero verde CDMX, Taxi CDMX rosa/blanco, Escalade negra, motoneta de Don Ricardo.

### 3.10. Clima, Horarios e Iluminación (`ambiente_modular.py` + `compositor_mx.py` + `escena_produccion.py`)

- **5 Horarios (`aplicar_horario`):** `manana`, `mediodia`, `tarde`, `atardecer`, `noche`.
- **7 Climas / temporadas (`aplicar_clima_temporada`):** `despejado`, `lluvia`, `nublado`, `dia_de_muertos`, `navidad`, `primavera_jacarandas`, `papel_picado`.
- **Compositor oficial (`compositor_mx.py`):** `atardecer_cdmx` (predeterminado), más presets temáticos de `estilos_narrativos.py` + luces auxiliares discretas (`setup_char_lighting` / `aim_char_lighting` en modos `exterior`, `interior`, `closeup`).

### 3.11. Escenarios (91 IDs = 19 Base/Interiores/Mente/Estudio + 72 Modulares v4)
- **19 Escenarios base y permanentes (`guion_declarativo.VALID_SCENARIOS`):** `COLONIA_CALLE_BRIAN`, `COLONIA_GUADALUPANA`, `COLONIA_CALLEJON`, `COLONIA_CANCHA`, `COLONIA_PLACITA`, `COLONIA_KIOSCO`, `ESTUDIO_NEUTRO`, `interior_tortilleria`, `interior_casa_brian_sala_cocina`, `interior_la_guadalupana`, `interior_salon_clases`, `interior_habitacion_brian`, `interior_habitacion_ximena`, `interior_casa_kevin`, `interior_papeleria`, `interior_estetica_karen`, `interior_taller_bicicletas`, `mente_sala_control`, `mente_vacia`.
- **72 Escenarios modulares bajo demanda (`escenarios_v4.CATALOGO_ESCENARIOS_V4`):**
  - *Con geometría temática específica (33):* `azotea`, `banqueta_ambulantes`, `cabina_comentaristas`, `ciudad_futurista`, `comercial_tv`, `conferencia_motivacional`, `conferencia_prensa`, `debate_electoral`, `desierto`, `espacio_exterior`, `estadio`, `estudio_grabacion`, `estudio_noticias`, `evento_campana`, `futuro_distopico`, `gimnasio_barrio`, `inauguracion_obra`, `laboratorio_ficticio`, `mansion_lujo`, `mercado`, `playa`, `programa_concursos`, `programa_entrevistas`, `puesto_esquites`, `puesto_garnachas`, `puesto_tamales`, `set_influencer`, `set_podcast`, `taqueria`, `templete_politico`, `tianguis`, `tribunal_ficticio`, `tribunal_imaginario`.
  - *Con plantilla modular por categoría (habitación + mobiliario base, enriquecible bajo demanda) (39):* `aeropuerto`, `area_educacion_fisica`, `avion`, `barberia`, `base_transporte`, `biblioteca_escolar`, `casa_construccion`, `casilla_electoral`, `castillo`, `centro_comercial`, `congreso_ficticio`, `cooperativa_escolar`, `direccion_escolar`, `entrada_primaria`, `escaleras_vivienda`, `escenario_concurso`, `estudio_entrevista_politica`, `farmacia`, `honores_bandera`, `hospital`, `hotel_lujo`, `juntas_padres`, `lavanderia`, `local_celulares`, `mundo_medieval`, `oficina_alcaldia`, `oficina_funcionario`, `panaderia`, `parque`, `patio_escolar`, `patio_interior`, `puesto_periodicos`, `restaurante_elegante`, `sala_espera_burocratica`, `sala_juntas`, `sala_maestros`, `salon_fiestas`, `taller_mecanico`, `ventanilla_tramites`.

### 3.12. Vestuario (`vestuario_v4.py` + `variantes_ropa.py` + `ropa_y_mangas.py`)

- **24 Outfits exclusivos de referencia (`vestuario_v4.OUTFITS_24`, reversibles con `restaurar_ropa_base()`):** `bryan_01`, `bryan_02`, `bryan_03`, `bryan_04`, `kevin_01`, `kevin_02`, `kevin_03`, `kevin_04`, `valeria_01`, `valeria_02`, `valeria_03`, `valeria_04`, `yuli_01`, `yuli_02`, `yuli_03`, `yuli_04`, `mike_01`, `mike_02`, `guero_01`, `guero_02`, `ximena_01`, `ximena_02`, `chayo_01`, `chayo_02`.
- **8 Variantes universales (`variantes_ropa.VARIANTES`):** `base`, `uniforme_escolar`, `uniforme_conalep`, `deportivo`, `pijama`, `invierno`, `fiesta`, `jersey`, `trabajo`. *(Incluye `uniforme_escolar` Secundaria Diurna CDMX, `uniforme_conalep`, `jersey` oficial Liga MX por equipo de cada personaje y `pijama` que oculta mochilas/bolsas/gorras/mandiles).*
- **4 Variantes cotidianas extra (`vestuario_v4.VARIANTES_COTIDIANAS_EXTRA`):** `ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`.

### 3.13. Chistes de Fondo (`gags_fondo.py` — 13 IDs)
`GAG_01_ESTACIONANDO`, `GAG_02_ALARMA_AUTO`, `GAG_03_PERRO_REPARTIDOR`, `GAG_04_PINTOR_PARED`, `GAG_05_BACHE_CRECIENTE`, `GAG_06_OBRA_ABANDONADA`, `GAG_07_LOCAL_CAMBIANTE`, `GAG_08_ANUNCIO_POLITICO`, `GAG_09_DONA_CUBETAS`, `GAG_10_ANTENA_MOVIL`, `GAG_11_VECINO_BARRIENDO`, `GAG_12_MECANICO_ETERNO`, `GAG_13_BICI_DESVALIJADA`.

### 3.14. Recursos de Sátira Gráfica (`satira_grafica.py`)
- **3 Partidos políticos ficticios (cero partidos reales):** `MPT`, `PBC`, `PFA` (`MPT` Movimiento Popular de la Transformación del Bache, `PBC` Partido del Bienestar del Compadre, `PFA` Partido Fuerza del Aguacate).
- **Generadores dinámicos en español (`satira_grafica.py`):** `generar_lona_obra`, `generar_periodico`, `generar_grafica_manipulada`, `generar_red_social`, `generar_boleta`, `crear_lona_3d` (lonas 3D de obra/campaña, portadas del periódico *EL CHISMOSO DEL SUR*, gráficas manipuladas, interfaces de redes sociales en vivo y boletas electorales ficticias).

### 3.15. Continuidad (`CONTINUIDAD_EPISODIOS.json` + `escena_produccion.RegistroContinuidad`)
- **3 Modos de continuidad seleccionables por episodio:** `AUTOCONCLUSIVO`, `CONTINUIDAD_PARCIAL`, `CONTINUIDAD_TOTAL`.
  - `AUTOCONCLUSIVO`: No modifica permanentemente el canon ni la colonia.
  - `CONTINUIDAD_PARCIAL`: Solo persiste lo listado explícitamente en `consecuencias_permanentes`.
  - `CONTINUIDAD_TOTAL`: Cambios, deudas, daños y relaciones afectan episodios posteriores.
- **Regla fija:** Sueños, pesadillas, cutaways e imaginaciones **nunca** alteran el canon salvo declaración explícita.

### 3.16. Capacidades de Diálogo y Audio (`preparacion_voces_v4.py` + Chatterbox + Rhubarb + Faster-Whisper)
- **12 Modos de entrega vocal soportados en el guion (`MODOS_ENTREGA_VOZ`):** `normal`, `grito`, `susurro`, `risa`, `suspiro`, `carraspeo`, `off_camera`, `narrador`, `pensamiento_interno`, `television`, `celular`, `otra_habitacion`.
- **Diálogos simultáneos e interrupciones:** Soportados en `preparacion_voces_v4.planificar_pista_dialogos()` con pistas independientes de lip-sync Rhubarb (`A–H/X`) por personaje.
- **Censura opcional no destructiva de subtítulos (`formatear_subtitulo_censura`):** `sin_censura` (texto íntegro), `asteriscos` (ej. `p***`), `beep_tag` (`[BEEP]`).
- **Subtítulos karaoke:** Faster-Whisper al milisegundo (`#FFD633` en palabras clave en MAYÚSCULAS), respetando zonas seguras `>250 px` arriba y `>400 px` abajo.
- **Estado actual de voces:** Todavía **no** están grabadas las voces definitivas CDMX (`assets/voces_ref/` vacío; `voces_cast.json` solo tiene 6 perfiles provisionales). El guionista debe escribir los diálogos completos con personaje y modo de entrega; las voces definitivas se conectan en la siguiente etapa.


---

## 4. FORMATO DEFINITIVO DE GUION

### 4.1. Cómo debe escribir cada episodio la IA guionista
Para que el estudio pueda validar y producir un episodio sin retrabajo, la IA guionista debe entregar **un guion JSON estructurado compatible con `personajes/guion_declarativo.py`** (acompañado opcionalmente de un resumen narrativo en Markdown), usando exactamente los IDs técnicos de la Sección 3:
1. **Metadatos obligatorios:** `episodio_id`, `titulo`, `tipo_continuidad` (`AUTOCONCLUSIVO` | `CONTINUIDAD_PARCIAL` | `CONTINUIDAD_TOTAL`), `sinopsis`, `censura_subtitulos` (`sin_censura` | `asteriscos` | `beep_tag`) y `tomas[]`.
2. **Recursos nuevos bajo demanda:** Si el episodio requiere un escenario, personaje o prop que todavía no existe, agregar `"permitir_recurso_nuevo": true` en esa toma y detallarlo en `"instrucciones_especiales"`. El validador los agrupará automáticamente en `recursos_nuevos_requeridos` sin rechazar el guion.
3. **Regla de ritmo de diálogo:** Calcular ~`13 caracteres/segundo` en español mexicano natural; dejar pausas explícitas de `0.3–1.2 s` en remates cómicos.
4. **Regla de mobiliario en interiores:** En `interior_la_guadalupana` e `interior_tortilleria`, referenciar siempre los anclajes calibrados (`detras_mostrador`, `cliente_mostrador_1`, `cliente_mostrador_2`, `puerta_umbral`) para evitar colisiones con el mostrador.
5. **Regla de cutaways y vestuario:** Todo chiste de corte lleva `"realidad_temporal": {"tipo": "cutaway", "nombre": "...", "revertir_al_salir": true}` para garantizar restauración exacta de ropa, props y escenario.

### 4.2. Ejemplo Completo y Funcional (Validado en Vivo con `guion_declarativo.py`)
```json
{
  "episodio_id": "EP_EJEMPLO_V4_LA_TANDA",
  "titulo": "La Tanda del Siglo",
  "tipo_continuidad": "CONTINUIDAD_PARCIAL",
  "sinopsis": "Brian y La Chayo organizan una tanda vecinal para comprarse unos tenis; el Lic. Trujillo intenta colgársela como obra pública y Doña Lety los desarma en 10 segundos.",
  "consecuencias_permanentes": [
    "Brian queda a deber 15 pesos extra en la libreta de fiado de Doña Lety."
  ],
  "censura_subtitulos": "sin_censura",
  "tomas": [
    {
      "id": "T01_AV_PLAN",
      "duracion_segundos": 8.0,
      "escenario": "COLONIA_CALLE_BRIAN",
      "estilo": "REALIDAD",
      "hora": "tarde",
      "clima": "despejado",
      "camara": "conversacion_dos",
      "personajes": [
        {
          "id": "ElBrian",
          "pos": "banqueta_norte_centro",
          "mirada": "ElKevin"
        },
        {
          "id": "ElKevin",
          "pos": "banqueta_norte_der",
          "mirada": "ElBrian"
        },
        {
          "id": "LaChayo",
          "pos": "banqueta_norte_izq",
          "mirada": "ElBrian"
        }
      ],
      "vestuario": {
        "ElBrian": "bryan_01",
        "ElKevin": "base",
        "LaChayo": "chayo_01"
      },
      "props": [
        {
          "id": "boletos_rifa",
          "portador": "LaChayo"
        }
      ],
      "gags_fondo": [
        "GAG_09_DONA_CUBETAS"
      ],
      "acciones": [
        {
          "personaje": "ElBrian",
          "accion": "explicar_idea",
          "inicio_s": 0.0,
          "fin_s": 4.5
        },
        {
          "personaje": "ElKevin",
          "accion": "desprecio_absoluto",
          "inicio_s": 1.2,
          "fin_s": 8.0
        },
        {
          "personaje": "LaChayo",
          "accion": "organizar_cooperacion",
          "inicio_s": 4.5,
          "fin_s": 8.0
        }
      ],
      "dialogos": [
        {
          "personaje": "ElBrian",
          "inicio_s": 0.4,
          "modo": "normal",
          "texto": "Mira Kevin, con esta TANDA nos hacemos millonarios antes del viernes."
        },
        {
          "personaje": "ElKevin",
          "inicio_s": 4.2,
          "modo": "normal",
          "texto": "Wey, la semana pasada debías doce pesos en la tienda y te escondiste atrás de un tinaco."
        }
      ],
      "transicion_entrada": "corte_directo",
      "transicion_salida": "corte_abrupto_comico"
    },
    {
      "id": "T02_CUTAWAY_MANSION",
      "duracion_segundos": 5.5,
      "escenario": "mansion_lujo",
      "estilo": "FANTASIA_EPICA",
      "realidad_temporal": {
        "tipo": "cutaway",
        "nombre": "fantasia_millonario_brian",
        "revertir_al_salir": true
      },
      "hora": "mediodia",
      "clima": "despejado",
      "camara": "contrapicado_heroico",
      "personajes": [
        {
          "id": "ElBrian",
          "pos": "centro",
          "mirada": "camara"
        }
      ],
      "vestuario": {
        "ElBrian": "bryan_03"
      },
      "props": [
        {
          "id": "billete",
          "portador": "ElBrian"
        }
      ],
      "acciones": [
        {
          "personaje": "ElBrian",
          "accion": "presumir_dinero",
          "inicio_s": 0.0,
          "fin_s": 5.5
        }
      ],
      "dialogos": [
        {
          "personaje": "ElBrian",
          "inicio_s": 0.5,
          "modo": "grito",
          "texto": "¡Pura MENTALIDAD de colonia premium, papá!"
        }
      ],
      "hud": {
        "stats": [
          {
            "nombre": "Confianza",
            "valor": 195,
            "max": 100
          },
          {
            "nombre": "Credibilidad de Mentira",
            "valor": -20,
            "max": 100
          }
        ]
      },
      "transicion_entrada": "corte_abrupto_comico",
      "transicion_salida": "corte_abrupto_comico"
    },
    {
      "id": "T03_REGRESO_TRUJILLO",
      "duracion_segundos": 7.5,
      "escenario": "inauguracion_obra",
      "estilo": "REALIDAD",
      "hora": "tarde",
      "clima": "despejado",
      "camara": "plano_medio",
      "personajes": [
        {
          "id": "LicTrujillo",
          "pos": "atril",
          "mirada": "camara"
        },
        {
          "id": "ElBrian",
          "pos": "frente_izq",
          "mirada": "LicTrujillo"
        },
        {
          "id": "Inc_reportero_1",
          "pos": "frente_der",
          "mirada": "LicTrujillo"
        }
      ],
      "vestuario": {
        "ElBrian": "bryan_01"
      },
      "props": [
        {
          "id": "microfono",
          "portador": "Inc_reportero_1"
        },
        {
          "id": "carpeta",
          "portador": "LicTrujillo"
        }
      ],
      "acciones": [
        {
          "personaje": "LicTrujillo",
          "accion": "discurso_politico",
          "inicio_s": 0.0,
          "fin_s": 5.0
        },
        {
          "personaje": "LicTrujillo",
          "accion": "posar_foto_politico",
          "inicio_s": 5.0,
          "fin_s": 7.5
        },
        {
          "personaje": "ElBrian",
          "accion": "confusion",
          "inicio_s": 2.0,
          "fin_s": 7.5
        }
      ],
      "dialogos": [
        {
          "personaje": "LicTrujillo",
          "inicio_s": 0.3,
          "modo": "normal",
          "texto": "Hoy inauguramos con orgullo la PRIMERA Tanda del Bienestar Vecinal, con una inversión histórica."
        }
      ],
      "transicion_entrada": "corte_abrupto_comico",
      "transicion_salida": "barrido_lateral"
    },
    {
      "id": "T04_GUADALUPANA_REMATE",
      "duracion_segundos": 7.0,
      "escenario": "interior_la_guadalupana",
      "estilo": "REALIDAD",
      "hora": "atardecer",
      "clima": "despejado",
      "camara": "mostrador_dos",
      "personajes": [
        {
          "id": "DonaLety",
          "pos": "detras_mostrador",
          "mirada": "ElBrian"
        },
        {
          "id": "ElBrian",
          "pos": "cliente_mostrador_1",
          "mirada": "DonaLety"
        },
        {
          "id": "ElKevin",
          "pos": "cliente_mostrador_2",
          "mirada": "DonaLety"
        }
      ],
      "vestuario": {
        "ElBrian": "base"
      },
      "props": [
        {
          "id": "libreta",
          "portador": "DonaLety"
        }
      ],
      "fx_comedia": [
        "gota_sudor"
      ],
      "ritmo_comico": "silencio_post_remate",
      "acciones": [
        {
          "personaje": "DonaLety",
          "accion": "descubrir_mentira",
          "inicio_s": 0.0,
          "fin_s": 4.0
        },
        {
          "personaje": "ElBrian",
          "accion": "camara_post_estupidez",
          "inicio_s": 4.0,
          "fin_s": 7.0
        },
        {
          "personaje": "ElKevin",
          "accion": "aplauso_sarcastico",
          "inicio_s": 4.2,
          "fin_s": 7.0
        }
      ],
      "dialogos": [
        {
          "personaje": "DonaLety",
          "inicio_s": 0.4,
          "modo": "normal",
          "texto": "Muy bonito tu negocio, Brian. Aquí me debes QUINCE pesos de tus churrumais del martes."
        },
        {
          "personaje": "ElBrian",
          "inicio_s": 4.6,
          "modo": "susurro",
          "texto": "Eso fue... capital semilla, Doña Lety."
        }
      ],
      "transicion_entrada": "barrido_lateral",
      "transicion_salida": "corte_directo"
    }
  ]
}
```

---

## 5. LIMITACIONES REALES (HONESTIDAD ABSOLUTA)

### 5.1. Qué SÍ podemos hacer actualmente
- Producir episodios 3D completos de cualquier duración (30 s a 10+ min) en `1080×1920 @ 30 fps` con los **34 personajes humanos**, **6 animales**, **17 roles de incidentales sin clones**, **94 viviendas** de Colonia San Judas del Sur, **10 interiores cutaway**, **33 escenarios v4 con geometría específica** y **21 estilos visuales** (con LOD geométrico real en sueños y pesadillas).
- Aplicar **24 outfits exclusivos + 12 variantes universales** reversibles, **133 actuaciones**, **57 props con agarre calibrado**, **40 cámaras especiales**, **29 transiciones**, **17 FX 3D**, **HUDs cómicos**, **cutaways reversibles**, **sátira gráfica en español** y **validación preventiva de cámaras y colisión con mobiliario**.

### 5.2. Qué todavía NO podemos hacer
1. **Voces definitivas CDMX aún no grabadas:** `assets/voces_ref/` está vacío. Solo existen 6 perfiles provisionales en `voces_cast.json` (1 clon Chatterbox + 5 Edge-TTS). Tampoco hay música original integrada.
2. **Sin compilador cero-código JSON → video final:** `guion_declarativo.py` valida y carga el JSON de forma estricta, pero para renderizar un episodio completo aún se genera un script orquestador corto en Python sobre `produccion_larga.py`.
3. **Sin dedos individuales articulados:** Manos tipo manopla low-poly. Evitar acciones que dependan de dedos individuales (teclear letra por letra, atar agujetas, señas con dedos específicos, tocar cuerdas).
4. **Sin simulación física de tela, cabello, líquidos ni destrucción:** Todo es geometría estilizada rígida o efectos cómicos estilizados (`add_nube_polvo`, grietas/vidrio fijo).
5. **Sin lip-sync 3D con mandíbula/dientes:** La boca usa formas 2D Rhubarb (`A–H/X`).
6. **Sin IK completo para escaleras empinadas ni acrobacias complejas:** Resolver con cortes de plano, siluetas o nubes de polvo cómicas.
7. **Sin dibujo 2D Grease Pencil cuadro a cuadro:** `IMAGINACION_CUADERNO` usa Freestyle + shader crayola + papel cuadriculado/rayado + diagramas vectoriales.

### 5.3. Actuaciones, objetos, estilos, efectos y combinaciones con limitaciones
- **Actuaciones que requieren ajuste por toma:** Interacciones de contacto físico directo entre dos personajes (abrazos estrechos, estrechar la mano, pasar un objeto mano-a-mano en plano continuo) requieren ajuste fino de coordenadas o corte / `detach_prop` → `attach_prop`.
- **Objetos y modelos inexistentes hoy:** Familiares solo mencionados (papás de Kevin/Güero, hermanos de Chayo, Tía Karen, hijos de Doña Lety, cotorro), interiores detallados de negocios secundarios y casas sin interior (Valeria, Santi, Chayo, Güero, Yuli), y props muy específicos fuera de los 57 catalogados.
- **Escenarios parcialmente detallados:** De los 72 escenarios de `escenarios_v4.py`, **33** tienen geometría temática específica y **39** usan plantilla genérica habitación+escritorio (funcionan para diálogo inmediato, pero conviene enriquecerlos si son escenario protagónico). Solo **6 de 72** han sido renderizados en video hasta hoy.
- **Recursos implementados pendientes de validación visual individual:**
  - `14/20` vehículos interactivos de `transporte_v4.py` (6 ya validados en M y O).
  - `45/57` props paramétricos de `props_v4.py` (12+ validados en F/L/M/N/O/P).
  - `9/13` gags de fondo de `gags_fondo.py` (3 validados en O + 1 con geometría lista; los otros 9 son registros de estado/documentación).
  - `31/40` cámaras especiales y `11/29` transiciones.
  - `4` variantes cotidianas extra (`ropa_casa`, `lluvia`, `elegante`, `disfraz_superheroe`, no incluidas en la pasarela K).
  - *Nota:* Los **21/21 estilos narrativos**, **24/24 outfits de referencia** y **10/10 personajes satíricos** SÍ fueron todos renderizados e inspeccionados visualmente.
- **Combinaciones problemáticas a evitar:**
  1. Más de 10–12 personajes riggeados simultáneos dentro de la colonia completa (encarece mucho EEVEE Next; usar grupos de 4–8 visibles y alternar ángulos).
  2. Estampar HUD/subtítulos pequeños *antes* del reescalado pixelado de `SUENO_RETRO_EXTREMO` (aplicarlos siempre *después*).
  3. Usar emojis Unicode (`✓ ✗ ★ ♥ ● 📞`) en textos para lonas/HUD/periódicos (`arialbd.ttf` en Windows no los dibuja; usar ASCII/español limpio).
  4. Colocar escenarios callejeros manualmente sin `escenarios_v4.load_escenario()` (podrían encimarse con topes/baches; `load_escenario()` ya oculta conflictos automáticamente).
- **Solo documentación / preparación:** Banco de voces definitivas CDMX, música original, actualización automática del estado en `CONTINUIDAD_EPISODIOS.json` al cerrar episodios, y rótulo visible `"Avenida San Judas"`.

---

## 6. AUDITORÍA FINAL DE LA EXPANSIÓN v4.0 (POST-11 FASES)

Clasificación estricta aplicada a cada requisito:
- **`INSPECCIONADO VISUALMENTE`**: Código escrito, ejecutado, renderizado en video/PNG e inspeccionado cuadro por cuadro con corrección de defectos.
- **`VALIDADO FUNCIONALMENTE`**: Código escrito y ejecutado con verificación automática en Python/Blender (sin video propio o auditoría matemática 3D).
- **`CODIGO EJECUTADO / PARCIAL VISUAL`**: Código ejecutado y validado visualmente en un subconjunto representativo; resto listo en código pendiente de preview individual.
- **`SOLO PREPARACION / PENDIENTE EXTERNO`**: Código/estructura lista, bloqueada por insumo externo (grabación de voces / música).

| # | Requisito de Expansión v4.0 | Estado real | Archivo(s) | Función / Clase | Prueba realizada | Evidencia visual | Limitaciones pendientes |
|---:|---|---|---|---|---|---|---|
| 1 | Respaldo pre-v4 y auditoría inicial | `VALIDADO FUNCIONALMENTE` | `_backups/v3.0_pre_expansion_v4/`, `PROGRESO_EXPANSION_V4.json` | Respaldo de 88 archivos | Verificación de integridad de respaldo | N/A | Ninguna |
| 2 | Dirección creativa sátira/irreverencia | `VALIDADO FUNCIONALMENTE` | `BIBLIA_HUMOR_Y_SATIRA.md`, `BIBLIA_GUIONISTA.md` | Documentación oficial v4.0 | Revisión cruzada contra canon | Pruebas L, M, N | Ninguna |
| 3 | Personalidades (34 × 48 campos) y motor | `INSPECCIONADO VISUALMENTE` (8 en L; 34 en JSON) | `PERSONALIDADES_PERSONAJES.json`, `personajes/personalidades.py`, `personajes/generar_datos_v4.py` | `get_personality()`, `get_acting_modifiers()` | Prueba L (8 reacciones) + carga de 34 perfiles | `validacion_L_personalidades.mp4` | 26 perfiles secundarios sin escena protagónica individual aún |
| 4 | Relaciones y Continuidad (3 modos) | `VALIDADO FUNCIONALMENTE` | `RELACIONES_PERSONAJES.json`, `CONTINUIDAD_EPISODIOS.json`, `personajes/guion_declarativo.py` | `VALID_CONTINUITY_MODES`, `validar_guion_json()` | Validación de 18 relaciones y 3 modos | N/A | Actualización de estado entre episodios es explícita, no automática |
| 5 | 24 Outfits de referencia + 4 cotidianas extra + reversibilidad | `INSPECCIONADO VISUALMENTE` (24/24); `CODIGO ESCRITO` (4 extra) | `personajes/vestuario_v4.py`, `personajes/variantes_ropa.py`, `CATALOGO_VESTUARIO.json` | `aplicar_outfit()`, `restaurar_ropa_base()` | Prueba K (360° 24 outfits) + Prueba N (`varov_residuales=[]`) | `validacion_K_vestuario_360.mp4`, `catalogo_vestuario/hoja_*.png` (8) | Las 4 cotidianas extra no salieron en la pasarela K |
| 6 | 10 Personajes secundarios satíricos | `INSPECCIONADO VISUALMENTE` (10/10) | `personajes/build_satiricos_10.py`, `personajes/estudio_showcase.py` | `BUILDERS_SATIRICOS_10`, `build_character()` | Prueba P (360° 10 personajes) + Pruebas M y O | `validacion_P_nuevos_personajes.mp4`, `comparativa_satiricos_10.png`, `comparativa_satiricos_vs_elenco.png` | `DonEustaquio`, `ElLicenciado` y `ElRegio` validados en estudio, sin escena urbana aún |
| 7 | Generador de incidentales sin clones (17 roles) | `CODIGO EJECUTADO / PARCIAL VISUAL` (8/17 en video) | `personajes/generador_incidentales.py` | `generar_incidental()`, `generar_multitud()`, `promover_a_recurrente()` | Pruebas M y O (15 incidentales en escena) | `validacion_M`, `validacion_O` | 9 roles restantes pendientes de render individual |
| 8 | 72 Escenarios modulares bajo demanda | `CODIGO EJECUTADO / PARCIAL VISUAL` (6/72 en video; 33 específicos; 39 plantilla) | `personajes/escenarios_v4.py` | `load_escenario()`, `unload_escenario()`, `_hide_conflicting_street_props()` | Pruebas M, N, O + test de ocultamiento/restauración en Blender | `validacion_M`, `validacion_N`, `validacion_O` | 39 usan plantilla genérica habitación+escritorio; 66 sin preview individual |
| 9 | 20 Vehículos urbanos interactivos | `CODIGO EJECUTADO / PARCIAL VISUAL` (6/20 en video) | `personajes/transporte_v4.py` | `build_vehiculo()`, `abrir_puerta()`, `activar_luces()`, `rotar_ruedas()` | Pruebas M y O | `validacion_M`, `validacion_O` | 14 vehículos restantes pendientes de render individual; apertura de puerta probada solo en código |
| 10 | 57 Props calibrados y agarres | `CODIGO EJECUTADO / PARCIAL VISUAL` (12+/57 en video) | `personajes/props_v4.py`, `personajes/rig_vivo.py` | `build_prop()`, `attach_prop_v4()`, `register_grips_into_rig_vivo()` | Pruebas K, L, M, N, O, P | `validacion_L`, `M`, `N`, `P` | 45 props paramétricos pendientes de inspección en close-up |
| 11 | +50 Actuaciones v4 (133 totales) | `CODIGO EJECUTADO / PARCIAL VISUAL` | `personajes/biblioteca_actuacion.py`, `personajes/rig_vivo.py` | `ACTUACIONES_V4`, `apply_acting()`, `apply_acting_transition()` | Pruebas L, M, N, O, P (`brow_lift` calibrado a metros + clamp) | `validacion_L`, `M`, `N`, `O`, `P` | Contacto físico cuerpo-a-cuerpo requiere ajuste fino por toma |
| 12 | Chistes de corte reversibles (Cutaways) | `INSPECCIONADO VISUALMENTE` (5/5) | `personajes/cutaways_comedia.py`, `personajes/universos_temporales.py` | `CutawayComedia`, `run_cutaway()`, `RealidadTemporal` | Prueba N (`varov_residuales=[]`) | `validacion_N_cutaways.mp4` | Ninguna |
| 13 | Sátira gráfica mexicana dinámica | `INSPECCIONADO VISUALMENTE` | `personajes/satira_grafica.py` | `generar_lona_obra()`, `crear_lona_3d()`, `generar_periodico()`, `generar_grafica_manipulada()`, `generar_red_social()`, `generar_boleta()` | Pruebas L y M | `validacion_L`, `validacion_M` | `generar_boleta()` validada solo en código |
| 14 | Ruptura de la cuarta pared | `INSPECCIONADO VISUALMENTE` | `personajes/cuarta_pared.py` | `revelar_estudio_fondo()`, `crear_encuentro_lowpoly()`, `activar_modo_malla_temporal()`, `senalar_hacia_ui()` | Prueba N (Cutaway 5) | `validacion_N_cutaways.mp4` | Ninguna |
| 15 | 13 Gags de fondo persistentes | `CODIGO EJECUTADO / PARCIAL VISUAL` (3/13 en video; 4 con geometría) | `personajes/gags_fondo.py` | `activar_gag()`, `spawn_gag_visual()`, `animar_estacionamiento_eterno()` | Prueba O (`GAG_01`, `GAG_06`, `GAG_09`) | `validacion_O_barrio_vivo.mp4` | 9 gags son registro de estado sin builder 3D dedicado todavía |
| 16 | Ritmo cómico programable (10 beats) | `CODIGO EJECUTADO / PARCIAL VISUAL` | `personajes/ritmo_comico.py` | `BEATS_COMICOS`, `sostener_ultimo_frame()`, `corte_seco_post_palabra()` | Prueba M (remate sostenido de Kevin) | `validacion_M_inauguracion_bache.mp4` | 9 de 10 beats listos en código pero no renderizados individualmente |
| 17 | Preparación de voces v4 y censura subtítulos | `SOLO PREPARACION / VALIDADO FUNCIONALMENTE` | `personajes/preparacion_voces_v4.py`, `voces_cast.json` | `MODOS_ENTREGA_VOZ`, `planificar_pista_dialogos()`, `formatear_subtitulo_censura()` | Tests unitarios sin alterar voces base | N/A | Faltan grabaciones reales CDMX en `assets/voces_ref/` |
| 18 | Motor declarativo de guiones v4 | `VALIDADO FUNCIONALMENTE` | `personajes/guion_declarativo.py` | `validar_guion_json()`, `cargar_y_validar_guion()` | Validación estricta del guion de ejemplo de la Sección 4 | N/A | No compila JSON directo a video sin script orquestador del episodio |
| 19 | Correcciones geométricas post-v4 (cubeta, banquetas, tope/bache, casa Valeria, mostrador) | `VALIDADO FUNCIONALMENTE` (auditoría 3D exacta en Blender) | `build_mexicanidad_extra.py`, `colonia_cdmx_v3.py`, `escenarios_v4.py`, `escena_produccion.py`, `render_validacion_O_barrio_vivo.py`, `render_validacion_I_comedia.py` | `_hollow_bucket()`, `_diag_overlap_interval()`, `_hide_conflicting_street_props()`, `validar_colision_personajes_mobiliario()` | Auditoría matemática 3D en Blender (`0` traslapes en todos los rubros) | Videos `M`, `O`, `I` en disco son anteriores a este parche | Re-render opcional solo si se desea refrescar los videos de archivo |

---

## 7. MATERIAL VISUAL DISPONIBLE PARA EL GUIONISTA

### 7.1. Los 9 Videos Oficiales de Validación (Comprobados con `ffprobe`)
Todos verificados en disco, reproducibles en H.264 a `30 fps` y con sus secuencias completas:

| # | Video | Resolución | FPS | Duración | Peso | Estado | Secuencias contenidas | Ruta exacta |
|---:|---|---|---:|---:|---:|---|---|---|
| 1 | `validacion_G_estilos_narrativos.mp4` | `1080×1920` | `30` | `94.6 s` | `270.99 MB` | **OK Reproducible** | Los 21 estilos narrativos en secuencia (Realidad, 3 Sueños retro, Pesadilla, 4 Recuerdos, Cuaderno, Fantasía, Cómic, Videojuego, Noir, Telenovela, Documental, CCTV, Celular, VHS, Noticiero, Deportes). | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_G_estilos_narrativos.mp4` |
| 2 | `validacion_H_sueno_brian.mp4` | `1080×1920` | `30` | `63.4 s` | `31.54 MB` | **OK Reproducible** | Historia completa de sueño retro y pesadilla de Brian (LOD geométrico real, correr sin avanzar, casas flotando, libreta gigante, despertar). | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_H_sueno_brian.mp4` |
| 3 | `validacion_I_recursos_comedia.mp4` | `1080×1920` | `30` | `44.93 s` | `30.72 MB` | **OK Reproducible** | HUD de estadísticas negativas/>100%, misión/logro/inventario en La Guadalupana, zoom cómico, rebobinado, expectativa vs realidad y Sala de Control Mental. | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_I_recursos_comedia.mp4` |
| 4 | `validacion_K_vestuario_360.mp4` | `1920×1080` | `30` | `156.0 s` | `46.46 MB` | **OK Reproducible** | Pasarela 360° en 16:9 de los 24 outfits de referencia v4.0 (Brayan 4, Kevin 4, Valeria 4, La Yuli 4, Mike 2, Güero 2, Ximena 2, Chayo 2). | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_K_vestuario_360.mp4` |
| 5 | `validacion_L_personalidades.mp4` | `1080×1920` | `30` | `29.4 s` | `5.62 MB` | **OK Reproducible** | 8 personajes reaccionando cada uno según su personalidad ante un balonazo que rompe una ventana + aparición de Doña Rosaura. | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_L_personalidades.mp4` |
| 6 | `validacion_M_inauguracion_bache.mp4` | `1080×1920` | `30` | `26.03 s` | `4.45 MB` | **OK Reproducible** | Sátira política completa: Lic. Trujillo inaugura un bache pintado con gis (MPT), encuesta 99.4%, coche cae al bache, portada El Chismoso del Sur, remate de Kevin + lona Segunda Etapa. | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_M_inauguracion_bache.mp4` |
| 7 | `validacion_N_cutaways.mp4` | `1080×1920` | `30` | `26.1 s` | `22.78 MB` | **OK Reproducible** | 5 chistes de corte distintos (mentira de Brian, estadio de Mike, laboratorio de Güero, mansión de Valeria, chiste meta wireframe/estudio) con regreso exacto al canon. | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_N_cutaways.mp4` |
| 8 | `validacion_O_barrio_vivo.mp4` | `1080×1920` | `30` | `21.37 s` | `8.34 MB` | **OK Reproducible** | Vida autónoma de Colonia San Judas del Sur sin Brian ni Kevin en 4 horarios (mañana, mediodía, tarde, atardecer en La Guadalupana). | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_O_barrio_vivo.mp4` |
| 9 | `validacion_P_nuevos_personajes.mp4` | `1920×1080` | `30` | `70.0 s` | `14.78 MB` | **OK Reproducible** | Presentación 360° en 16:9 de los 10 nuevos personajes secundarios satíricos v4.0. | `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\validacion_P_nuevos_personajes.mp4` |

> *Nota honesta sobre los videos M, O e I:* Son los videos validados de la etapa v4.0 previos al parche geométrico aplicado sobre cubeta, banquetas, tope/bache, casa pudiente y mostrador; todos los nuevos episodios heredan ya la geometría corregida.

### 7.2. Hojas de Contacto de Vestuario, Personajes y Comparativas
- **8 Hojas de contacto de vestuario v4 (`catalogo_vestuario/`):**

  - `hoja_ElBrian.png` (2395 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_ElBrian.png`
  - `hoja_ElGuero.png` (974 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_ElGuero.png`
  - `hoja_ElKevin.png` (2228 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_ElKevin.png`
  - `hoja_ElMike.png` (997 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_ElMike.png`
  - `hoja_LaChayo.png` (1099 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_LaChayo.png`
  - `hoja_LaValeria.png` (1983 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_LaValeria.png`
  - `hoja_LaYuli.png` (1993 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_LaYuli.png`
  - `hoja_Ximena.png` (993 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_vestuario\hoja_Ximena.png`
- **4 Hojas grupales de auditoría de los 24 personajes canónicos (`catalogo_personajes/`):**
  - `auditoria_grupo_1.png` (1504 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\auditoria_grupo_1.png`
  - `auditoria_grupo_2.png` (1423 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\auditoria_grupo_2.png`
  - `auditoria_grupo_3.png` (1387 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\auditoria_grupo_3.png`
  - `auditoria_grupo_4.png` (1493 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\auditoria_grupo_4.png`
- **24 Láminas individuales multi-ángulo (7 vistas + rostro + cabello + sin gorra) en `catalogo_personajes/<NN_Personaje>/lamina_*.png`:**
  - `01_ElBrian/lamina_ElBrian.png` (844 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\01_ElBrian\lamina_ElBrian.png`
  - `02_ElKevin/lamina_ElKevin.png` (855 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\02_ElKevin\lamina_ElKevin.png`
  - `03_ElMike/lamina_ElMike.png` (748 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\03_ElMike\lamina_ElMike.png`
  - `04_ElGuero/lamina_ElGuero.png` (824 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\04_ElGuero\lamina_ElGuero.png`
  - `05_LaChayo/lamina_LaChayo.png` (778 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\05_LaChayo\lamina_LaChayo.png`
  - `06_Ximena/lamina_Ximena.png` (751 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\06_Ximena\lamina_Ximena.png`
  - `07_ElSanti/lamina_ElSanti.png` (734 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\07_ElSanti\lamina_ElSanti.png`
  - `08_Mama/lamina_Mama.png` (750 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\08_Mama\lamina_Mama.png`
  - `09_DonRicardo/lamina_DonRicardo.png` (746 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\09_DonRicardo\lamina_DonRicardo.png`
  - `10_DonaLety/lamina_DonaLety.png` (757 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\10_DonaLety\lamina_DonaLety.png`
  - `11_DonTono/lamina_DonTono.png` (744 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\11_DonTono\lamina_DonTono.png`
  - `12_TioRafa/lamina_TioRafa.png` (825 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\12_TioRafa\lamina_TioRafa.png`
  - `13_SenoraPatricia/lamina_SenoraPatricia.png` (748 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\13_SenoraPatricia\lamina_SenoraPatricia.png`
  - `14_MaestraVero/lamina_MaestraVero.png` (744 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\14_MaestraVero\lamina_MaestraVero.png`
  - `15_LaValeria/lamina_LaValeria.png` (756 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\15_LaValeria\lamina_LaValeria.png`
  - `16_LaYuli/lamina_LaYuli.png` (736 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\16_LaYuli\lamina_LaYuli.png`
  - `17_DonaMeche/lamina_DonaMeche.png` (738 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\17_DonaMeche\lamina_DonaMeche.png`
  - `18_AbueLupita/lamina_AbueLupita.png` (745 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\18_AbueLupita\lamina_AbueLupita.png`
  - `19_DonChepe/lamina_DonChepe.png` (825 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\19_DonChepe\lamina_DonChepe.png`
  - `20_TioBeto/lamina_TioBeto.png` (845 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\20_TioBeto\lamina_TioBeto.png`
  - `21_DonBeto/lamina_DonBeto.png` (742 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\21_DonBeto\lamina_DonBeto.png`
  - `22_ElFlaco/lamina_ElFlaco.png` (814 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\22_ElFlaco\lamina_ElFlaco.png`
  - `23_ElChuy/lamina_ElChuy.png` (830 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\23_ElChuy\lamina_ElChuy.png`
  - `24_ElGuicho/lamina_ElGuicho.png` (746 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\catalogo_personajes\24_ElGuicho\lamina_ElGuicho.png`
- **3 Comparativas oficiales en la raíz del proyecto:**
  - `comparativa_satiricos_10.png` (2657 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\comparativa_satiricos_10.png`
  - `comparativa_satiricos_vs_elenco.png` (2646 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\comparativa_satiricos_vs_elenco.png`
  - `comparativa_realidad_sueno_pesadilla.png` (869 KB) → `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\comparativa_realidad_sueno_pesadilla.png`

---

## 8. ACTUALIZACIÓN V5.0 — AUTOMATIZACIÓN UNIVERSAL JSON A VIDEO (CERO PYTHON POR EPISODIO)

> **Estado actual:** La limitación #2 de la Sección 5.2 (*"Sin compilador cero-código JSON → video final"*) quedó **RESUELTA Y VALIDADA** en la versión **V5.0**. Ahora cualquier episodio válido escrito en JSON v4 o v5 se convierte automáticamente en video MP4 sin escribir ningún script Python específico del episodio.

### 8.1. Comando universal de producción
Desde `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\`:

```powershell
# Validar JSON, recursos, timeline y continuidad sin abrir Blender
python producir_episodio.py guiones/EP001.json --validate-only

# Storyboard (3 cuadros clave PNG por toma), Animatic (360x640 rápido), Preview (540x960) o Final (1080x1920 @ 30fps, sin audio)
python producir_episodio.py guiones/EP001.json --storyboard
python producir_episodio.py guiones/EP001.json --animatic
python producir_episodio.py guiones/EP001.json --preview
python producir_episodio.py guiones/EP001.json --final --resume --clean-temp
```

### 8.2. Nuevas capacidades declarativas para el guionista (retrocompatibles con v4.0)
Todos los guiones v4.0 (incluyendo `ejemplo_guion_v4.json`) funcionan **sin modificación alguna**. Además, el esquema oficial `ESQUEMA_GUION_V5.json` y el catálogo `RECURSOS_GUIONISTA_V5.json` añaden:
- **`movimientos`:** desplazamientos con caminata/carrera real (`caminar`, `correr`, `entrar`, `salir`, `entrar_cuadro`, `salir_cuadro`, `trayectoria`), contacto real con suelo y apertura opcional de puertas.
- **`transferencias_props`:** entrega y continuidad física automática de objetos entre personajes o entre personaje y superficie (`mostrador`, `mesa`), preservando automáticamente el portador y la mano entre tomas consecutivas.
- **`cambios_mirada` y `cambios_emocion`:** cambios programados de mirada y expresión a lo largo de la toma; ruptura automática de la cuarta pared girando cuerpo, cabeza y pupilas hacia la cámara validada.
- **`camara: "AUTO"` o configuración avanzada:** selección automática de plano según número de personajes, diálogo y emoción, más recuperación automática en 7 pasos sensible al tipo de error (encuadre o anti-oclusión).
- **`realidad_temporal` anidada:** soporte explícito (`entrar`, `mantener`, `salir`, `aislada`) con reversión automática de vestuario, props y posiciones al volver a la realidad.
- **Independencia total del audio:** todos los videos V5.0 se exportan con `0` pistas de audio (`-an`) y generan `timeline_dialogos.json` listo para importar duraciones reales (`--audio-durations`) y fonemas Rhubarb externos cuando las voces CDMX estén grabadas.

### 8.3. Documentos y validaciones oficiales V5.0
- **Guía de escritura para el guionista:** `GUIA_GUIONES_V5.md`
- **Esquema JSON Schema (Draft 2020-12):** `ESQUEMA_GUION_V5.json`
- **Catálogo centralizado de recursos reales:** `RECURSOS_GUIONISTA_V5.json`
- **Ejemplos validados V5.0:** `EJEMPLO_EPISODIO_COMPLETO_V5.json`, `EJEMPLO_INTERACCION_OBJETOS.json`, `EJEMPLO_REALIDADES_TEMPORALES.json`
- **Guías operativas:** `GUIA_AUTOMATIZACION_JSON_VIDEO.md`, `GUIA_TIMELINE_AUDIO_EXTERNO.md`, `REPORTE_VALIDACION_V5.md`
- **Validaciones V5.0 ejecutadas y verificadas:**
  - **Prueba Q (`validacion_Q_json_a_video.mp4`):** `ejemplo_guion_v4.json` sin modificar → `1080×1920 @ 30 fps`, **`840` frames (`28.0 s`) exactos**, `0` pistas de audio, hoja de contacto `hoja_contacto_Q.png` inspeccionada visualmente.
  - **Prueba R (`validacion_R_segundo_episodio.mp4`):** segundo episodio independiente (*El Refresco de la Concordia*) sin tocar el motor → `1080×1920 @ 30 fps`, **`630` frames (`21.0 s`) exactos**, `0` pistas de audio, transferencia y continuidad automática del refresco en 5 tomas, hoja de contacto `hoja_contacto_R.png` inspeccionada visualmente.
  - **Prueba S (`reporte_prueba_S.json`):** `16/16` pruebas automáticas de validación estricta, bloqueo de cámara obstruida, recuperación tras interrupción, detección/reparación de frames corruptos e invalidación selectiva de caché.
  - **Prueba T (`validacion_T_episodio_largo.mp4`):** episodio largo de **22 tomas / `185.0 s` (`3 min 05 s`, `5,550` frames @ `30 fps`, `0` audio)** en modo `--animatic` recorriendo 17 escenarios, 13 vestuarios, 12 props, sueño retro, recuerdo infantil, 2 cutaways, cambio de mañana a noche y animal riggeado, hoja de contacto `hoja_contacto_T.png` inspeccionada visualmente.
