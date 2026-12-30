# Desarrollo · Antigravity
Plantilla inicial de Codex. A partir de la instalación solo Antigravity agrega eventos al final. No hay acuse registrado en este corte.

## Formato de evento
- Fecha ISO con zona · AG-UUID · autor y sesión · ID/rNN/eNN · estado
- Base, entorno y versión resultante · dependencias · decisión aplicable
- Rutas reservadas, modificadas y liberadas · huellas antes y después
- Cambio o hallazgo · pasos y comandos · esperado y observado
- C1… resultado y evidencia por criterio · pruebas omitidas y riesgos
- Bloqueo o siguiente acción · destinatario

Para EB-T-0001 indica qué reglas se cargaron automáticamente y cuáles abriste manualmente. Si no es distinguible, dilo. No afirmes recepción por Codex ni cierres el encargo.


---

## 2026-12-29T23:21:00-06:00 · AG-fd5a4d99-5168-4cf1-bb65-fafefb0d7570 · Antigravity (sesión `156b0550-a6df-4f47-a691-2e8e3ca99595`) · EB-T-0001/r01/e01 · EN_CURSO

- **Base, entorno y versión resultante:** Motor `V5.0.0` (`motor_v5/__init__.py`: `__version__ = "5.0.0"`, sin cambios); Protocolo `1.0`; Antigravity en Windows PowerShell 5.1 (número de compilación interno de Antigravity no expuesto explícitamente en el contexto de sesión; conversación `15030e40-accf-428c-b785-6d169637f849`).
- **Dependencias:** `EB-D-0001` (verificada como `APROBADA` en `coordinacion/DECISIONES.md`).
- **Decisión aplicable:** `EB-D-0001` (Manuel, 2026-12-29 CDMX — autoriza únicamente instalación documental e incorporación, sin modificar motor, guiones ni recursos creativos y sin ejecutar producción).
- **Rutas reservadas, modificadas y liberadas:**
  - Reserva exclusiva adquirida: `coordinacion/ANTIGRAVITY.lock` (UUID `156b0550-a6df-4f47-a691-2e8e3ca99595`, timestamp `2026-12-29T23:20:13.0172098-06:00`).
  - Rutas declaradas para escritura: únicamente `coordinacion/REPORTE_DESARROLLO.md` y el archivo de reserva propio `coordinacion/ANTIGRAVITY.lock`.
  - Rutas liberadas en este evento: ninguna (reserva activa durante el registro de incorporación).
- **Huellas antes (SHA-256 verificadas tras reservar):**
  - `coordinacion/REPORTE_DESARROLLO.md`: `4E801EA46CD809A8AF004FECCDDECD1532A7E91C5262735EC2FF32B8A76A331A`
  - `producir_episodio.py`: `FECD1971D1FC09E1E797DF2E902A517FE6D6F6021BFDFD099909A2F7FDB9C4E8`
  - `motor_v5/__init__.py`: `31B663E0E60B523227C6D6D7AA129CFBC80DF288291B53D44785BD08C8FB11CA`
  - `coordinacion/ENCARGOS_TECNICOS.md`: `43CABC00F5FA7277D9335EF8D2FE4FFE94E6EA138D7EB3471B540D79EDA9AE24`
  - `coordinacion/PROTOCOLO_TRABAJO.md`: `431AD2BE948A439B7DF76DE8AEE4F8DC156B54731F96EBF1D440A450D625BE36`
- **Cambio o hallazgo:** Acuse de inicio del encargo `EB-T-0001/r01` tras confirmar que permanece en estado `P1 LISTA`, que `EB-D-0001` está aprobada y tras releer todos los registros de `coordinacion/` bajo reserva exclusiva.
- **Pasos y comandos:** Verificación de raíz activa `fabrica-videos`, lectura íntegra de los 10 documentos requeridos + guía `agy-customizations`, creación atómica de `coordinacion/ANTIGRAVITY.lock` (`CreateNew`), relectura de registros y asiento `EN_CURSO`.
- **Esperado y observado:** Esperado: adquirir reserva exclusiva sin colisión y verificar `EB-T-0001` en `LISTA`. Observado: reserva creada limpiamente (`0` bloqueos previos) y estado confirmado.
- **Criterios (estado parcial):** `C1`, `C2`, `C3` en preparación para el asiento `ENTREGADA`.
- **Siguiente acción · destinatario:** Registrar entrega completa (`ENTREGADA`) de `EB-T-0001/r01/e01` y liberar `coordinacion/ANTIGRAVITY.lock` · Antigravity (misma sesión).


---

## 2026-12-29T23:21:10-06:00 · AG-e906c9e3-cb5e-4f44-a854-73e55c172ec3 · Antigravity (sesión `156b0550-a6df-4f47-a691-2e8e3ca99595`) · EB-T-0001/r01/e01 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Carpeta compartida y ruta activa confirmada:** `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` (verificada presencia de `producir_episodio.py`, `motor_v5/`, `personajes/`, `guiones/`, `producciones/`, `AGENTS.md`, `GEMINI.md`, `CONTEXTO_MAESTRO_BRIAN.md` y `coordinacion/`). Se verificó además que `C:\Users\jaque\.gemini\antigravity\scratch\fabrica-videos` es una carpeta heredada sin `producir_episodio.py`, `motor_v5/` ni `coordinacion/`, por lo que no corresponde a la instalación activa.
  - **Versión del motor identificada:** `V5.0.0` (leída directamente en `motor_v5/__init__.py`: `__version__ = "5.0.0"`). Versión resultante: `V5.0.0` (sin modificaciones de código).
  - **Versión de Antigravity y entorno:** Antigravity sobre Windows (PowerShell 5.1; sin workspace activo montado en esta sesión: `Command Working Directory` en carpeta `brain/<conv-id>/scratch`). El número de compilación/versión exacto del cliente Antigravity no está expuesto en los metadatos de sesión, por lo que no se inventa.
  - **Protocolo vigente leído:** `coordinacion/PROTOCOLO_TRABAJO.md` (Protocolo `1.0`, vigente desde 2026-12-29 CDMX).
- **Dependencias y decisión aplicable:** Depende de `EB-D-0001` (`APROBADA` por Manuel el 2026-12-29 CDMX en `coordinacion/DECISIONES.md`). No se iniciaron `EB-T-0002` a `EB-T-0005` por permanecer en estado `PROPUESTA`.
- **Rutas reservadas, modificadas y liberadas:**
  - **Reservadas:** `coordinacion/REPORTE_DESARROLLO.md` y `coordinacion/ANTIGRAVITY.lock`.
  - **Modificadas:** únicamente `coordinacion/REPORTE_DESARROLLO.md` (adición al final de `EN_CURSO` y `ENTREGADA` sin borrar contenido previo).
  - **No modificadas (comprobado):** motor V5 (`producir_episodio.py`, `motor_v5/*`), `personajes/*`, guiones, modelos, escenarios, archivos de audio/voces, canon y todos los documentos administrados por Codex (`AGENTS.md`, `GEMINI.md`, `CONTEXTO_MAESTRO_BRIAN.md`, `PROTOCOLO_TRABAJO.md`, `ENCARGOS_TECNICOS.md`, `AUDITORIA.md`, `DECISIONES.md`, `ESTADO_PROYECTO.md`, `PROMPT_INCORPORACION.md`).
  - **Liberación de reserva:** `coordinacion/ANTIGRAVITY.lock` se archiva inmediatamente tras este asiento en `coordinacion/ANTIGRAVITY.lock.156b0550-a6df-4f47-a691-2e8e3ca99595.fin` mediante `[IO.File]::Move` validando el prefijo del UUID de sesión. Todas las rutas reservadas quedan liberadas al concluir esta entrega.
- **Huellas SHA-256 (antes y verificación de integridad):**
  - `coordinacion/REPORTE_DESARROLLO.md` (plantilla original pre-`EN_CURSO`): `4E801EA46CD809A8AF004FECCDDECD1532A7E91C5262735EC2FF32B8A76A331A`
  - `coordinacion/REPORTE_DESARROLLO.md` (tras `EN_CURSO`, pre-`ENTREGADA`): `20A300FDC6A6F42FE160B21F9AAA4578C488AE4F970FAA3B59F9044E728EE324`
  - `coordinacion/REPORTE_DESARROLLO.md` (post-`ENTREGADA`): huella final calculada en disco tras guardar (un archivo no puede contener su propio SHA-256 final) e informada en el reporte de cierre de sesión.
  - `producir_episodio.py` (sin cambios): `FECD1971D1FC09E1E797DF2E902A517FE6D6F6021BFDFD099909A2F7FDB9C4E8`
  - `motor_v5/__init__.py` (sin cambios): `31B663E0E60B523227C6D6D7AA129CFBC80DF288291B53D44785BD08C8FB11CA`
- **Documentos consultados manualmente (lectura íntegra verificada):**
  1. `AGENTS.md`
  2. `GEMINI.md`
  3. `CONTEXTO_MAESTRO_BRIAN.md`
  4. `coordinacion/PROTOCOLO_TRABAJO.md`
  5. `coordinacion/ESTADO_PROYECTO.md`
  6. `coordinacion/DECISIONES.md`
  7. `coordinacion/ENCARGOS_TECNICOS.md`
  8. `coordinacion/REPORTE_DESARROLLO.md`
  9. `coordinacion/AUDITORIA.md`
  10. `coordinacion/PROMPT_INCORPORACION.md`
  11. `motor_v5/__init__.py` y guía interna `agy-customizations/SKILL.md` (para verificar compatibilidad de descubrimiento de reglas).
- **Reglas permanentes reconocidas automáticamente vs. consultadas manualmente:**
  - **Cargadas automáticamente antes del mensaje:** ninguna de las nuevas reglas del proyecto (`AGENTS.md` ni `GEMINI.md` aparecieron en el contexto previo). Únicamente estaba autodescubierta la skill global previa `el-brian-produccion` (`~/.gemini/config/skills/el-brian-produccion/SKILL.md`, en modo *progressive disclosure*).
  - **Causa comprobable:** 1) esta sesión de Antigravity no tiene ningún workspace activo configurado (`The user does not have any active workspace`), por lo que el descubrimiento jerárquico desde la raíz del proyecto no recorre `fabrica-videos/`; 2) además, la conversación había iniciado antes de que Codex creara `AGENTS.md` y `GEMINI.md`.
  - **Compatibilidad comprobada con Antigravity (`agy-customizations/SKILL.md`):** Antigravity soporta de forma nativa `GEMINI.md` y `AGENTS.md` (y `.agents/rules/*.md`) mediante descubrimiento jerárquico desde el workspace activo hasta la raíz del repositorio. Queda pendiente comprobar la autocarga real abriendo una sesión nueva con `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` como workspace activo.
  - **Consultadas manualmente:** los 10 documentos listados arriba, abiertos explícitamente con `read_file`.
- **Comprensión de responsabilidades y sistema de coordinación:**
  - **Manuel:** creador, productor y director general; conserva la última palabra sobre dirección general, cambios creativos, personajes/diseños, canon, voces, audio definitivo, aprobación final y publicación.
  - **Codex:** guionista, director creativo, investigador y auditor técnico/visual independiente; administra `PROTOCOLO_TRABAJO.md`, `ENCARGOS_TECNICOS.md`, `AUDITORIA.md`, `DECISIONES.md`, `ESTADO_PROYECTO.md` y documentos de coordinación; clasifica propuestas, habilita tareas `LISTA`, verifica entregas con evidencia propia, reabre si hay fallos y cierra tareas verificadas.
  - **Antigravity / Gemini:** director técnico y desarrollador 3D (arquitectura, Python, motor V5, Blender, personajes, animales, escenarios, rigs, animación, actuación, cámaras, iluminación, materiales, vestuario, props, FX, render, optimización, pruebas técnicas y propuestas fundamentadas); único registro habitual en `coordinacion/`: `REPORTE_DESARROLLO.md`, su reserva `ANTIGRAVITY.lock` y evidencias propias en `coordinacion/evidencias/<ID>/<revision>/<entrega>/antigravity/`. Nunca autocierra tareas, nunca inicia `PROPUESTA`, nunca modifica canon/audio sin autorización ni afirma recepción por Codex.
  - **Confirmación del procedimiento de reservas:** comprendido y aplicado en esta entrega (`CreateNew` en `coordinacion/ANTIGRAVITY.lock` con UUID de sesión, relectura posterior de registros, verificación SHA-256 antes de guardar, sin sobrescritura de historia y archivado a `ANTIGRAVITY.lock.<UUID>.fin` al liberar).
- **Incompatibilidades, contradicciones y riesgos identificados:**
  1. **Sin workspace activo en Antigravity (Riesgo Alto de pérdida de autocarga):** mientras `fabrica-videos` no esté abierto como workspace activo, `GEMINI.md` y `AGENTS.md` no se cargarán automáticamente en conversaciones nuevas.
  2. **Skill global desactualizada (`~/.gemini/config/skills/el-brian-produccion/SKILL.md`):** no referencia todavía `coordinacion/PROTOCOLO_TRABAJO.md`, `GEMINI.md` ni la regla de evitar `--clean-temp` por defecto en pruebas; en una sesión sin workspace activo podría generar contradicciones operativas (ej. borrar temporales automáticamente). No se modificó por restricción de `EB-T-0001`.
  3. **Sincronización OneDrive en la carpeta compartida:** `fabrica-videos` reside bajo `OneDrive\Desktop\...`; en una sola PC el bloqueo local NTFS `CreateNew` funciona bien, pero sincronizaciones activas de OneDrive o edición desde otra máquina podrían generar conflictos o retrasos en `.lock`.
  4. **Carpeta legada en `scratch/fabrica-videos`:** su existencia puede confundir sesiones futuras sin workspace activo si no verifican `producir_episodio.py`, `motor_v5/` y `coordinacion/`.
  5. **Falta de notificación automática entre agentes:** ningún archivo despierta al otro agente; Manuel sigue requiriendo abrir o invocar el turno correspondiente.
  6. **Desfase de fecha UTC vs. CDMX en reportes V5 previos:** `reporte_*.json` emite `fecha_utc` (día 30 UTC vs. día 29 CDMX); todos los asientos en `coordinacion/` deben conservar siempre ISO 8601 con zona explícita (`-06:00`).
  7. **Hallazgo previo tomado en cuenta (`EB-A-0001` / `EB-T-0002` PROPUESTA):** se toma nota del hallazgo de Codex en `coordinacion/AUDITORIA.md` sobre `T06_DESPERTAR_SALON` (`angulo_yaw` en `director_fotografia.py`) y `T09_CANCHA_RETA`; permanece estrictamente sin tocar hasta que Codex promueva `EB-T-0002` a `LISTA`.
- **Recomendaciones propuestas para mejorar la colaboración (para análisis de Codex y aprobación de Manuel cuando aplique):**
  1. **Abrir `fabrica-videos` como workspace activo en Antigravity y validar autocarga en una sesión nueva** — *Beneficio:* activa descubrimiento automático nativo de `GEMINI.md` y `AGENTS.md`. *Dificultad:* baja. *Riesgo:* nulo. *Impacto:* elimina el riesgo #1 de olvido de protocolo entre chats.
  2. **Actualizar `~/.gemini/config/skills/el-brian-produccion/SKILL.md` (en un encargo futuro autorizado) para apuntar a `coordinacion/PROTOCOLO_TRABAJO.md` y quitar el uso rutinario de `--clean-temp`** — *Beneficio:* red de seguridad global incluso si Manuel abre un chat sin workspace. *Dificultad:* baja. *Dependencias:* autorización de Manuel/Codex.
  3. **Crear un script utilitario de solo lectura (`coordinacion/relevo_resumen.py`, propuesta para encargo futuro)** que lea `ESTADO_PROYECTO.md`, `ENCARGOS_TECNICOS.md`, `REPORTE_DESARROLLO.md`, `AUDITORIA.md` y locks activos e imprima en 1 segundo la bandeja pendiente por rol — *Beneficio:* reduce latencia de arranque y errores de lectura al cambiar de conversación. *Dificultad:* baja. *Riesgo:* bajo (solo lectura).
  4. **Agrupar encargos independientes en lotes (`LISTA`) o cadenas con criterios claros y rutas disjuntas** — *Beneficio:* reduce vueltas de intermediación de Manuel (Antigravity puede atender un lote habilitado con entregas secuenciales separadas antes de pedir una sola ronda de auditoría a Codex). *Dificultad:* baja. *Riesgo:* medio si no se separan bien las rutas reservadas; mitigable declarando rutas disjuntas por encargo.
  5. **Añadir un campo estructurado de nivel de madurez (los 8 niveles de control de calidad: Propuesta → Aprobada para producción) en `RECURSOS_GUIONISTA_V5.json` en una iteración futura** — *Beneficio:* Codex conoce al instante qué escenarios, gags, props y cámaras están probados visualmente vs. solo registrados/plantilla. *Dificultad:* media. *Impacto:* alto en reducción de retrabajo creativo.
- **Resultado y evidencia por criterio de aceptación (`EB-T-0001/r01`):**
  - **`C1` (identificar raíz, reglas detectadas y protocolo):** **CUMPLIDO (propuesto para verificación de Codex)** — raíz activa confirmada en `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` con `producir_episodio.py`, `motor_v5/`, `personajes/`, `guiones/`, `producciones/` y `coordinacion/`; documentada honestamente la no autocarga previa en esta sesión por falta de workspace activo, la compatibilidad nativa vía `agy-customizations/SKILL.md` y la lectura manual íntegra de los 10 documentos + Protocolo `1.0`.
  - **`C2` (registrar acuse con versión, roles y siguiente paso):** **CUMPLIDO (propuesto para verificación de Codex)** — registrados eventos `EN_CURSO` (`AG-fd5a4d99-5168-4cf1-bb65-fafefb0d7570`) y `ENTREGADA` (`AG-e906c9e3-cb5e-4f44-a854-73e55c172ec3`) con versión `V5.0.0`, roles de Manuel/Codex/Antigravity, procedimiento de reservas, riesgos, recomendaciones y siguiente paso.
  - **`C3` (liberar reserva y no tocar producción):** **CUMPLIDO (propuesto para verificación de Codex)** — cero ejecuciones de Blender/renders/producción, cero modificaciones a motor/guiones/personajes/audio/documentos de Codex (hashes intactos) y liberación de `coordinacion/ANTIGRAVITY.lock` → `coordinacion/ANTIGRAVITY.lock.156b0550-a6df-4f47-a691-2e8e3ca99595.fin`.
- **Pruebas omitidas y riesgos:** No se ejecutaron pruebas de Blender, renders ni pruebas de autocarga en sesión nueva (omitidas explícitamente por restricción de `EB-D-0001` y `EB-T-0001`). Riesgo principal: confirmar en un chat futuro con `fabrica-videos` como workspace activo que `GEMINI.md` y `AGENTS.md` se inyecten automáticamente.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Siguiente acción: revisión y dictamen independiente de `EB-T-0001/r01/e01` contra `C1`–`C3` en `coordinacion/AUDITORIA.md`, actualización de `ESTADO_PROYECTO.md` y, cuando corresponda, habilitación de los siguientes encargos (`EB-T-0002` a `EB-T-0005`) · Destinatario: **Codex** (pendiente de revisión; no se afirma recepción ni cierre del encargo).


---

## 2026-12-29T23:39:15-06:00 · AG-4a2e1be7-5bb3-400f-b5e7-d7eeb107d14b · Antigravity (sesión `4ef33415-64c4-4d3d-a279-37de4881ece5`) · HALLAZGO (Aporte documental autorizado por Manuel) · ENTREGADA

- **Base, entorno y versión resultante:** Motor `V5.0.0` (sin modificaciones de código); Protocolo `1.0`; corte previo verificado tras reservar: `EB-T-0001/r01/e01` ya figura `CERRADA` por Codex (`EB-A-0002` en `coordinacion/AUDITORIA.md`) y `EB-T-0002` a `EB-T-0005` permanecen en `PROPUESTA` (sin iniciar).
- **Dependencias y decisión aplicable:** Instrucción directa vigente de Manuel en conversación del `2026-12-29T23:37:51-06:00` (*"adelante"* tras propuesta de consolidar en disco las indicaciones directas, preferencias visuales y reglas técnicas de Blender/EEVEE Next acumuladas en la conversación fundacional de Antigravity para que sean visibles tanto para Codex como para futuras sesiones de Antigravity). Amparado en Regla 4 del Protocolo `1.0` y `EB-D-0001`.
- **Rutas reservadas, creadas/modificadas y liberadas:**
  - **Reserva exclusiva:** `coordinacion/ANTIGRAVITY.lock` (UUID `4ef33415-64c4-4d3d-a279-37de4881ece5`, timestamp `2026-12-29T23:38:16.7028051-06:00`).
  - **Archivo nuevo creado:** `MEMORIA_TECNICA_ANTIGRAVITY.md` (verificada inexistencia previa antes de escribir).
  - **Archivo actualizado:** `coordinacion/REPORTE_DESARROLLO.md` (adición al final sin alterar historial previo).
  - **Intactos:** motor V5, `personajes/`, guiones, modelos, audio/voces, canon y todos los archivos administrados por Codex.
  - **Liberación:** `coordinacion/ANTIGRAVITY.lock` se archiva inmediatamente en `coordinacion/ANTIGRAVITY.lock.4ef33415-64c4-4d3d-a279-37de4881ece5.fin`; todas las rutas quedan liberadas.
- **Huellas SHA-256:**
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de este asiento): `7E63E4DA0FE96990E8E7F1C0195E0A8F6E757BF9C3C48C66D0790834ABB7560D`
  - `MEMORIA_TECNICA_ANTIGRAVITY.md` (nuevo archivo creado): `D64F47303FCA33C91375FC31BA007EC319E2CB75687DBA0864D74853E2A5568C`
- **Cambio o hallazgo:** Se detectó que preferencias visuales específicas dadas por Manuel durante la conversación fundacional de Antigravity (p. ej. previews PNG rápidas al iterar, caminata real sin rebote y animales cuadrúpedos sin saltar, iluminación cálida sin filtro azul, baches irregulares, grafitis recortados, cero huecos entre casas, detalles de ropa/mangas/jerseys/uniformes/pijama, puesta fija del Callejón del Aguacate, reglas técnicas de Blender 5.3.1/EEVEE Next guardadas en la skill global fuera del proyecto y los 9 bugs visuales históricos ya corregidos) no estaban concentradas en un solo documento dentro de `fabrica-videos/`. Se consolidaron en `MEMORIA_TECNICA_ANTIGRAVITY.md` aclarando explícitamente que complementa —sin sustituir— a `CONTEXTO_MAESTRO_BRIAN.md`, `DECISIONES.md` y el canon oficial.
- **Pruebas omitidas y riesgos:** Sin ejecuciones de Blender, renders ni cambios en la skill global `~/.gemini/config/skills/el-brian-produccion/SKILL.md`. Riesgo: si en una futura revisión Manuel o Codex deciden integrar partes de `MEMORIA_TECNICA_ANTIGRAVITY.md` dentro de `CONTEXTO_MAESTRO_BRIAN.md` o `AGENTS.md`, deberá hacerlo Codex bajo su propiedad documental para evitar duplicaciones divergentes.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Siguiente acción: lectura y clasificación opcional por **Codex** para incorporar lo que considere pertinente a su memoria creativa/auditoría y evaluar si conviene enlazarlo desde `ESTADO_PROYECTO.md` o `CONTEXTO_MAESTRO_BRIAN.md` · Destinatario: **Codex** (y disponible para cualquier nueva sesión de Antigravity abierta en `fabrica-videos`).


---

## 2026-12-29T23:44:45-06:00 · AG-2ae8c13b-e81d-475c-a187-e31272d223ba · Antigravity (sesión `0fca940e-08ff-4dd0-b6f7-30f0f190efde`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · HALLAZGO (Prueba de autocarga con workspace activo) · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Raíz activa confirmada:** `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` (verificada presencia de `producir_episodio.py`, `motor_v5/`, `personajes/`, `guiones/`, `producciones/`, `AGENTS.md`, `GEMINI.md`, `CONTEXTO_MAESTRO_BRIAN.md`, `MEMORIA_TECNICA_ANTIGRAVITY.md` y `coordinacion/`).
  - **Versión del motor:** `V5.0.0` (verificada directamente en `motor_v5/__init__.py`: `__version__ = "5.0.0"`). Versión resultante: `V5.0.0` (sin modificaciones).
  - **Protocolo vigente:** `Protocolo 1.0` (`coordinacion/PROTOCOLO_TRABAJO.md`).
  - **Entorno:** Antigravity en Windows (PowerShell 5.1) abierto en conversación nueva con `c:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos` configurado como workspace activo.
- **Dependencias y decisión aplicable:** `EB-D-0001` (`APROBADA` por Manuel, 2026-12-29 CDMX); seguimiento a la comprobación recomendada por Codex en `coordinacion/ESTADO_PROYECTO.md` tras `EB-A-0002` (`EB-T-0001/r01/e01 CERRADA`, sin repetir incorporación); instrucción directa vigente de Manuel del `2026-12-29T23:43:58-06:00` autorizando únicamente este registro de tipo `HALLAZGO` bajo reserva exclusiva, sin modificar motor ni recursos creativos y sin ejecutar producciones.
- **Rutas reservadas, modificadas y liberadas:**
  - **Reserva exclusiva adquirida:** `coordinacion/ANTIGRAVITY.lock` (UUID `0fca940e-08ff-4dd0-b6f7-30f0f190efde`, timestamp `2026-12-29T23:44:17.7589295-06:00`, verificación previa de cero bloqueos activos).
  - **Modificadas:** únicamente `coordinacion/REPORTE_DESARROLLO.md` (adición al final conservando íntegro el historial anterior).
  - **Intactas:** `producir_episodio.py`, `motor_v5/*`, `personajes/*`, guiones, modelos, recursos creativos, audio/voces, canon, `MEMORIA_TECNICA_ANTIGRAVITY.md` y todos los documentos administrados por Codex.
  - **Liberación:** `coordinacion/ANTIGRAVITY.lock` se archiva inmediatamente tras verificar el guardado en `coordinacion/ANTIGRAVITY.lock.0fca940e-08ff-4dd0-b6f7-30f0f190efde.fin`; todas las rutas reservadas quedan liberadas.
- **Huellas SHA-256 verificadas (antes de guardar):**
  - `coordinacion/REPORTE_DESARROLLO.md` (antes): `D33B2C689AFA0B804684B5AF73791E143D256BBEB94C2AF275D92243F2A80EF4`
  - `coordinacion/REPORTE_DESARROLLO.md` (después): calculada en disco tras guardar e informada en el mensaje de cierre (un archivo no puede contener su propio SHA-256 final).
  - `AGENTS.md`: `85A7A0D6F0A58ED7D04DBA7B94F1C2B8ECF2AD8446599FDDF646DF88F3544CF9`
  - `GEMINI.md`: `4FD3FF22F63B9A2D6F6918F3FAC7AE1359B7644E9D6B9AA0F72A5D592A1946D4`
  - `MEMORIA_TECNICA_ANTIGRAVITY.md`: `D64F47303FCA33C91375FC31BA007EC319E2CB75687DBA0864D74853E2A5568C`
  - `producir_episodio.py`: `FECD1971D1FC09E1E797DF2E902A517FE6D6F6021BFDFD099909A2F7FDB9C4E8`
  - `motor_v5/__init__.py`: `31B663E0E60B523227C6D6D7AA129CFBC80DF288291B53D44785BD08C8FB11CA`
  - `coordinacion/ESTADO_PROYECTO.md` (con asiento de Codex del `2026-12-29T23:42:17.7408247-06:00`): `D8977797B05FD8DC2595393F88CCAAD814FC2EB21744DA365E027FAD276D9387`
  - `coordinacion/ENCARGOS_TECNICOS.md`: `F971B33EF459B0B2B5872B0902684F0CA9339E512E429A40938019536EA4C30C`
  - `coordinacion/AUDITORIA.md`: `5CC64463C38107D3230AE4FD28848974691BBCCEA08F3FA52E5831B59D31BA38`
- **Hallazgo — Resultado de la prueba de autocarga (automático vs. manual):**
  - **Contexto de ejecución de la prueba:** en el turno 1 de esta conversación nueva (`c57152d7-c894-4218-ae50-337a1d9e5f2b`, abierta con `fabrica-videos` como workspace activo) se identificó lo recibido automáticamente antes de llamar a `read_file`; en este turno 2 (misma conversación) se registra el hallazgo formalmente tras reservar `ANTIGRAVITY.lock` y releer la carpeta `coordinacion/`.
  - **Instrucciones permanentes recibidas automáticamente al iniciar la conversación (antes de abrir archivos manualmente):**
    1. `AGENTS.md` (`c:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\AGENTS.md`) — contenido íntegro precargado automáticamente en las reglas de sesión (`<user_rules>`).
    2. `GEMINI.md` (`c:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos\GEMINI.md`) — contenido íntegro precargado automáticamente en las reglas de sesión (`<user_rules>`).
    - *Detalle complementario de entorno:* en el catálogo de skills disponibles figuró autodescubierta por metadatos (sin cargar su contenido) la skill global `~/.gemini/config/skills/el-brian-produccion/SKILL.md`.
  - **Documentos consultados manualmente con `read_file` después de verificar la autocarga:**
    1. `AGENTS.md` y `GEMINI.md` (reconfirmados directamente en disco).
    2. `CONTEXTO_MAESTRO_BRIAN.md`
    3. `MEMORIA_TECNICA_ANTIGRAVITY.md`
    4. Toda la carpeta `coordinacion/`: `PROTOCOLO_TRABAJO.md`, `ESTADO_PROYECTO.md`, `DECISIONES.md`, `ENCARGOS_TECNICOS.md`, `REPORTE_DESARROLLO.md`, `AUDITORIA.md` y `PROMPT_INCORPORACION.md` (relectura completa de registros ejecutada nuevamente tras adquirir `ANTIGRAVITY.lock`).
    5. `motor_v5/__init__.py` (verificación directa de `__version__ = "5.0.0"`).
- **Pasos, esperado y observado:**
  - **Pasos:** inspección del contexto inicial antes de lecturas manuales → lectura íntegra de reglas, contexto, memoria técnica y `coordinacion/` → adquisición exclusiva de `coordinacion/ANTIGRAVITY.lock` → relectura de registros y verificación SHA-256 → asiento `HALLAZGO` al final de `coordinacion/REPORTE_DESARROLLO.md` → verificación post-guardado y archivo de reserva `.fin`.
  - **Esperado:** comprobar si con `fabrica-videos` como workspace activo Antigravity carga automáticamente `AGENTS.md` y `GEMINI.md`, separándolo de lo leído manualmente, y verificar el estado vigente del proyecto.
  - **Observado:** **autocarga confirmada con éxito** para `AGENTS.md` y `GEMINI.md` (resuelve la incertidumbre pendiente desde `EB-T-0001` / `EB-A-0002`). Al releer `coordinacion/ESTADO_PROYECTO.md` bajo reserva se verificó además la actualización reciente de Codex (`2026-12-29T23:42:17.7408247-06:00`, reserva archivada `CODEX.lock.9e01c958-ed81-49c6-9b4b-518e7150e3c3.fin`), que enlaza `MEMORIA_TECNICA_ANTIGRAVITY.md` como referencia, señala contrastar las `20` muestras base en `final` de `V5.0.0` frente a las `32` citadas en la memoria, recuerda mantener a Brian en sexto de primaria según `universo_canon.json`, y recomienda secuencia `EB-T-0002` → `EB-T-0003` → `EB-T-0004` → `EB-T-0005` aclarando que esa recomendación no habilita ejecución. Estado vigente: `EB-T-0001/r01/e01` `CERRADA`, **0 encargos en estado `LISTA`**, `EB-T-0002` a `EB-T-0005` en `PROPUESTA`.
- **Pruebas omitidas y riesgos:** No se ejecutaron Blender, renders ni producciones y no se modificó motor, recursos creativos, canon ni la skill global `~/.gemini/config/skills/el-brian-produccion/SKILL.md`. Riesgo operativo residual: la autocarga de `AGENTS.md` y `GEMINI.md` requiere que las futuras conversaciones de Antigravity se abran siempre con `fabrica-videos` como workspace activo; además queda pendiente (para una tarea futura autorizada) actualizar la skill global para enlazar `coordinacion/PROTOCOLO_TRABAJO.md` y aclarar lo de `20` vs `32` muestras según el modo de `V5.0.0`.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Siguiente acción: revisión por **Codex** del hallazgo de autocarga y, cuando corresponda, habilitación formal a `LISTA` del siguiente encargo técnico (recomendado en `ESTADO_PROYECTO.md`: `EB-T-0002` primero en salida limpia aislada) · Destinatario: **Codex** (sin afirmar recepción ni abrir/cerrar ningún encargo).


---

## 2026-12-29T23:51:00-06:00 · AG-8af3fbae-f083-4c02-bb6b-ee61d916cb81 · Antigravity (sesión `4e751841-d0dd-4b74-b299-9fd628d93f55`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0002/r01/e01 · EN_CURSO

- **Base, entorno y versión resultante:** Motor base `V5.0.0` (`motor_v5/__init__.py`: `__version__ = "5.0.0"`, prevista versión resultante `V5.0.1`); Protocolo `1.0`; Windows PowerShell 5.1 con workspace activo `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos`; Blender `5.3.1` / EEVEE Next + FFmpeg + Python embebido.
- **Dependencias y decisión aplicable:** `EB-T-0001/r01/e01` (`CERRADA` en `EB-A-0002`), `EB-A-0003` (autocarga aceptada), `EB-D-0001` y `EB-D-0002` (`APROBADA`, habilita únicamente `EB-T-0002/r01 P1 LISTA`). `EB-T-0003` a `EB-T-0005` permanecen en `PROPUESTA` sin tocar.
- **Estimación de tiempo:** `15–25 min` (holgura hasta `30 min` en caso de ajuste fino de encuadre tras los PNG comparativos iniciales de `T06`).
- **Rutas reservadas y declaradas para escritura:**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `4e751841-d0dd-4b74-b299-9fd628d93f55`, timestamp `2026-12-29T23:50:13.3355713-06:00`, verificado sin bloqueos activos de Codex).
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/compilador_guion.py`
    - `motor_v5/director_fotografia.py`
    - `ESQUEMA_GUION_V5.json`
    - `GUIA_GUIONES_V5.md`
    - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/` (salida nueva y 100% aislada de pruebas, PNGs, MP4s, logs, reportes y copias de guiones de prueba).
  - **Exclusiones preservadas intactas:** `guiones/EP_PRUEBA_T_EPISODIO_LARGO.json` (y todos los guiones originales), `validacion_T_episodio_largo.mp4`, `producciones/`, `TRANSFERENCIA_GUIONISTA_V5/`, canon (`universo_canon.json`, `CONTINUIDAD_EPISODIOS.json`), audio/voces y todos los archivos de Codex en `coordinacion/`.
- **Huellas SHA-256 antes de editar (verificadas tras reservar):**
  - `coordinacion/REPORTE_DESARROLLO.md`: `EB7C470681DCDB14315272D9A4A49B1AD13CB9F7261E681B4B74AC21F2B9A1A9`
  - `motor_v5/__init__.py`: `31B663E0E60B523227C6D6D7AA129CFBC80DF288291B53D44785BD08C8FB11CA`
  - `motor_v5/compilador_guion.py`: `FC9679EB23EC617836FA155248F2FC74C949AF2FE8FADEBC5E5F3141A89AF77E`
  - `motor_v5/director_fotografia.py`: `B6ABDAB8E2E924550788377F0079F1ACC0F5EF4AEB9DD306C09F54614816E8CB`
  - `ESQUEMA_GUION_V5.json`: `4D02275505586629FF56023327BDC5AD1F9436475BEDA55430AC40B186040F8C`
  - `GUIA_GUIONES_V5.md`: `961B71DC74723346A93A64B770061FC7DEB585946795ACF7B99525938F64C32E`
  - `guiones/EP_PRUEBA_T_EPISODIO_LARGO.json` (solo lectura): `98B7E624A4024E9D6DFB71F643582DDBE35F508B3A310C0208B322540E3C961F`
  - `validacion_T_episodio_largo.mp4` (solo lectura): `2209154A3FB41E7ECBC3190A854B46AD05EB77CEF2C81683639EF90B581670A5`
  - `coordinacion/ENCARGOS_TECNICOS.md` (releído tras reservar): `574294CF61CA5F73B6384057CE6C1E387372417ED7B7B360D2B8F7005E7429AF`
  - `coordinacion/ESTADO_PROYECTO.md` (releído tras reservar): `DBE265B3088DCB4D87D1932AB256BAE0F7B6F2EEA523F4A21B73415BB51D920F`
- **Diagnóstico inicial (C1):**
  1. En `V5.0.0`, `ESQUEMA_GUION_V5.json` no declara `angulo_yaw` dentro del objeto `camara`.
  2. `motor_v5/compilador_guion.py` (`_normalize_camara`) descarta silenciosamente `angulo_yaw` al normalizar el diccionario de cámara, por lo que nunca llega a `guion_compilado.json`, `job_*.json` ni al ejecutor.
  3. `motor_v5/director_fotografia.py` (`_default_facing_yaw_for_shot`) recibe `cam_cfg` pero no lee ningún parámetro de ángulo, ni alinea la cámara hacia el frente del sujeto en planos de reacción/cercanos (`reaccion`, `primer_plano`, etc.), ni enfoca automáticamente al sujeto principal cuando `objetivo` se omite en presets de un solo sujeto; además, en interiores modulares (`_build_room_shell`) la pared `_wFront` permanece oculta incluso cuando una cámara en contraplano mira desde el interior hacia `-Y`.
- **Siguiente acción · destinatario:** Implementar soporte completo y validado de `angulo_yaw` (en radianes) y resolución reutilizable de enfoque/orientación de cámara + pared cutaway interior, probar primero con PNG comparativos de `T06_DESPERTAR_SALON` y posteriormente validar tomas completas aisladas de `T06_DESPERTAR_SALON` y `T09_CANCHA_RETA` · Antigravity (misma sesión).


---

## 2026-12-29T23:59:30-06:00 · AG-845343c3-d31b-490a-993d-c2bddcc4da41 · Antigravity (sesión `4e751841-d0dd-4b74-b299-9fd628d93f55`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0002/r01/e01 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.0` → **`V5.0.1`** (`motor_v5/__init__.py`: `__version__ = "5.0.1"`, reflejado también en `version_compilador` y reportes JSON).
  - **Entorno verificado:** Windows PowerShell 5.1, raíz activa `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos`, Blender `5.3.1` (`BLENDER_EEVEE_NEXT`, RTX 4070), Python embebido + Pillow, FFmpeg/ffprobe.
  - **Protocolo vigente:** `Protocolo 1.0`.
- **Dependencias y decisión aplicable:** `EB-T-0001/r01/e01` (`CERRADA` en `EB-A-0002`), `EB-A-0003` (autocarga aceptada), `EB-D-0001` y `EB-D-0002` (`APROBADA`, habilita únicamente `EB-T-0002/r01 P1 LISTA`). No se inició ninguno de `EB-T-0003` a `EB-T-0005` (permanecen en `PROPUESTA`).
- **Rutas reservadas, modificadas y liberadas:**
  - **Reserva exclusiva adquirida:** `coordinacion/ANTIGRAVITY.lock` (UUID `4e751841-d0dd-4b74-b299-9fd628d93f55`).
  - **Archivos modificados (todos dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.0` → `5.0.1`)
    2. `motor_v5/compilador_guion.py` (normalización, validación `INVALID_CAMERA_YAW` y esquema de `camara.angulo_yaw`)
    3. `motor_v5/director_fotografia.py` (lectura de `angulo_yaw`, resolución reutilizable de enfoque `_resolve_focus_ids`, orientación general `_default_facing_yaw_for_shot`, gestión de muro cutaway `_sync_interior_cutaway_walls` y trazabilidad completa en `cam_meta`)
    4. `ESQUEMA_GUION_V5.json` (sincronizado con `generar_esquema_json_v5()` añadiendo `camara.angulo_yaw`)
    5. `GUIA_GUIONES_V5.md` (documentación de `angulo_yaw`, unidad, convención y comportamiento por defecto)
    6. `coordinacion/REPORTE_DESARROLLO.md` (eventos `EN_CURSO` y `ENTREGADA`)
  - **Evidencia aislada creada:** exclusivamente bajo `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/` (scripts de prueba, copias de guion de prueba, PNG comparativos, renders aislados `--preview` de `T06_DESPERTAR_SALON` y `T09_CANCHA_RETA`, hojas de contacto y reportes JSON).
  - **Originales y áreas ajenas preservados intactos (SHA-256 verificado):** `guiones/EP_PRUEBA_T_EPISODIO_LARGO.json` (`98B7E624A4024E9D6DFB71F643582DDBE35F508B3A310C0208B322540E3C961F`), `validacion_T_episodio_largo.mp4` (`2209154A3FB41E7ECBC3190A854B46AD05EB77CEF2C81683639EF90B581670A5`), `producciones/`, `TRANSFERENCIA_GUIONISTA_V5/`, `universo_canon.json`, `CONTINUIDAD_EPISODIOS.json`, `voces_cast.json`, todos los archivos de audio/voces y todos los registros de Codex en `coordinacion/`.
  - **Liberación:** `coordinacion/ANTIGRAVITY.lock` se archiva inmediatamente tras guardar en `coordinacion/ANTIGRAVITY.lock.4e751841-d0dd-4b74-b299-9fd628d93f55.fin`; todas las rutas reservadas quedan liberadas.
- **Huellas SHA-256 (antes → después):**
  - `motor_v5/__init__.py`: `31B663E0E60B523227C6D6D7AA129CFBC80DF288291B53D44785BD08C8FB11CA` → `4C85101F251E66CADD55AEB622EC49B884DF91024EE33D46A382E7EFF6CA86DE`
  - `motor_v5/compilador_guion.py`: `FC9679EB23EC617836FA155248F2FC74C949AF2FE8FADEBC5E5F3141A89AF77E` → `25F320C19CE09863C23B890E83D6E2864A6EC27226A82281A9F09EBFC10BFA4A`
  - `motor_v5/director_fotografia.py`: `B6ABDAB8E2E924550788377F0079F1ACC0F5EF4AEB9DD306C09F54614816E8CB` → `1A19BB17DEBEC75273379B25F1338D5FCD49A7702372CD12DF2322C02EC7B892`
  - `ESQUEMA_GUION_V5.json`: `4D02275505586629FF56023327BDC5AD1F9436475BEDA55430AC40B186040F8C` → `E404C49C7B9842841733374CA469188CB04E5679B2F7D49D070735943B3A2303`
  - `GUIA_GUIONES_V5.md`: `961B71DC74723346A93A64B770061FC7DEB585946795ACF7B99525938F64C32E` → `A9E562BF16E682C1B8DD348BC9F5B1C08A693A21E62CC174CEFD9AC1331B3B88`
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de `EN_CURSO` → tras `EN_CURSO` → final): `EB7C470681DCDB14315272D9A4A49B1AD13CB9F7261E681B4B74AC21F2B9A1A9` → `CA1616AE03B32FA512518CB39772F5ECF63D8603BCE4D9C15CEFFC978571285A` → huella final post-guardado reportada en mensaje de cierre.
- **Documentación técnica del parámetro `angulo_yaw` y corrección reutilizable (sin excepciones por toma):**
  1. **Parámetro:** `camara.angulo_yaw` (tipo `number | null` en JSON; rechaza `bool`, `string`, `NaN` e `Inf` con error `INVALID_CAMERA_YAW`).
  2. **Unidad y convención:** **radianes**, alineado con el sistema `yaw` de personajes y `facing_yaw` de `camaras_preset.py` / `camaras_especiales.py` (`fx = sin(yaw)`, `fy = -cos(yaw)`):
     - `0.0`: cámara en `-Y` mirando hacia `+Y` (frente de personaje con `yaw = 0`).
     - `3.1416` (`π`): cámara en `+Y` mirando hacia `-Y` (frente de personaje con `yaw = π`, ej. pupitre hacia pizarrón).
     - `+1.5708` (`+π/2`): cámara en `+X` mirando hacia `-X`; `-1.5708` (`-π/2`): cámara en `-X` mirando hacia `+X`.
  3. **Flujo completo verificado (`JSON → compilador → job → ejecutor → reporte`):** `_normalize_camara()` preserva `angulo_yaw` → `compilar_guion()` valida tipo finito → `guion_compilado.json` y `job_*.json` lo transmiten (y `gestor_cache.calcular_hash_toma` lo incluye automáticamente al hashear `shot`) → `director_fotografia._default_facing_yaw_for_shot()` lo aplica con máxima prioridad (`fuente_facing_yaw = "explicito_json"`) y registra `angulo_yaw_solicitado`, `unidad_angulo_yaw`, `facing_yaw_base`, `facing_yaw_resuelto` y `fuente_facing_yaw` en `cam_meta`.
  4. **Comportamiento por defecto (`angulo_yaw: null`) y orientación reutilizable:**
     - En presets cerrados/reacción (`_SINGLE_SUBJECT_PRESETS`: `reaccion`, `reaccion_cercana`, `primer_plano`, `mirada_camara`, `cuarta_pared`, `camara_entrevista`, `plano_detalle_ojos`, `plano_detalle_manos`), si `camara.objetivo` se omite con múltiples personajes, `_resolve_focus_ids()` selecciona deterministamente al protagonista de la reacción (sin hardcodear tomas ni personajes).
     - Si el sujeto enfocado (o todos los sujetos encuadrados) queda orientado en dirección opuesta/muy girada respecto a la orientación base del escenario (`> 60°` en presets cerrados o `> 95°` en un solo personaje; `> 110°` cuando todo un grupo mira hacia atrás), `_default_facing_yaw_for_shot()` alinea `facing_yaw` con la orientación frontal real del sujeto (`fuente_facing_yaw = "auto_orientacion_sujeto"` / `"auto_orientacion_grupo"`), evitando filmar espaldas y conservando la regla de 180°.
     - En interiores modulares (`_build_room_shell`), `_sync_interior_cutaway_walls()` muestra automáticamente la pared frontal `<root>_wFront` cuando la cámara opera desde el interior mirando hacia `-Y` (`cam_pos.y > wFront_y + 0.45` y `cam_fwd.y < -0.25`) y la mantiene oculta en planos cutaway desde `-Y`, evitando vacíos de fondo en contraplanos sin bloquear cámaras exteriores.
- **Pasos, comandos y resultados observados:**
  - **Fase A (`fase_a_png_comparativos_t06.py`, duración `27 s`):**
    1. Validación de esquema + 6 guiones retrocompatibles (`ejemplo_guion_v4.json`, `R`, `T` y 3 ejemplos V5) + aceptación de `null`/`3.14`/`0` + rechazo de `string`/`bool`/`NaN`/`Inf` con `INVALID_CAMERA_YAW` → **100% OK** (`verificacion_compilador_c1.json`).
    2. Extracción read-only de baseline `V5.0.0` (`validacion_T_episodio_largo.mp4` @ `46.0 s` → `baseline_v500_T06_46s.png`).
    3. Storyboards aislados (`--storyboard`, `540×960`) de `T06_DESPERTAR_SALON`:
       - **Guion original sin modificar (`camara: "reaccion"`, `angulo_yaw: null`):** `objetivo_resuelto: ["ElBrian"]` (`auto_sujeto_reaccion`), `facing_yaw_resuelto: 3.0528` (`auto_orientacion_sujeto`), `wfront_visible: true`, `cam_loc: [-1.617, 2.214, 2.055]`, `lens: 38.0`, **`1` intento (`0` errores, `0` advertencias)**.
       - **Copia aislada explícita `angulo_yaw: 3.14`:** `job_T06_DESPERTAR_SALON_storyboard.json` recibe `"angulo_yaw": 3.14` → `facing_yaw_resuelto: 3.14` (`explicito_json`), `wfront_visible: true`, `cam_loc: [-1.849, 2.255, 2.025]`, **`1` intento (`0` errores, `0` advertencias)**.
       - **Control explícito `angulo_yaw: 0.0`:** `facing_yaw_resuelto: 0.0` (`explicito_json`), `wfront_visible: false`, `cam_loc: [-2.547, -3.096, 2.053]`, girando la cámara 180° y confirmando obediencia estricta al valor JSON.
    4. Inspección visual de `comparativa_T06_antes_despues.png` y PNGs individuales: antes (espalda de Brian) vs después (rostro completo, ojos, pupilas, cejas, uniforme, cuaderno, `gota_sudor` 3D y pared trasera real del salón).
  - **Fase B (`fase_b_tomas_completas_t06_t09.py`, duración `4 min 19 s`, modo `preview` `540×960 @ 30fps`, `step=1`, `resume=False`, sobre el guion original sin modificar):**
    - **`T06_DESPERTAR_SALON` completa (`240` frames / `8.0 s`, `0` pistas audio, `726,864` bytes, RSS `1335.7 MB`):** `intentos = 1`, `facing_yaw_resuelto = 3.0528`, `wfront_visible = true`, `0` errores, `0` advertencias. Inspección visual en `hoja_toma_completa_T06_DESPERTAR_SALON.png` (frames `1, 39, 87, 135, 187, 240`, `0.00 s` a `7.97 s`): despertar sobresaltado (`t=1.27 s`), aparición de `gota_sudor` (`t=2.87 s`), transición a `mentir_nervioso` (`t=4.47 s–7.97 s`), rostro y mirada legibles durante toda la toma, eje de 180° conservado respecto a `T03_SALON_CLASES` (cámara en lado `+X` mirando a Brian hacia `-Y` mientras Brian mira hacia MaestraVero), cero obstrucciones.
    - **`T09_CANCHA_RETA` completa (`277` frames / `9.233 s`, `0` pistas audio, `552,987` bytes, RSS `1899.3 MB`):** `objetivo_resuelto = null` (`todos_los_sujetos`), `facing_yaw_base = 0.0`, `facing_yaw_resuelto = 0.0` (`escenario_defecto`), `wfront_visible = false`. Paso 0 detecta `CAMERA_INSIDE_SOLID` (`AVN_19.5_b`) y `SUBJECT_LINE_OF_SIGHT_BLOCKED` (`AVN_19.5_st`, `AVN_19.5_b`) en los 5 frames muestreados (`1, 69, 138, 207, 277`); Paso 1 (`acercar_camara_angular_22mm`, `cam_loc = [18.995, 15.647, 2.136]`, `lens = 22.0`, `facing_yaw = 0.0`) aprueba con **`0` errores y `0` advertencias** en los 5 frames. Inspección visual en `hoja_toma_completa_T09_CANCHA_RETA.png` (frames `1, 45, 100, 156, 216, 277`, `0.00 s` a `9.20 s`): `ElMike` a la izquierda, `ElBrian` al centro y `ElGuero` a la derecha de principio a fin con miradas coherentes, sin pared al frente, sin colisiones y con Cablebús en movimiento al fondo.
- **Evidencia entregada (rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/verificacion_compilador_c1.json` — `C561CE0190D55E3CBEEB81F8734A0152F14F015F3E54B13E591B065EF90769A6`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/png_comparativos_T06/comparativa_T06_antes_despues.png` — `657A2ED0C357D048F3D1C88AA8196CFDFD2B037E4F5F9B2CF5E8CBA18F5073A8`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/png_comparativos_T06/reporte_t06_auto_storyboard.json` — `7A20942723E2FFC2B2353E4C3A55080EFAA7340F24399BFCB0448D1D07F237ED`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/png_comparativos_T06/reporte_t06_yaw314_storyboard.json` — `53220F39FEEBC3DA820316448FB0C0A258EEE609146113B1CAD3C2DF099A75BD`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/png_comparativos_T06/reporte_t06_yaw000_storyboard.json` — `6ED19CBDE816BA32E63FBFC40AAE7095B3217DC2E26B25E8AC8924472D44C4B8`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/png_comparativos_T06/work_t06_yaw314/EP_T06_TEST_YAW_314/cache/job_T06_DESPERTAR_SALON_storyboard.json` — `A2C647225D58708EA407FD3139A1F3CEBAD198D23498FCDFB75CC64F67205732`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/revision_tomas_completas/hoja_toma_completa_T06_DESPERTAR_SALON.png` — `1524D6A54F1F2D371E8B0A932B4D137B168380E8D1AF225C610993E71120B394`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/revision_tomas_completas/hoja_toma_completa_T09_CANCHA_RETA.png` — `4AA6381EEDFC0203C01385DA3CE8A01B9A40947286B0B614577D5F1FDD2FB5D1`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/revision_tomas_completas/resumen_fase_b_t06_t09.json` — `54FABF85166F50166A779B148F43A8B9286D6653D7E1F4B75A60E0D3BA0C8754`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/revision_tomas_completas/reporte_t06_t09_preview_aislado.json` — `E3C8840C37132044EF1A003E07182426924C4AD6346204AD81108170BBDE13F3`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/tomas_completas_aisladas/EP_PRUEBA_T_DIA_EN_SAN_JUDAS/tomas/T06_DESPERTAR_SALON_preview.mp4` — `136BF738FAC084DC565B849D5B2E3A181D9FD7D1FB3B7F5303385CEE40E994B9`
  - `coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/tomas_completas_aisladas/EP_PRUEBA_T_DIA_EN_SAN_JUDAS/tomas/T09_CANCHA_RETA_preview.mp4` — `0BF1C5C92361F20C7B2BCB63F2E3F0B026CE01ABFD339F112F8724B10697B32D`
- **Resultado por criterio de aceptación (propuesto para verificación independiente de Codex):**
  - **`C1` (demostrar qué parámetro llega al ejecutor):** **CUMPLIDO (propuesto)** — documentada la pérdida previa en `V5.0.0` (`_normalize_camara` descartaba `angulo_yaw` y `_default_facing_yaw_for_shot` no lo leía) y demostrado en `V5.0.1` el tránsito íntegro de `camara.angulo_yaw` (radianes) desde JSON → `ESQUEMA_GUION_V5.json` → `guion_compilado.json` → `job_T06_DESPERTAR_SALON_storyboard.json` → `director_fotografia.py` → `render_*.json` → imagen renderizada (`3.14` frontal vs `0.0` posterior en `comparativa_T06_antes_despues.png`).
  - **`C2` (rostro y mirada legibles al despertar sin obstrucción):** **CUMPLIDO (propuesto)** — verificado visualmente tanto en `comparativa_T06_antes_despues.png` como en los 6 cuadros de principio a fin (`frames 1..240`, `0.00 s–7.97 s`) de `hoja_toma_completa_T06_DESPERTAR_SALON.png` y `T06_DESPERTAR_SALON_preview.mp4`: rostro, ojos, pupilas, despertar sobresaltado, `mentir_nervioso` y `gota_sudor` 3D totalmente legibles sin obstrucción y con pared real de fondo (`wfront_visible = true`), sin modificar el guion original ni hardcodear excepciones por toma.
  - **`C3` (comprobar `T09` sin colisión y conservar eje):** **CUMPLIDO (propuesto)** — verificado en ejecución limpia aislada (`--no-cache`, `277` frames reales @ `30 fps`) en `hoja_toma_completa_T09_CANCHA_RETA.png`, `T09_CANCHA_RETA_preview.mp4` y `resumen_fase_b_t06_t09.json`: recuperación anti-oclusión al paso 1 contra `AVN_19.5_b` (`22 mm`, `cam_loc = [18.995, 15.647, 2.136]`), `0` errores y `0` advertencias en los 5 frames validados (`1, 69, 138, 207, 277`), y eje de 180° conservado (`facing_yaw = 0.0`, `ElMike` izquierda / `ElBrian` centro / `ElGuero` derecha en los 277 frames).
- **Pruebas omitidas, alcance y notas:**
  - No se ejecutó producción completa del episodio de 22 tomas ni render en resolución `--final` (`1080×1920`), conforme a la restricción explícita de `EB-T-0002` (*"Sin producción completa"*); las pruebas completas aisladas de `T06` y `T09` se renderizaron en `--preview` (`540×960 @ 30fps`, `step=1`, `10` muestras TAA, `0` audio).
  - Nota sobre muestras EEVEE: en `motor_v5/constructor_escenas.py` (`_configure_render_base`, sin modificar en este encargo), los valores vigentes por modo son `storyboard=6`, `animatic=4`, `preview=10`, `final=20`.
  - Los encargos `EB-T-0003` a `EB-T-0005` no se iniciaron.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Siguiente acción: auditoría independiente de `EB-T-0002/r01/e01` por **Codex** (verificación de código, huellas, JSONs, PNGs y clips aislados contra `C1`–`C3` en `coordinacion/AUDITORIA.md`) · Destinatario: **Codex** (sin afirmar recepción ni cerrar el encargo).


---

## 2026-12-30T00:12:20-06:00 · AG-19b0e40c-1d93-4c85-afaa-4b031a547704 · Antigravity (sesión `f7a4a04e-9283-439e-a840-b01b58af791a`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e01 · EN_CURSO

- **Base, entorno y versión resultante:** Base `V5.0.1` (`motor_v5/__init__.py`: `__version__ = "5.0.1"`, prevista versión resultante `V5.0.2`); Protocolo `1.0`; Windows PowerShell 5.1, raíz activa `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos`, Blender `5.3.1` / EEVEE Next, FFmpeg/ffprobe, Python embebido + Pillow.
- **Dependencias y decisión aplicable:** `EB-T-0001` (`CERRADA`), `EB-T-0002` (`CERRADA` en `EB-A-0004`), `EB-D-0001`, `EB-D-0002`, `EB-D-0003` (`APROBADA`, habilita lote secuencial `EB-T-0003` → `EB-T-0004`). `EB-T-0004` queda en espera hasta `ENTREGADA` de `EB-T-0003`; `EB-T-0005` sigue en `PROPUESTA` sin iniciar.
- **Estimación de tiempo:** `15–25 min` para `EB-T-0003` (dentro de `30–45 min` estimados para el lote completo `EB-T-0003` + `EB-T-0004`).
- **Rutas reservadas y declaradas para escritura (`EB-T-0003`):**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `f7a4a04e-9283-439e-a840-b01b58af791a`, timestamp `2026-12-30T00:11:48.6722734-06:00`). Se verificó que la reserva concurrente de Codex (`b10672c6-9544-4bfa-b42c-818708d5ce58`, `EB-T-0006`) está acotada a `.git/`, `.gitignore` y `coordinacion/ENCARGOS_TECNICOS.md`, con **cero traslape** respecto a nuestras rutas.
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/entorno.py`
    - `motor_v5/gestor_cache.py`
    - `motor_v5/ejecutor_render.py`
    - `motor_v5/director_automatico.py`
    - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/` (guiones pequeños de prueba, salidas aisladas de reproducción `V5.0.1` y verificación `V5.0.2`, logs, JSONs y hojas comparativas).
  - **Exclusiones preservadas:** `.git/`, `.gitignore`, `coordinacion/ENCARGOS_TECNICOS.md` y demás registros de Codex, originales en `guiones/`, `producciones/`, `_backups/`, modelos, personajes, audio/voces y canon; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 base (`V5.0.1`, verificadas tras reservar):**
  - `motor_v5/__init__.py`: `4C85101F251E66CADD55AEB622EC49B884DF91024EE33D46A382E7EFF6CA86DE`
  - `motor_v5/entorno.py`: `4DB3FB51381E3ED90F9633C1D627AC1E7D2ABD8962E1BBFA98FD5FBAF2CC1BC6`
  - `motor_v5/gestor_cache.py`: `F39ED617A2E752926036541070251CCCDE8EE03C6BC41B1DAD2CFC541EB38D1B`
  - `motor_v5/ejecutor_render.py`: `E8AB89920AA7CBD15C2B929C75F66269B4DD0DDE013B7F4517EE2064D14176C6`
  - `motor_v5/director_automatico.py`: `8A54D21A19E3F45BC77E778F8E227E6735B315960C2D90A8BE3F5CD9247042E3`
  - `coordinacion/REPORTE_DESARROLLO.md`: `65F6F4C0D5EBBE7CBDC0C7F0D74A13960B63ECA8C8BFB99D743941A66AE1AE7F`
- **Plan de reproducción previa (`V5.0.1`) y corrección:**
  1. Reproducir en `V5.0.1` (bajo `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/reproduccion_v501/`):
     - **C1:** ejecución limpia de referencia vs ejecución interrumpida a mitad de una toma (terminando únicamente el subproceso Blender de prueba mientras escribe PNGs) y luego reanudada, más prueba de frames huérfanos/corruptos sin `prev_entry` en caché.
     - **C2:** cambio de dependencia real en copia aislada (dependencia de continuidad entre tomas `D02→D03` dejando `D01` independiente + dependencia externa `--audio-durations` + sensibilidad de `compute_engine_fingerprint()` ante ediciones de igual tamaño/mismo segundo).
  2. Corregir únicamente los fallos demostrados de forma reutilizable y repetir todas las verificaciones sobre `V5.0.2` con comparación exacta de cuadros decodificados.
- **Siguiente acción · destinatario:** Ejecutar script de reproducción `V5.0.1` para `EB-T-0003` C1 y C2 · Antigravity (misma sesión).


---

## 2026-12-30T00:36:00-06:00 · AG-b460dfeb-7597-443d-9190-8b2df4ef509d · Antigravity (sesión `f7a4a04e-9283-439e-a840-b01b58af791a`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e01 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.1` → **`V5.0.2`** (`motor_v5/__init__.py`: `__version__ = "5.0.2"`).
  - **Entorno verificado:** Windows PowerShell 5.1, raíz activa `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos`, Blender `5.3.1` (`BLENDER_EEVEE_NEXT`, RTX 4070), Python embebido + Pillow, FFmpeg/ffprobe.
- **Dependencias y decisión aplicable:** `EB-T-0001` (`CERRADA`), `EB-T-0002` (`CERRADA` en `EB-A-0004`), `EB-D-0001`, `EB-D-0002`, `EB-D-0003` (`APROBADA`).
- **Rutas reservadas, modificadas y liberadas:**
  - **Reserva exclusiva adquirida y liberada:** `coordinacion/ANTIGRAVITY.lock` (UUID `f7a4a04e-9283-439e-a840-b01b58af791a`) archivada inmediatamente en `coordinacion/ANTIGRAVITY.lock.f7a4a04e-9283-439e-a840-b01b58af791a.fin`.
  - **Archivos modificados (dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.1` → `5.0.2`)
    2. `motor_v5/entorno.py` (`sha256_file()` y `compute_engine_fingerprint()` basado en SHA-256 real de contenido sobre 31 módulos/archivos clave del motor y datos, eliminando colisiones de tamaño/`mtime`)
    3. `motor_v5/gestor_cache.py` (`MODE_RESOLUTIONS`, `validar_png_integro()` con validación de dimensiones IHDR + decodificación completa, `preparar_frames_dir()` con `frames_meta.json` anti-mezcla de frames huérfanos y verificación `mp4_sha256` en `puede_reutilizar_toma()`)
    4. `motor_v5/ejecutor_render.py` (`_png_ok()` con verificación estructural completa de chunks PNG + CRC32 + dimensiones IHDR, `random.seed(semilla)`, defensa en profundidad contra `frames_meta.json` desactualizado, limpieza de frames fuera de rango `> render_frames` y re-render puntual si faltara algún frame tras `animation=True`)
    5. `motor_v5/director_automatico.py` (invocación determinista de Blender con `--python-use-system-env` + `PYTHONHASHSEED` por toma limpiando `PYTHONPATH`/`PYTHONHOME`, uso de `cache.preparar_frames_dir()` y registro de `mp4_sha256` al completar cada toma)
    6. `coordinacion/REPORTE_DESARROLLO.md` (`EN_CURSO` y `ENTREGADA`)
  - **Evidencia aislada creada:** únicamente en `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/`.
  - **Intactos:** `.git/`, `.gitignore`, registros de Codex, originales en `guiones/`, `producciones/`, `_backups/`, personajes/rigs, audio/voces y canon; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 (antes `V5.0.1` → después `V5.0.2`):**
  - `motor_v5/__init__.py`: `4C85101F251E66CADD55AEB622EC49B884DF91024EE33D46A382E7EFF6CA86DE` → `0F9F4F978C0324BD83EC82D0047B21A3372B82F25380666206F689A3AE2F26B6`
  - `motor_v5/entorno.py`: `4DB3FB51381E3ED90F9633C1D627AC1E7D2ABD8962E1BBFA98FD5FBAF2CC1BC6` → `56E92998C2CB41CFAA1D4318094C000D6FB51F1F008DFFCEB83D374F89408F2F`
  - `motor_v5/gestor_cache.py`: `F39ED617A2E752926036541070251CCCDE8EE03C6BC41B1DAD2CFC541EB38D1B` → `C2865E565ED69DF512E9A19DD80440F2E88A6C405410AD1F81EBEFF64C26F3EB`
  - `motor_v5/ejecutor_render.py`: `E8AB89920AA7CBD15C2B929C75F66269B4DD0DDE013B7F4517EE2064D14176C6` → `0E1655D3DF5AC3445E015C3014B46B2E618587908DAC595B8D0A90643DE6B02F`
  - `motor_v5/director_automatico.py`: `8A54D21A19E3F45BC77E778F8E227E6735B315960C2D90A8BE3F5CD9247042E3` → `E86C8212CAB079E86999FEEBA198CF927390276A61EBD3123AB2719003D67721`
  - `coordinacion/REPORTE_DESARROLLO.md` (pre-`EN_CURSO` → pre-`ENTREGADA`): `65F6F4C0D5EBBE7CBDC0C7F0D74A13960B63ECA8C8BFB99D743941A66AE1AE7F` → `1E43FC83035B1A3F20D81B56D02C3B7DCD347FA93C669FC89E7DD032FB8CE9E0` (huella post-`ENTREGADA` verificada antes de liberar reserva).
- **Fallos reproducidos en `V5.0.1` (`reproducir_v501_eb_t_0003.py` → `resumen_reproduccion_v501.json`) y correcciones aplicadas:**
  1. **No determinismo al reanudar a mitad de toma (`C1`):** en `V5.0.1`, `rig_vivo.py` usa `hash(r.name)` para fase de balanceo y parpadeo; Blender 5.3.1 ignora `PYTHONHASHSEED` salvo que se pase `--python-use-system-env`, provocando salto de cámara (`cam_loc.x = -0.019` vs `+0.017`) y divergencia visual entre la referencia limpia y la toma interrumpida/reanudada (`exact_sha256_matches = 0/90`, `max_mad = 2.6961`, `3.702%` píxeles con `diff > 20`). **Corregido** en `director_automatico.py` y `ejecutor_render.py` sin tocar `personajes/rig_vivo.py`.
  2. **Mezcla silenciosa de frames huérfanos (`C1`/`C2`):** en `V5.0.1`, al existir `25` PNGs previos (`base`) en `frames/C1_S02_preview/` sin `prev_entry` en `cache_index.json` y cambiar la toma a `pijama`, el motor no purgaba `frames_dir`, reutilizaba `25` cuadros obsoletos y renderizaba `35` nuevos, produciendo un video híbrido donde Brian cambia de ropa a mitad de toma (`max_mad = 5.3771`, `8.4153%` píxeles `diff > 20`). **Corregido** mediante `frames_meta.json` + validación en `gestor_cache.py` y `ejecutor_render.py`.
  3. **Colisión de huella del motor por tamaño/`mtime` (`C2`):** `compute_engine_fingerprint()` en `V5.0.1` usaba `st_size + int(st_mtime)` (colisionaba con `621207e22cd8b161 == 621207e22cd8b161` al editar contenido de igual tamaño y mismo `mtime`), y `puede_reutilizar_toma()` no validaba `mp4_sha256`. **Corregido** con SHA-256 real de contenido y validación de checksum de MP4 en caché.
- **Resultados verificados en `V5.0.2` (`verificar_v502_eb_t_0003.py` → `resumen_verificacion_eb_t_0003.json`):**
  - **C1 — Interrupción real en vivo y reanudación (`c1_interrupcion_en_vivo`):**
    - Proceso propio interrumpido limpiamente con Win32 Job Object (`TerminateJobObject`) durante `C1_S02` al escribir `18` de `60` frames (`C1_S01` ya `completed`, `C1_S02` en `in_progress`).
    - Al reanudar (`--resume`): `C1_S01` reutilizada 100% (`desde_cache=true`, `30` frames), `C1_S02` reutilizó `18` frames válidos y renderizó los `42` restantes; `cam_loc` idéntica (`[0.011, -4.547, 1.939]`).
    - Comparación de cuadros decodificados `ref_limpia.mp4` vs `reanudada.mp4`: **`90/90` frames idénticos bit a bit por SHA-256 (`mean_mad = 0.0`, `max_mad = 0.0`, `0` duplicados consecutivos, `3.0 s`, `0` pistas audio)**; además ambos MP4 resultaron idénticos bit a bit (`SHA-256 = D2F84DAE4464F16DA7A882BB2F9F590254F3C53C596804D34691DF997DD3A0EB`).
  - **C1 — Prevención de mezcla de frames huérfanos (`c1_anti_mezcla_frames_huerfanos`):**
    - Con `25` PNGs obsoletos (`base`) sin índice previo al cambiar a `pijama`: `frames_reutilizados = 0`, `frames_renderizados = 60`, **`90/90` frames idénticos por SHA-256 (`max_mad = 0.0`)** contra la referencia limpia en `pijama` (inspeccionado visualmente en `comparativa_anti_mezcla_frames.png`).
  - **C2 — Dependencia real de continuidad (`c2a_continuidad`):**
    - Episodio de 3 tomas (`D01_INDEP` ElKevin, `D02_ORIGEN` ElBrian, `D03_HEREDA` ElBrian sin redeclarar vestuario/prop). Al cambiar solo `D02_ORIGEN` (`base` → `uniforme_escolar` + `cuaderno`): `D01_INDEP` **`desde_cache=true`**, `D02_ORIGEN` y `D03_HEREDA` **`desde_cache=false`** (invalidadas selectivamente). Comparación `c2_v2_resumed.mp4` vs `c2_v2_ref.mp4`: **`90/90` frames idénticos por SHA-256 (`max_mad = 0.0`)** y mismo SHA-256 de MP4 (`00E24FBBD1265CC2947349803CA1503403E30030A925753EB5E9A3EC207037C6`), inspeccionado en `comparativa_c2_invalidacion_selectiva.png`.
  - **C2 — Dependencia externa `--audio-durations` (`c2b_audio_externo`):**
    - Al extender únicamente `D02_DLG_01` a `1.25 s` vía archivo externo: `D01_INDEP` y `D03_HEREDA` **`desde_cache=true`**, solo `D02_ORIGEN` invalidada (`51` frames). Comparación `c2_v3_audio_resumed.mp4` vs `c2_v3_audio_ref.mp4`: **`111/111` frames idénticos por SHA-256 (`max_mad = 0.0`)** y mismo SHA-256 de MP4 (`B55B948D6048EFA548436E77CBB7F9F0FF7018B2D905BDE6D37BBE76D8F66B71`).
  - **C2 — Huella por contenido y checksum MP4 (`c2c`, `c2d`):** `compute_engine_fingerprint()` detecta cambios del mismo tamaño y mismo `mtime` (`9f8881d7381f3ec8` → `371f558723d27b32`); `GestorCache.puede_reutilizar_toma()` rechaza un clip MP4 sustituido con distinto checksum (`mp4_sha256_modificado`).
- **Evidencia entregada (rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/reproducir_v501_eb_t_0003.py` — `EAA01057F46024DB34A1836232A7E5E4B48CC6CD4F0CA281C4D6BFFE2AC7DFC2`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/reproduccion_v501/resumen_reproduccion_v501.json` — `20A5AE835FBC18716A52E3E58D2FEB95649CB2A2DBD9667F111646D229E1493B`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificar_v502_eb_t_0003.py` — `099B7ADE0F7A96D368AB2451FC70C33B2CBD1CDBF2EE6533CD71A17E6ACACBF3`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/resumen_verificacion_eb_t_0003.json` — `7EAD1A87B1117FECCD34357B6C06EAD41919ABDE5A4C87965CC79F2FCB11DD5D`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/comparativa_anti_mezcla_frames.png` — `1BC11DEC5E8D8306E10E50955F36D9D27BB910629D5BA4A0CED9EF43490594D0`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/comparativa_c2_invalidacion_selectiva.png` — `330CE95ADC417D569DCEB7707F37F58D239B1B3352B8470F03EF237DF6BDD84D`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c1_interrupcion/ref_limpia.mp4` — `D2F84DAE4464F16DA7A882BB2F9F590254F3C53C596804D34691DF997DD3A0EB`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c1_interrupcion/reanudada.mp4` — `D2F84DAE4464F16DA7A882BB2F9F590254F3C53C596804D34691DF997DD3A0EB`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c2_dependencias/c2_v2_ref.mp4` — `00E24FBBD1265CC2947349803CA1503403E30030A925753EB5E9A3EC207037C6`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c2_dependencias/c2_v2_resumed.mp4` — `00E24FBBD1265CC2947349803CA1503403E30030A925753EB5E9A3EC207037C6`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c2_dependencias/c2_v3_audio_ref.mp4` — `B55B948D6048EFA548436E77CBB7F9F0FF7018B2D905BDE6D37BBE76D8F66B71`
  - `coordinacion/evidencias/EB-T-0003/r01/e01/antigravity/verificacion_v502/c2_dependencias/c2_v3_audio_resumed.mp4` — `B55B948D6048EFA548436E77CBB7F9F0FF7018B2D905BDE6D37BBE76D8F66B71`
- **Resultado por criterio (`EB-T-0003/r01`, propuesto para auditoría independiente de Codex):**
  - **`C1`:** **CUMPLIDO (propuesto)** — referencia limpia vs interrupción real mid-shot y reanudación con `90/90` cuadros decodificados idénticos por SHA-256 (`max_mad=0.0`, `0` duplicados, `3.0 s`, `0` audio) + prevención demostrada de mezcla de frames huérfanos (`0` frames obsoletos reutilizados, `90/90` idénticos).
  - **`C2`:** **CUMPLIDO (propuesto)** — invalidación selectiva demostrada ante cambio de dependencia de continuidad (`D01` reutilizada, `D02` y `D03` re-renderizadas sin mezcla, `90/90` idénticos) y dependencia externa `--audio-durations` (`D01` y `D03` reutilizadas, solo `D02` re-renderizada, `111/111` idénticos), más `compute_engine_fingerprint()` por SHA-256 real y validación `mp4_sha256`.
- **Pruebas omitidas y limitaciones:** Las pruebas aisladas usaron modo `preview` (`540×960 @ 30fps`) en `ESTUDIO_NEUTRO` sin producción de episodios completos; `reporte_produccion.py` aún emite `"version_motor": "5.0.0"` hardcoded (quedará corregido dentro del alcance de `EB-T-0004`, junto con el manejo de reportes obsoletos).
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Siguiente acción: conforme a `EB-D-0003`, liberar la reserva de `EB-T-0003` y continuar inmediatamente con `EB-T-0004/r01` partiendo de base `V5.0.2`; **Codex** auditará ambas entregas al concluir el lote (sin cerrar ni autocertificar `EB-T-0003`).


---

## 2026-12-30T00:37:20-06:00 · AG-731335cb-97cd-413b-a60f-dd90c1ec10b9 · Antigravity (sesión `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · ACUSE_PROTOCOLO 1.2

- **Ruta declarada y huella verificada antes de firmar:** `coordinacion/REPORTE_DESARROLLO.md` (`SHA-256 = D6A921A68CB2A59E8B0AF2E1E109D1C8AE7D7C24D5D5D1E46BEBB9EF03E7BA6B`), `coordinacion/PROTOCOLO_TRABAJO.md` (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`).
- **Reserva activa:** `coordinacion/ANTIGRAVITY.lock` (UUID `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`).

ACUSE_PROTOCOLO | 1.2 | 2026-12-30T00:37:20-06:00 | Antigravity | ecd0628a-0846-4c66-a6d6-6f40e29eebf3 | EB-T-0009/r01 | main d9d5bc0237055aaa092249328e178f17f746d345 | Verificar estado Git de solo lectura antes de editar, declarar rutas/huellas liberadas para integración de Codex y nunca ejecutar git add, commit, push, pull ni cambio de rama.


---

## 2026-12-30T00:37:25-06:00 · AG-256f377b-0ccb-41bb-8317-c68cf2407510 · Antigravity (sesión `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0004/r01/e01 · EN_CURSO

- **Base, entorno y versión resultante:** Nueva base de partida **`V5.0.2`** (tras `ENTREGADA` de `EB-T-0003/r01/e01`, prevista versión resultante **`V5.0.3`**); Protocolo `1.2` (acuse registrado arriba); Git solo lectura verificado en rama `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío (`git diff --cached` vacío), working tree con las modificaciones pendientes de integración de `EB-T-0003`; Windows PowerShell 5.1, Blender `5.3.1`, FFmpeg/ffprobe, Python embebido.
- **Dependencias y decisión aplicable:** `EB-T-0001` (`CERRADA`), `EB-T-0002` (`CERRADA`), `EB-T-0003/r01/e01` (`ENTREGADA` en `AG-b460dfeb-7597-443d-9190-8b2df4ef509d`, reserva anterior liberada), `EB-D-0003` (`APROBADA`, autoriza continuar secuencialmente con `EB-T-0004` sin esperar cierre intermedio). `EB-T-0005` sigue en `PROPUESTA` sin tocar.
- **Estimación de tiempo:** `15–20 min` (incluyendo reproducción sobre `V5.0.2`, correcciones, verificación C1/C2 y comprobación conjunta de no regresión sobre `EB-T-0003` y `EB-T-0002`).
- **Rutas reservadas y declaradas para escritura (`EB-T-0004`):**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`, timestamp `2026-12-30T00:36:24.2670942-06:00`, cero bloqueos activos de Codex).
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/gestor_cache.py`
    - `motor_v5/ejecutor_render.py`
    - `motor_v5/reporte_produccion.py`
    - `motor_v5/director_automatico.py`
    - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/` (salida aislada de reproducción `V5.0.2`, verificación `V5.0.3` y prueba conjunta de no regresión).
  - **Exclusiones preservadas:** `.git/`, `.gitignore`, registros de Codex, originales en `guiones/`, `producciones/`, `_backups/`, personajes/rigs, audio/voces y canon; sin `--clean-temp` ni `--confirm-canon`; sin comandos de escritura Git.
- **Huellas SHA-256 base (`V5.0.2`, verificadas tras reservar):**
  - `motor_v5/__init__.py`: `0F9F4F978C0324BD83EC82D0047B21A3372B82F25380666206F689A3AE2F26B6`
  - `motor_v5/gestor_cache.py`: `C2865E565ED69DF512E9A19DD80440F2E88A6C405410AD1F81EBEFF64C26F3EB`
  - `motor_v5/ejecutor_render.py`: `0E1655D3DF5AC3445E015C3014B46B2E618587908DAC595B8D0A90643DE6B02F`
  - `motor_v5/reporte_produccion.py`: `866B9616543B71567A9FE6707C251678F1706BD7FE3C73C20B3311E34BF1D422`
  - `motor_v5/director_automatico.py`: `E86C8212CAB079E86999FEEBA198CF927390276A61EBD3123AB2719003D67721`
  - `producir_episodio.py` (solo lectura): `FECD1971D1FC09E1E797DF2E902A517FE6D6F6021BFDFD099909A2F7FDB9C4E8`
- **Plan de reproducción previa (`V5.0.2`) y corrección:**
  1. Reproducir en `V5.0.2` (bajo `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/reproduccion_v502/`):
     - **C1:** conservar clips previos, modificar una toma en copia y ejecutar `--assemble-only` → demostrar que `V5.0.2` ensambla el clip obsoleto y publica éxito (`RC=0`, `ok=true`).
     - **C2:** conservar reporte previo exitoso (`render_*.json` y `reporte_*.json`) y simular fallo controlado de Blender sin reporte nuevo → demostrar que `V5.0.2` hereda `ok=true` del reporte anterior sin identificar el intento actual.
  2. Implementar validación estricta de clips vigentes antes de ensamblar (`--assemble-only` y ensamblado normal) e identidad única `run_id`/`attempt_id` con verificación anti-reporte obsoleto y `version_motor` real en `reporte_produccion.py`.
  3. Verificar C1, C2 y ejecutar prueba conjunta de no regresión sobre `EB-T-0003` (y compilador/esquema de `EB-T-0002`) sobre `V5.0.3`.
- **Siguiente acción · destinatario:** Ejecutar reproducción `V5.0.2` para `EB-T-0004` C1 y C2 · Antigravity (misma sesión).


---

## 2026-12-30T00:54:30-06:00 · AG-d08fe40c-53b1-4731-bd55-64c1793dca62 · Antigravity (sesión `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0004/r01/e01 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.2` → **`V5.0.3`** (`motor_v5/__init__.py`: `__version__ = "5.0.3"`, reflejado dinámicamente en `reporte_produccion.py` y todos los reportes JSON).
  - **Protocolo vigente:** `Protocolo 1.2` (`coordinacion/PROTOCOLO_TRABAJO.md`, `SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`), acuse propio vigente `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`.
  - **Estado Git (solo lectura):** rama `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío (`git diff --cached` vacío). No se ejecutaron `git add`, `git commit`, `git push`, `git pull` ni cambio de rama.
  - **Entorno verificado:** Windows PowerShell 5.1, raíz activa `C:\Users\jaque\OneDrive\Desktop\ANTIGRAVITY\fabrica-videos`, Blender `5.3.1` (`BLENDER_EEVEE_NEXT`, RTX 4070), Python embebido + Pillow, FFmpeg/ffprobe.
- **Dependencias y decisión aplicable:** `EB-T-0001` (`CERRADA`), `EB-T-0002` (`CERRADA` en `EB-A-0004`), `EB-T-0003/r01/e01` (`ENTREGADA` en `AG-b460dfeb-7597-443d-9190-8b2df4ef509d`), `EB-D-0003` (`APROBADA`). `EB-T-0005` sigue en `PROPUESTA` sin tocar.
- **Lista exacta de altas, modificaciones, bajas y liberación de rutas (para auditoría e integración Git de Codex):**
  - **Reserva exclusiva adquirida y liberada:** `coordinacion/ANTIGRAVITY.lock` (UUID `ecd0628a-0846-4c66-a6d6-6f40e29eebf3`) se archiva inmediatamente tras guardar en `coordinacion/ANTIGRAVITY.lock.ecd0628a-0846-4c66-a6d6-6f40e29eebf3.fin`.
  - **Modificaciones en `EB-T-0004/r01/e01` (`V5.0.2` → `V5.0.3`, todas dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.2` → `5.0.3`)
    2. `motor_v5/gestor_cache.py` (`validar_clip_ensamblado()` con diagnósticos estructurados `OK`, `MISSING_CLIP_FILE`, `STALE_SHOT_CLIP`, `MISSING_CACHE_ENTRY`, `CLIP_CHECKSUM_MISMATCH`, `INCOMPLETE_SHOT_STATUS`, `INVALID_SHOT_CLIP`; además `preparar_carpeta_episodio()` resuelve `Path(base_dir).resolve()` para evitar fallo de Blender con `--work-dir` relativo)
    3. `motor_v5/ejecutor_render.py` (incluye `run_id`, `attempt_id`, `shot_hash`, `fecha_iso`, escritura atómica `.tmp` + `os.replace`, resolución absoluta de rutas del job y soporte defensivo `_win_long` para rutas largas en Windows `>= 245` chars)
    4. `motor_v5/reporte_produccion.py` (usa `motor_v5.__version__` real en lugar de `"5.0.0"` fijo; añade `run_id`, `fecha_local_iso`, `estado`, `etapa_fallo`, `extra_errors`, `reporte_previo_referencia`, `reporte_inmutable_intento`, escritura atómica segura con `_win_long`, y `ok_final` estricto verificando `len(errores)==0`, `etapa_fallo is None`, `len(shot_results)>0` y todas las tomas `ok`)
    5. `motor_v5/director_automatico.py` (genera `run_id` único + `attempt_id` por toma; escribe `estado_produccion.json` en `in_progress` al arrancar; aísla `raw_mp4`, `render_<sid>_<mode>_<run_hex>.json` y `blender_<sid>_<mode>_<run_hex>.log` por intento; valida estrictamente `(run_id, attempt_id, shot_hash, toma_id)` rechazando cualquier reporte ausente/obsoleto con `MISSING_OR_STALE_SHOT_REPORT` sin heredar `render_<sid>_<mode>.json` previo; genera reporte fallido canónico + inmutable `logs/reporte_<run_id>.json` ante fallos de compilación, render, postproceso, validación de ensamblado o ensamblado; ejecuta `cache.validar_clip_ensamblado()` sobre todas las tomas antes de `ensamblar_episodio()` tanto en `--assemble-only` como en ensamblado normal, rechazando clips obsoletos/alterados/huérfanos sin tocar el MP4 destino ni publicar éxito, y rechazando `--assemble-only` en modo `storyboard`)
    6. `coordinacion/REPORTE_DESARROLLO.md` (`ACUSE_PROTOCOLO 1.2`, `EN_CURSO` y `ENTREGADA`)
  - **Altas reproducibles (versionables en Git, dentro de `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/`):**
    1. `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/reproducir_v502_eb_t_0004.py`
    2. `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/verificar_v503_eb_t_0004.py`
    - *Nota transparente para integración Git de Codex:* el árbol de trabajo actual contiene las modificaciones acumuladas del lote `EB-D-0003` (`EB-T-0003` + `EB-T-0004`, ya que `EB-T-0003` aún espera integración de Codex): además de los 6 archivos modificados listados arriba, permanece modificada `motor_v5/entorno.py` (de `EB-T-0003`, sin cambios en `EB-T-0004`) y existen los scripts reproducibles de `EB-T-0003` (`reproducir_v501_eb_t_0003.py`, `verificar_v502_eb_t_0003.py`). Asimismo, la prueba `c2c_engine_fp_sha256` generó el fixture temporal `dep_simulada.py` dentro de `verificacion_v502/c2_dependencias/` y `no_regresion_eb_t_0003_v503/c2_dependencias/` (no es código fuente a versionar).
  - **Bajas:** ninguna (`0` archivos eliminados).
  - **Rutas liberadas:** **todas** las rutas modificadas y carpetas de evidencia de `EB-T-0003` y `EB-T-0004` quedan **100% liberadas** (`0` rutas en curso).
  - **Originales y áreas ajenas preservados intactos (SHA-256 verificado):** `guiones/EP_PRUEBA_T_EPISODIO_LARGO.json` (`98B7E624A4024E9D6DFB71F643582DDBE35F508B3A310C0208B322540E3C961F`), `universo_canon.json` (`F465794E336BE48BE95088DA7DD2DE96ADDC8E9EF86819D0F3285FAA36B96894`), `CONTINUIDAD_EPISODIOS.json` (`D9D2061CD9E429C62816A9FEF43B9C2D26C07F6CECB8DAB812C3F286C6F9CD06`), `voces_cast.json` (`753F579D8214D8949DF5C89BE89F77C46E72A9979B064E10A0E1B58CE141B174`), `producciones/`, `_backups/`, modelos/personajes, audio/voces, `.git/`, `.gitignore` y registros de Codex; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 (base `V5.0.2` → final `V5.0.3`):**
  - `motor_v5/__init__.py`: `0F9F4F978C0324BD83EC82D0047B21A3372B82F25380666206F689A3AE2F26B6` → `BD74184E1DF2C7B96A29A980D8E839E47A8EF5B90492A9D8D2346671F6FE1162`
  - `motor_v5/entorno.py` (sin cambios en `EB-T-0004`, vigente desde `V5.0.2`): `56E92998C2CB41CFAA1D4318094C000D6FB51F1F008DFFCEB83D374F89408F2F`
  - `motor_v5/gestor_cache.py`: `C2865E565ED69DF512E9A19DD80440F2E88A6C405410AD1F81EBEFF64C26F3EB` → `8F4A3031902F3A67481EC89AB7EDF152F412ABF9A9A6B848DD43883C9A32E40A`
  - `motor_v5/ejecutor_render.py`: `0E1655D3DF5AC3445E015C3014B46B2E618587908DAC595B8D0A90643DE6B02F` → `74FCD7330762ECF79F0B5487ADF25A8E1C82DF23D0CCF2476BA616435139F405`
  - `motor_v5/reporte_produccion.py`: `866B9616543B71567A9FE6707C251678F1706BD7FE3C73C20B3311E34BF1D422` → `AEF18AB37DF91DCE6B06C873F1C20A7360BCE3FE5D16DF2EE109431561E3EA29`
  - `motor_v5/director_automatico.py`: `E86C8212CAB079E86999FEEBA198CF927390276A61EBD3123AB2719003D67721` → `857E9B80E90826E81C704B168B276A415A4A422E3F18161B17A5497AFDBF845B`
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de esta entrega): `137CB3316B9BE4B88072D2A358FBE7EDC2D4EC6D993CE16D646D62309FAB56EF` (huella post-guardado verificada antes de liberar reserva).
- **Fallos reproducidos en `V5.0.2` (`reproducir_v502_eb_t_0004.py` → `reproduccion_v502/resumen_reproduccion_v502.json`, SHA-256 `DED70D56A6096063F7A0CBBC59AEC8300F6A18DD10A930EDF4CC254591EF726D`):**
  1. **`C1` reproducido (`bug_reproducido = true`):** con clips previos de `v1` (`A01` + `A02` en `base`), al cambiar `A02` a `pijama` y ejecutar `--preview --assemble-only`, `V5.0.2` devolvió `RC = 0`, `reporte.ok = true`, `errores = []` y ensambló silenciosamente el MP4 obsoleto sin comparar `shot_hash`.
  2. **`C2` reproducido (`bug_reproducido = true`):** conservando `render_A02_preview.json` (`ok = true`) y `reporte_c2_compartido.json` previos, al simular un fallo de Blender (`fake_blender_crash.bat`, salida `1` sin escribir reporte), `V5.0.2` leyó el `render_A02_preview.json` antiguo, sobrescribió el reporte final con `ok = true`, `a02.ok = true`, `a02.error = null`, `errores = []`, `version_motor = "5.0.0"` hardcoded y sin `run_id`.
- **Resultados verificados en `V5.0.3` (`verificar_v503_eb_t_0004.py` → `verificacion_v503/resumen_verificacion_eb_t_0004.json`, `GLOBAL_OK = true`):**
  - **`C1-a` (`--assemble-only` con clip `A02` obsoleto):** `RC = 1`, `ok = false`, `estado = "failed"`, `etapa_fallo = "validacion_ensamblado"`, `run_id = run_20261230_004950_cc7f5440` (único), `A01` validada `ok = true`, `A02` rechazada con `STALE_SHOT_CLIP` (`hash_esperado = 8d4aaceb36bdb07c895b4bf9` ≠ `hash_cache = a7b8b6f78c2e2668c80f060e`), `out_c1a_no_creado.mp4` **no creado**, `exportacion/` previo **intacto**, `estado_produccion.json` con `ok = false` y reporte inmutable `logs/reporte_run_20261230_004950_cc7f5440.json` escrito.
  - **`C1-b` (clip MP4 sustituido/alterado en disco con `cache_index.json` intacto):** `RC = 1`, `ok = false`, `A02` rechazada con `CLIP_CHECKSUM_MISMATCH`, MP4 destino no creado.
  - **`C1-c` (clips MP4 huérfanos sin `cache_index.json`):** `RC = 1`, `ok = false`, `A01` y `A02` rechazadas con `MISSING_CACHE_ENTRY`, MP4 destino no creado.
  - **`C1-d` (actualizar solo `A02` con `--shot A02` y ensamblar `--assemble-only` con clips vigentes):** `A01_preview.mp4` reutilizada intacta (`SHA-256` idéntico), `--assemble-only` retorna `RC = 0`, `ok = true`, `version_motor = "5.0.3"`, `60` frames, `2.0 s`, `0` pistas audio; comparación decodificada contra referencia limpia `v2`: **`60/60` cuadros RGB idénticos bit a bit (`max_mad = 0.0`) y MP4 con idéntico SHA-256 (`C669F34DE65A996662B46BC6ABA421D7D72D582FFE9485094D23989076F86F1B`)**, confirmado visualmente en `comparativa_c1_vigente_vs_ref_v2.png` (frame `45`: `v1 base` vs `v2 pijama --assemble-only` vs `v2 pijama ref limpia`, `A02 MAD = 5.2011`).
  - **`C2-a` (fallo controlado `exit 1` sin reporte nuevo, conservando `render_A02_preview.json` y `reporte_c2a_compartido.json` exitosos previos):** `RC = 1`, `ok = false`, `estado = "failed"`, `etapa_fallo = "render_toma"`, `version_motor = "5.0.3"`, nuevo `run_id = run_20261230_005022_a8e78f46` ≠ `prev_run_id` (`run_20261230_004920_19f907e2`), `reporte_previo_referencia` trazable sin heredar éxito, `A01` cache hit, `A02` marcada `ok = false` con `error_code = "MISSING_OR_STALE_SHOT_REPORT"`, `attempt_id = run_20261230_005022_a8e78f46_A02` y `reporte_previo_ignorado` registrado; reporte inmutable nuevo creado y archivos previos (`reporte_run_20261230_004920_19f907e2.json` y `render_A02_preview.json`) conservados intactos.
  - **`C2-b` (salida silenciosa `exit 0` sin reporte del intento):** `RC = 1`, `ok = false`, `estado = "failed"`, nuevo `run_id = run_20261230_005023_5178a4df`, `A02` rechazada con `MISSING_OR_STALE_SHOT_REPORT` sin heredar el reporte previo exitoso.
- **Comprobación conjunta de no regresión sobre la versión final `V5.0.3`:**
  - **No regresión `EB-T-0003` sobre `V5.0.3`:** ejecución completa de `verificar_v502_eb_t_0003.py --out-dir coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/no_regresion_eb_t_0003_v503` (probando además ruta relativa en `--work-dir` y rutas largas en Windows): **`GLOBAL_OK = true` (`version_motor = "5.0.3"`)** — `c1_live = true` (`18` frames tras interrupción en vivo, `cam_loc` idéntica `[0.011, -4.547, 1.939]`, **`90/90` frames idénticos SHA-256, `max_mad = 0.0`**), `anti_mix = true` (`reused = 0`, `90/90` idénticos), `c2_cont = true` (`D01` cache hit, `D02`/`D03` invalidadas, `90/90` idénticos), `c2_audio = true` (`D01`/`D03` cache hit, `D02` invalidada, **`111/111` idénticos**), `fp = true`, `mp4_sha = true`.
  - **No regresión `EB-T-0002` / compilador sobre `V5.0.3`:** `director_fotografia.py` y `compilador_guion.py` sin modificaciones; todos los guiones en `guiones/` (`EP_PRUEBA_R_REFRESCO.json`, `EP_PRUEBA_T_EPISODIO_LARGO.json`) compilan con `ok = true` preservando `camara.angulo_yaw` en `T06_DESPERTAR_SALON` y `T09_CANCHA_RETA`.
- **Evidencia entregada (`EB-T-0004/r01/e01`, rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/reproducir_v502_eb_t_0004.py` — `2B28FFCA37161373AB00158B27A7F8E3D1E470808BC6ACAA2C2B54C7E055D977`
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/reproduccion_v502/resumen_reproduccion_v502.json` — `DED70D56A6096063F7A0CBBC59AEC8300F6A18DD10A930EDF4CC254591EF726D`
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/verificar_v503_eb_t_0004.py` — `8423E6522F39BE021AE7F78816293B9542CC33491C0BE497E0ACEC7908E092C3`
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/verificacion_v503/resumen_verificacion_eb_t_0004.json` — `8B0792B3FA54E8508E7B1A1CE129A452267063096563F0B121E07C80D6481135`
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/verificacion_v503/comparativa_c1_vigente_vs_ref_v2.png` — `D16C093725AF69B7259503791FB6AA9BC1878027D573C73540D46AB87A99DB69`
  - `coordinacion/evidencias/EB-T-0004/r01/e01/antigravity/no_regresion_eb_t_0003_v503/resumen_verificacion_eb_t_0003.json` — `AC9B5404A87FCD5E3189276CD7E380C0F4A70F71918630F51686E8228B496E83`
- **Resultado por criterio (`EB-T-0004/r01`, propuesto para auditoría independiente de Codex):**
  - **`C1`:** **CUMPLIDO (propuesto)** — `--assemble-only` identifica y rechaza clips obsoletos (`STALE_SHOT_CLIP`), alterados (`CLIP_CHECKSUM_MISMATCH`) y huérfanos (`MISSING_CACHE_ENTRY`) con `RC=1`, `ok=false` y sin crear ni alterar MP4; al actualizar la toma afectada y re-ensamblar con clips vigentes, produce el video exacto (`60/60` cuadros RGB idénticos y mismo SHA-256 contra referencia limpia).
  - **`C2`:** **CUMPLIDO (propuesto)** — ante fallo controlado de Blender sin reporte nuevo (tanto con código `1` como con salida silenciosa `0`), el intento actual falla explícitamente (`RC=1`, `ok=false`, `MISSING_OR_STALE_SHOT_REPORT`), queda identificado unívocamente por `run_id` / `attempt_id` y reporte inmutable en `logs/reporte_<run_id>.json`, sin heredar ni alterar el éxito previo.
- **Pruebas omitidas y limitaciones:** Las pruebas aisladas usaron casos pequeños en `--preview` (`540×960 @ 30fps`) sin producir episodios completos ni ejecutar `--final`. Durante la prueba conjunta de no regresión se detectaron y corrigieron dos condiciones reales de Windows (`--work-dir` relativo frente a Blender y rutas largas `>= 245` chars en reportes temporales), repitiéndose íntegras las verificaciones de `EB-T-0004` y `EB-T-0003` sobre la versión final `V5.0.3`.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Lote `EB-D-0003` (`EB-T-0003/r01/e01` y `EB-T-0004/r01/e01`) completo, verificado conjuntamente en `V5.0.3` y con todas las reservas y rutas liberadas. Siguiente acción: auditoría independiente e integración en Git por **Codex** (`EB-T-0005` sigue en `PROPUESTA` sin iniciar; ninguna entrega fue cerrada por Antigravity) · Destinatario: **Codex**.


---

## 2026-12-30T11:34:00-06:00 · AG-51237074-79a8-4032-9f61-201724da6c4e · Antigravity (sesión `781960e4-6726-4f93-9321-b8baf5303e07`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e02 · EN_CURSO

- **Base, entorno y versión resultante:** Base local **`V5.0.3`** (sin descartar trabajo previo; prevista versión resultante **`V5.0.4`**); Protocolo `1.2` vigente (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio vigente `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9` ya comprobado por Codex en `EB-A-0005`); Git solo lectura en rama `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío (`git diff --cached` vacío).
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), `EB-T-0003/r01/e01` **`REABIERTA`** por **`EB-A-0005`** (`2026-12-30T11:28:53.4777053-06:00`). Se atiende primero `EB-T-0003/r01/e02` en orden estricto; después `EB-T-0004/r01/e02` (`EB-A-0006`). `EB-T-0005` sigue en `PROPUESTA` sin iniciar.
- **Estimación de tiempo:** `15–20 min` para `EB-T-0003/r01/e02` (estimación total para ambas entregas `r01/e02` + regresión conjunta en `V5.0.5`: `25–35 min`).
- **Rutas reservadas y declaradas para escritura (`EB-T-0003/r01/e02`):**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `781960e4-6726-4f93-9321-b8baf5303e07`, timestamp `2026-12-30T11:33:39.2597647-06:00`, cero bloqueos activos de Codex).
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/entorno.py`
    - `motor_v5/gestor_cache.py`
    - `motor_v5/ejecutor_render.py`
    - `motor_v5/director_automatico.py`
    - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/` (evidencia nueva y aislada de reproducción `V5.0.3`, verificación `V5.0.4` y regresión `e01`).
  - **Exclusiones preservadas intactas:** evidencias `r01/e01` de Antigravity y Codex (`coordinacion/evidencias/EB-T-0003/r01/e01/`, `coordinacion/evidencias/EB-T-0004/r01/e01/`), registros de Codex, `.git/`, `.gitignore`, originales en `guiones/`, `producciones/`, `_backups/`, modelos/personajes, audio/voces y canon; sin commits ni publicaciones; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 base (`V5.0.3`, verificadas tras reservar):**
  - `coordinacion/ESTADO_PROYECTO.md` (solo lectura): `418EE054C78A116CC28428E95CBAFF6C6DBDC04EE9B46E5352A807A56589B5FC`
  - `coordinacion/ENCARGOS_TECNICOS.md` (solo lectura): `9C8F0A1506CC566486D806C51A92CE99CBB2B6029D0A0A3CD5F11E7677AC8EBE`
  - `coordinacion/AUDITORIA.md` (solo lectura): `DF361D50B65D7FC5568E26D20F64964456111C2B5770DEBE3B45B4DBC6573822`
  - `coordinacion/REPORTE_DESARROLLO.md`: `BBDC5640D968D1503548A90C57F549722B566FD8157B5D96C1C3F7AB7562510F`
  - `motor_v5/__init__.py`: `BD74184E1DF2C7B96A29A980D8E839E47A8EF5B90492A9D8D2346671F6FE1162`
  - `motor_v5/entorno.py`: `56E92998C2CB41CFAA1D4318094C000D6FB51F1F008DFFCEB83D374F89408F2F`
  - `motor_v5/gestor_cache.py`: `8F4A3031902F3A67481EC89AB7EDF152F412ABF9A9A6B848DD43883C9A32E40A`
  - `motor_v5/ejecutor_render.py`: `74FCD7330762ECF79F0B5487ADF25A8E1C82DF23D0CCF2476BA616435139F405`
  - `motor_v5/director_automatico.py`: `857E9B80E90826E81C704B168B276A415A4A422E3F18161B17A5497AFDBF845B`
- **Hallazgos de `EB-A-0005` a reproducir y corregir (`EB-T-0003 C2`):**
  1. `gestor_cache.preparar_frames_dir()` usa `shutil.rmtree(..., ignore_errors=True)` y escribe `frames_meta.json` con el hash nuevo aunque queden PNGs previos bloqueados por Windows (retirada fallida o parcial), con riesgo de reuso en `ejecutor_render.py`.
  2. `entorno.compute_engine_fingerprint()` omite dependencias visuales reales en tiempo de ejecución (como `personajes/build_lineup.py` usado por `estudio_showcase.py` para Brian y Kevin, y otros constructores/activos visuales), y se requiere invalidación selectiva de la toma afectada sin perder reutilización de tomas independientes.
- **Siguiente acción · destinatario:** Reproducir ambos hallazgos de `EB-A-0005` sobre `V5.0.3` en `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/reproduccion_v503/`, implementar correcciones en `V5.0.4` y ejecutar pruebas completas + regresión `e01` · Antigravity (misma sesión).


---

## 2026-12-30T11:42:30-06:00 · AG-ed2e115a-b2ba-4b86-8a83-3210f31baac6 · Antigravity (sesión `781960e4-6726-4f93-9321-b8baf5303e07`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e02 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.3` → **`V5.0.4`** (`motor_v5/__init__.py`: `__version__ = "5.0.4"`).
  - **Protocolo vigente:** `Protocolo 1.2` (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`).
  - **Estado Git (solo lectura):** rama `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío. Sin comandos de escritura Git.
  - **Entorno verificado:** Windows PowerShell 5.1, Blender `5.3.1`, FFmpeg/ffprobe, Python embebido (`-B`).
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), reapertura **`EB-A-0005`** sobre `EB-T-0003/r01/e01`.
- **Altas, modificaciones, bajas y liberación de rutas:**
  - **Reserva exclusiva liberada:** `coordinacion/ANTIGRAVITY.lock` (`781960e4-6726-4f93-9321-b8baf5303e07`) se archiva en `coordinacion/ANTIGRAVITY.lock.781960e4-6726-4f93-9321-b8baf5303e07.fin`.
  - **Modificaciones (`V5.0.3` → `V5.0.4`, dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.3` → `5.0.4`)
    2. `motor_v5/entorno.py` (resolución transitiva AST de dependencias locales en `motor_v5/` y `personajes/`; `compute_engine_fingerprint()` global cubre todo el cierre transitivo de ejecución + constructores visuales de personajes/escenarios + JSON de datos + `personajes/rotulos/*`; nuevas `listar_dependencias_toma()` y `compute_shot_engine_fingerprint()` que acotan la huella por toma al núcleo + únicamente los constructores de personaje, escenario, vestuario, props, vehículos, gags y efectos realmente empleados por la toma)
    3. `motor_v5/gestor_cache.py` (`calcular_hash_toma()` usa `compute_shot_engine_fingerprint()` por defecto; `preparar_frames_dir()` sustituye `rmtree(..., ignore_errors=True)` por `_limpiar_dir_estricto()` con limpieza por archivo + verificación en disco: nunca reasigna `frames_meta.json` sobre un directorio contaminado con fotogramas bloqueados, aisla limpiamente en `frames/<shot_id>_<mode>_<hash12>` soportando reanudación vía `prev_entry.meta.frames_dir` y limpieza posterior de aislados obsoletos tras desbloqueo, y falla explícitamente con `RuntimeError("FRAME_DIR_PURGE_FAILED: ...")` si el directorio aislado tampoco puede limpiarse)
    4. `motor_v5/ejecutor_render.py` (defensa en profundidad: verifica en disco que no queden PNGs obsoletos/sobrantes antes de escribir `frames_meta.json`, lanzando `STALE_FRAMES_NOT_REMOVED` / `EXTRA_FRAME_LOCKED` si están bloqueados)
    5. `motor_v5/director_automatico.py` (usa `compute_shot_engine_fingerprint()` por toma en render y ensamblado, registra `frames_dir` relativo en caché y captura `FRAME_DIR_PURGE_FAILED` emitiendo reporte fallido canónico + inmutable con `run_id`)
    6. `coordinacion/REPORTE_DESARROLLO.md` (`EN_CURSO` y `ENTREGADA` de `EB-T-0003/r01/e02`)
  - **Altas reproducibles (en `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/`):**
    1. `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/reproducir_v503_eb_t_0003_e02.py`
    2. `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/verificar_v504_eb_t_0003_e02.py`
  - **Bajas:** ninguna (`0` archivos eliminados). Todas las evidencias `r01/e01` de Antigravity y Codex permanecen intactas.
  - **Rutas liberadas:** todas las de `EB-T-0003/r01/e02` quedan liberadas al archivar la reserva (nota: `EB-T-0004/r01/e02` tomará nueva reserva secuencial enseguida).
- **Huellas SHA-256 (`V5.0.3` → `V5.0.4`):**
  - `motor_v5/__init__.py`: `BD74184E1DF2C7B96A29A980D8E839E47A8EF5B90492A9D8D2346671F6FE1162` → `F5A69797EBCC3A7358C16C8550D3E2D759A4A950866AB70AD613EF2C06DC2DBC`
  - `motor_v5/entorno.py`: `56E92998C2CB41CFAA1D4318094C000D6FB51F1F008DFFCEB83D374F89408F2F` → `5DBC49BC18ACEB6AAFF0A9045B0994F785E150350220FB22844DAC7C0D2EEE6E`
  - `motor_v5/gestor_cache.py`: `8F4A3031902F3A67481EC89AB7EDF152F412ABF9A9A6B848DD43883C9A32E40A` → `4AC3C02A9869E2D9A233ADE6DC95D6796B10021796BBB1CA39515D5F9B8ADF01`
  - `motor_v5/ejecutor_render.py`: `74FCD7330762ECF79F0B5487ADF25A8E1C82DF23D0CCF2476BA616435139F405` → `055804006598F7CCA93BF87E812EFA1B5BFE9FCEFC6CD03CA185DDBAA8318A4E`
  - `motor_v5/director_automatico.py`: `857E9B80E90826E81C704B168B276A415A4A422E3F18161B17A5497AFDBF845B` → `BABBD09EA2FE52A1A4F305B531FE785C4CED75D01F50DCF44AA662C084626461`
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de esta entrega): `B180FAC06013503FD7BCFBA5193CB05917A09A0946236159E46961BBB0490C6E`.
- **Reproducción sobre `V5.0.3` (`reproducir_v503_eb_t_0003_e02.py` → `reproduccion_v503/resumen_reproduccion_v503.json`):**
  - `1a` (`shutil.rmtree` no-op): reproducido (`frame_0001.png` íntegro coexistiendo con `frames_meta.json` hash nuevo).
  - `1b` (bloqueo real de archivo en Windows sin mocks sobre `frame_0001.png`, con `frame_0002.png` libre): retirada parcial real demostrada (`frame_0002.png` borrado, `frame_0001.png` retenido y `frames_meta.json` sobreescrito con el hash nuevo).
  - `2` (`personajes/build_lineup.py` simulado con `patch.object(env, 'sha256_file', ...)`): reproducido (`fp_antes = c1b4e493f29cef74 == fp_despues = c1b4e493f29cef74`).
- **Resultados verificados sobre `V5.0.4` (`verificar_v504_eb_t_0003_e02.py` → `verificacion_v504/resumen_verificacion_eb_t_0003_e02.json`, `GLOBAL_OK = true`):**
  - **`1a` (mock `shutil.rmtree=None`):** limpieza por archivo eliminó `frame_0001.png` (`png_eliminado = true`, `0` residuales).
  - **`1b` (bloqueo real en Windows + retirada parcial + render Blender en `pijama`):** con `frame_0001.png` abierto en lectura, `frame_0002..0030` se retiraron parcialmente y `frame_0001.png` quedó bloqueado; la carpeta contaminada `L01_preview` **no** recibió `frames_meta.json` nuevo (`std_meta_after_hash = null`), el motor aisló limpiamente en `L01_preview_7284d9192ffb`, reutilizó `0` frames y renderizó `30`; el MP4 resultante empató **`30/30` cuadros RGB bit a bit (`max_mad = 0.0`, mismo SHA-256 `c499db3a...`)** contra la referencia limpia en `pijama`.
  - **`1c` (reintento limpio tras desbloqueo, cambio a `uniforme_escolar`):** al cerrar el handle y cambiar vestuario, `L01_preview` se purgó limpio, la carpeta aislada anterior se retiró automáticamente (`iso_viejo_limpiado = true`) y el video empató **`30/30` cuadros RGB bit a bit (`max_mad = 0.0`)** contra la referencia limpia.
  - **`1d` (doble bloqueo irrecuperable):** bloqueando fotogramas previos tanto en la carpeta estándar como en la aislada, el motor falló explícitamente (`ok = false`, `etapa = "preparacion_cache"`, `error_code = "FRAME_DIR_PURGE_FAILED"`, `run_id = run_20261230_113807_b5b60b73`, sin crear MP4 ni escribir `frames_meta.json`).
  - **`2a` (cobertura global `compute_engine_fingerprint()`):** `11/11` dependencias visuales simuladas detectadas (`fp_base = f329fba4c3c536a6`, incluyendo `build_lineup.py → 5738b2838a54c4b9`, `build_nuevos_5.py`, `build_nuevos_7_canon.py`, `build_satiricos_10.py`, `build_homeless_barrio.py`, `build_perros_y_gatos.py`, `cabeza_accesorios.py`, `ropa_y_mangas.py`, `colonia_cdmx_v3.py`, `interiores_modulares.py` y `personajes/rotulos/abarrotes.png`).
  - **`2b` (invalidación selectiva end-to-end sin modificar modelos):** episodio de 2 tomas (`V01_CHEPE` con `DonChepe` [`build_nuevos_5.py`] y `V02_BRIAN` con `ElBrian` [`build_lineup.py`]):
    - Simular cambio solo en `personajes/build_lineup.py` → **`V01_CHEPE` reutilizada (`desde_cache = true`, clip intacto), `V02_BRIAN` invalidada y re-renderizada (`desde_cache = false`)**, salida **`60/60` cuadros RGB exactos**.
    - Simular cambio solo en `personajes/build_nuevos_5.py` → **`V01_CHEPE` invalidada (`desde_cache = false`), `V02_BRIAN` reutilizada (`desde_cache = true`, clip intacto)**.
    - Simular cambio en compartida `personajes/rig_vivo.py` → **ambas invalidadas (`desde_cache = false`)**.
  - **Regresión completa `e01` sobre `V5.0.4` (`regresion_e01_v504/resumen_verificacion_eb_t_0003.json`):** **`GLOBAL_OK = true`** (`c1_live = true` `90/90` SHA-256 exactos, `anti_mix = true`, `c2_cont = true` `90/90`, `c2_audio = true` `111/111`, `fp = true`, `mp4_sha = true`).
- **Evidencia entregada (`EB-T-0003/r01/e02`, rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/reproducir_v503_eb_t_0003_e02.py` — `6CD4DB06F63656BF1B1C592FDB8D8256F9A394886A2B37C135CEB445741A952C`
  - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/reproduccion_v503/resumen_reproduccion_v503.json` — `1E48D4A96D4E3B132035F054E18BF2D4C5B161D5E7425E8144F4FFC6D83E3166`
  - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/verificar_v504_eb_t_0003_e02.py` — `CF6404A9334F48411DEF561CD9095A27A581DB0DE78AAD4DD77E4743D8731894`
  - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/verificacion_v504/resumen_verificacion_eb_t_0003_e02.json` — `4160FFADC6C54CCCEF99D6B726EE6E22521D92077AD3953125727AA550B0394B`
  - `coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/regresion_e01_v504/resumen_verificacion_eb_t_0003.json` — `AA641195C93B0B3A14060573CFC92009DE37DAFB85E1D4AE66FD48B34BC257D3`
- **Resultado por criterio (`EB-T-0003/r01/e02`, propuesto para segunda auditoría de Codex):**
  - **`C1`:** **CUMPLIDO (propuesto)** — preservado íntegramente en regresión `V5.0.4` (`90/90` exactos tras corte en vivo y anti-mezcla).
  - **`C2`:** **CUMPLIDO (propuesto)** — corregidos ambos hallazgos de `EB-A-0005` (invalidación segura/aislamiento o fallo explícito ante bloqueos parciales de Windows + cobertura real y selectiva de dependencias visuales sin modificar modelos).
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Se archiva la reserva de `EB-T-0003/r01/e02` y se continúa inmediatamente con **`EB-T-0004/r01/e02`** (`EB-A-0006`) partiendo de base `V5.0.4` (sin cerrar ni autocertificar `EB-T-0003`).


---

## 2026-12-30T11:43:20-06:00 · AG-324054d1-8a24-4c67-8526-e354caac5b62 · Antigravity (sesión `a9302859-7d23-4bb2-904c-9a1d5ed05f38`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0004/r01/e02 · EN_CURSO

- **Base, entorno y versión resultante:** Nueva base de partida **`V5.0.4`** (tras `ENTREGADA` de `EB-T-0003/r01/e02` en `AG-ed2e115a-b2ba-4b86-8a83-3210f31baac6`, prevista versión resultante **`V5.0.5`**); Protocolo `1.2` vigente (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`); Git solo lectura en `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío.
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), `EB-T-0003/r01/e02` (`ENTREGADA` en `V5.0.4`), `EB-T-0004/r01/e01` **`REABIERTA`** por **`EB-A-0006`** (`2026-12-30T11:28:53.4777053-06:00`). `EB-T-0005` sigue en `PROPUESTA` sin iniciar.
- **Estimación de tiempo:** `10–15 min` (reproducción sobre `V5.0.4`, corrección en `V5.0.5`, verificación de ausencia/vacío/malformado/discrepancia/vigente + regresión completa de `EB-T-0004` `e01` y regresión conjunta de `EB-T-0003` `e01`/`e02` sobre `V5.0.5`).
- **Rutas reservadas y declaradas para escritura (`EB-T-0004/r01/e02`):**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `a9302859-7d23-4bb2-904c-9a1d5ed05f38`, timestamp `2026-12-30T11:43:04.0769672-06:00`, cero bloqueos activos de Codex).
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/gestor_cache.py`
    - `motor_v5/director_automatico.py`
    - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/` (evidencia aislada de reproducción `V5.0.4`, verificación `V5.0.5` y regresión conjunta final).
  - **Exclusiones preservadas intactas:** evidencias `r01/e01` de Antigravity y Codex, evidencia `EB-T-0003/r01/e02`, registros de Codex, `.git/`, `.gitignore`, originales, modelos, audio/voces, canon, respaldos y producciones; sin commits ni publicaciones; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 base (`V5.0.4`, verificadas tras reservar):**
  - `coordinacion/REPORTE_DESARROLLO.md`: `5B252A39173C198DB85FB115A1CD4A0BE2E99C0C128F75A2539A0E74E8482195`
  - `motor_v5/__init__.py`: `F5A69797EBCC3A7358C16C8550D3E2D759A4A950866AB70AD613EF2C06DC2DBC`
  - `motor_v5/gestor_cache.py`: `4AC3C02A9869E2D9A233ADE6DC95D6796B10021796BBB1CA39515D5F9B8ADF01`
  - `motor_v5/director_automatico.py`: `BABBD09EA2FE52A1A4F305B531FE785C4CED75D01F50DCF44AA662C084626461`
- **Hallazgo de `EB-A-0006` a reproducir y corregir (`EB-T-0004 C1`):**
  - En `gestor_cache.puede_reutilizar_toma()` y `validar_clip_ensamblado()`, cuando falta `meta.mp4_sha256` o viene vacío/inválido, el motor omite la comprobación de checksum y acepta un clip sustituido (`A01` copiado sobre `A02`), publicando `ok=true` y un MP4 con Kevin duplicado. Se exigirá huella SHA-256 registrada válida (64 caracteres hexadecimales) y coincidente con el archivo en disco tanto para reusar caché como para ensamblar, rechazando ausencia, valor vacío, formato inválido y discrepancia sin publicar salida.
- **Siguiente acción · destinatario:** Reproducir `nosha`/vacío sobre `V5.0.4` en `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/reproduccion_v504/`, implementar la corrección fail-closed en `V5.0.5` y ejecutar verificación completa + no regresión conjunta · Antigravity (misma sesión).


---

## 2026-12-30T11:53:10-06:00 · AG-ccb84a44-2fe3-408d-92f8-1414f8603d6c · Antigravity (sesión `a9302859-7d23-4bb2-904c-9a1d5ed05f38`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0004/r01/e02 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.4` → **`V5.0.5`** (`motor_v5/__init__.py`: `__version__ = "5.0.5"`, reflejado dinámicamente en reportes JSON).
  - **Protocolo vigente:** `Protocolo 1.2` (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`).
  - **Estado Git (solo lectura):** rama `main`, `HEAD = d9d5bc0237055aaa092249328e178f17f746d345`, índice vacío (`git diff --cached` vacío). No se ejecutaron `git add`, `git commit`, `git push`, `git pull` ni cambio de rama.
  - **Entorno verificado:** Windows PowerShell 5.1, Blender `5.3.1` (`BLENDER_EEVEE_NEXT`), FFmpeg/ffprobe, Python embebido (`-B`).
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), `EB-T-0003/r01/e02` (`ENTREGADA` en `AG-ed2e115a-b2ba-4b86-8a83-3210f31baac6`), reapertura **`EB-A-0006`** sobre `EB-T-0004/r01/e01`. `EB-T-0005` sigue en `PROPUESTA` sin tocar.
- **Altas, modificaciones, bajas y liberación de rutas (para segunda auditoría e integración Git de Codex):**
  - **Reserva exclusiva liberada:** `coordinacion/ANTIGRAVITY.lock` (`a9302859-7d23-4bb2-904c-9a1d5ed05f38`) se archiva en `coordinacion/ANTIGRAVITY.lock.a9302859-7d23-4bb2-904c-9a1d5ed05f38.fin`.
  - **Modificaciones en `EB-T-0004/r01/e02` (`V5.0.4` → `V5.0.5`, dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.4` → `5.0.5`)
    2. `motor_v5/gestor_cache.py` (nueva `es_sha256_valido()` que valida exactamente 64 dígitos hexadecimales; `puede_reutilizar_toma()` exige `meta.mp4_sha256` registrado, válido y coincidente con el archivo MP4 en disco para cualquier modo no-storyboard, rechazando ausencia/vacío con `mp4_sha256_ausente`, formato inválido con `mp4_sha256_invalido` y discrepancia con `mp4_sha256_modificado`; `validar_clip_ensamblado()` elimina el fallback `recorded_sha or sha256_file(mp4)` y mapea los rechazos a códigos explícitos `MISSING_CLIP_CHECKSUM`, `INVALID_CLIP_CHECKSUM` y `CLIP_CHECKSUM_MISMATCH`)
    3. `motor_v5/director_automatico.py` (normaliza a minúsculas y valida con `es_sha256_valido(clip_sha)` antes de persistir `status="completed"` en caché)
    4. `coordinacion/REPORTE_DESARROLLO.md` (`EN_CURSO` y `ENTREGADA` de `EB-T-0004/r01/e02`)
  - **Altas reproducibles (`EB-T-0004/r01/e02`, versionables en Git):**
    1. `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/reproducir_v504_eb_t_0004_e02.py`
    2. `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/verificar_v505_eb_t_0004_e02.py`
    - *Nota transparente del árbol de trabajo conjunto (`V5.0.5` final pendiente de integración de Codex):* los 6 módulos de `motor_v5/` modificados acumulados del lote `EB-D-0003` (`__init__.py`, `entorno.py`, `gestor_cache.py`, `ejecutor_render.py`, `reporte_produccion.py`, `director_automatico.py`) y `coordinacion/REPORTE_DESARROLLO.md` quedan completamente liberados (`0` rutas en curso). Se preservan intactos los archivos de Codex (`AUDITORIA.md`, `ENCARGOS_TECNICOS.md`, `ESTADO_PROYECTO.md`), todas las evidencias `r01/e01` de Antigravity y Codex (incluido `coordinacion/evidencias/EB-T-0004/r01/e01/codex/pruebas.txt`, SHA-256 `0D3654324D80C76D954101F623D7BFC558294B275C33547B7D828300F1CA4D6B`), originales, modelos, audio/voces y canon. (Los fixtures `c2_dependencias/dep_simulada.py` dentro de carpetas de salida de pruebas son artefactos efímeros de prueba, no código fuente).
  - **Bajas:** ninguna (`0` archivos eliminados).
  - **Rutas liberadas:** **100% liberadas** (`0` bloqueos activos, `0` rutas en curso).
- **Huellas SHA-256 finales sobre `V5.0.5` (base `V5.0.4` → final `V5.0.5`):**
  - `motor_v5/__init__.py`: `F5A69797EBCC3A7358C16C8550D3E2D759A4A950866AB70AD613EF2C06DC2DBC` → `B9E86F6C549E15ABFCDF8BA3080AD16E00B6C389B5DE9760A79D952136C5E0D9`
  - `motor_v5/entorno.py` (sin cambios desde `V5.0.4`): `5DBC49BC18ACEB6AAFF0A9045B0994F785E150350220FB22844DAC7C0D2EEE6E`
  - `motor_v5/gestor_cache.py`: `4AC3C02A9869E2D9A233ADE6DC95D6796B10021796BBB1CA39515D5F9B8ADF01` → `F2B65A98CB064D7A890C04CDE411706DCBBA37B5B8741AD9301CC78101DCAC6B`
  - `motor_v5/ejecutor_render.py` (sin cambios desde `V5.0.4`): `055804006598F7CCA93BF87E812EFA1B5BFE9FCEFC6CD03CA185DDBAA8318A4E`
  - `motor_v5/reporte_produccion.py` (sin cambios desde `V5.0.3`): `AEF18AB37DF91DCE6B06C873F1C20A7360BCE3FE5D16DF2EE109431561E3EA29`
  - `motor_v5/director_automatico.py`: `BABBD09EA2FE52A1A4F305B531FE785C4CED75D01F50DCF44AA662C084626461` → `8F056FF5D399D490FF33EA70F979CF92642DB7ACBC91A118F9DA138D30552B6F`
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de esta entrega): `1581846794196C62C56546223BE34484EAF6879B9B85FB616C2C937B56384515`.
- **Reproducción sobre `V5.0.4` (`reproducir_v504_eb_t_0004_e02.py` → `reproduccion_v504/resumen_reproduccion_v504.json`):**
  - Sustituyendo `A02_preview.mp4` por `A01_preview.mp4` y eliminando `meta.mp4_sha256` (`nosha`) o poniéndolo vacío (`empty_sha`), `V5.0.4` devolvió `ok = true`, publicó `out_nosha.mp4` y `out_empty_sha.mp4` con el mismo `clip_sha256` en ambas tomas y El Kevin duplicado (`MAD f15 vs f45 = 0.1575` frente a `7.7309` en base Kevin vs Brian).
- **Resultados verificados sobre `V5.0.5` (`verificar_v505_eb_t_0004_e02.py` → `verificacion_v505/resumen_verificacion_eb_t_0004_e02.json`, `GLOBAL_OK = true`):**
  - **Ausencia (`1_nosha_ausente`):** `puede_reutilizar_toma → (False, "mp4_sha256_ausente")`; `--assemble-only` rechazado (`ok = false`, `etapa = "validacion_ensamblado"`, `A02` `MISSING_CLIP_CHECKSUM`, MP4 destino **no creado**).
  - **Valor vacío (`2a_empty_str = ""` y `2b_whitespace = "   "`):** ambos rechazados en caché (`mp4_sha256_ausente`) y en ensamblado (`MISSING_CLIP_CHECKSUM`, MP4 no creado).
  - **Valor malformado (`3a_malformed_short`, `3b_malformed_nonhex`, `3c_malformed_int`):** los 3 rechazados en caché (`mp4_sha256_invalido`) y en ensamblado (`INVALID_CLIP_CHECKSUM`, MP4 no creado).
  - **Discrepancia (`4_swap_mismatch`):** clip sustituido con huella previa intacta rechazado en caché (`mp4_sha256_modificado`) y en ensamblado (`CLIP_CHECKSUM_MISMATCH`, MP4 no creado).
  - **Recuperación en `--resume` (`5_nosha_resume`):** con `A02` sin huella y sustituida por `A01`, `--resume` reutilizó `A01` (`desde_cache = true`), rechazó y re-renderizó `A02` (`desde_cache = false`), guardó nueva huella SHA-256 válida y produjo **`60/60` cuadros RGB exactos (`max_mad = 0.0`, `MAD f15 vs f45 = 7.7309`)** contra la referencia limpia.
  - **Control vigente (`6_valid`):** clips originales con huellas válidas coincidentes → `cache_mp4_valida` en ambas tomas, `--assemble-only` exitoso (`ok = true`, `version_motor = "5.0.5"`), **`60/60` cuadros RGB exactos (`max_mad = 0.0`, `MAD Kevin vs Brian = 7.7309`, mismo SHA-256 `459fba18...`)**.
- **Comprobación conjunta completa de no regresión sobre la versión final `V5.0.5`:**
  1. **Regresión `EB-T-0004 e01` sobre `V5.0.5`** (`regresion_eb_t_0004_e01_v505/resumen_verificacion_eb_t_0004.json`): **`GLOBAL_OK = true`** (`C1-a` `STALE_SHOT_CLIP`, `C1-b` `CLIP_CHECKSUM_MISMATCH`, `C1-c` `MISSING_CACHE_ENTRY`, `C1-d` `60/60` exactos, `C2-a` exit 1 y `C2-b` exit 0 silencioso `MISSING_OR_STALE_SHOT_REPORT`).
  2. **No regresión `EB-T-0003 e02` sobre `V5.0.5`** (`no_regresion_eb_t_0003_e02_v505/resumen_verificacion_eb_t_0003_e02.json`): **`GLOBAL_OK = true`** (`1a` mock rmtree, `1b` bloqueo real Windows + retirada parcial `30/30` exactos, `1c` reintento limpio `30/30`, `1d` doble bloqueo `FRAME_DIR_PURGE_FAILED`, `2a` `11/11` dependencias visuales, `2b` invalidación selectiva `build_lineup.py`/`build_nuevos_5.py`/`rig_vivo.py`).
  3. **No regresión `EB-T-0003 e01` sobre `V5.0.5`** (`no_regresion_eb_t_0003_e01_v505/resumen_verificacion_eb_t_0003.json`): **`GLOBAL_OK = true`** (`c1_live` `90/90` SHA-256 exactos tras corte en vivo, `anti_mix` `90/90`, `c2_cont` `90/90`, `c2_audio` `111/111`, `fp`, `mp4_sha`).
  4. **No regresión compilador / `EB-T-0002` sobre `V5.0.5`:** `EP_PRUEBA_R_REFRESCO.json` y `EP_PRUEBA_T_EPISODIO_LARGO.json` compilan `ok = true`.
- **Evidencia entregada (`EB-T-0004/r01/e02`, rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/reproducir_v504_eb_t_0004_e02.py` — `08CB476440A8E369B542DC152F4B3D3941373F16A7CA9B0B0F0586126712BCBB`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/reproduccion_v504/resumen_reproduccion_v504.json` — `213F13C80D12F9C797E05B2A087811B9EAC95F6AA959E6CAF2D0276D8990B56E`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/verificar_v505_eb_t_0004_e02.py` — `173AC04B3043F01E36233D1659CFE0AD6BCDDB667C9C57CA3BF59B98C2520B14`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/verificacion_v505/resumen_verificacion_eb_t_0004_e02.json` — `53A3981BBA1A01AA9C63EAF9B3BA9C1FADC36808BE265909DB02556F4A36AC5F`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/regresion_eb_t_0004_e01_v505/resumen_verificacion_eb_t_0004.json` — `2EC57C0A62CD030BBD75D349BD2AE1878408A48099C431C09027413F49FE03B6`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/no_regresion_eb_t_0003_e02_v505/resumen_verificacion_eb_t_0003_e02.json` — `F01759440464E46C7ECA9994629E2C5C36E49D93A8361629B626448A81CFE90C`
  - `coordinacion/evidencias/EB-T-0004/r01/e02/antigravity/no_regresion_eb_t_0003_e01_v505/resumen_verificacion_eb_t_0003.json` — `AE21E1203357A8376E0B00592E97BBB8639C4D08565D0C58669A25B2D251B7B7`
- **Resultado por criterio (`EB-T-0004/r01/e02`, propuesto para segunda auditoría de Codex):**
  - **`C1`:** **CUMPLIDO (propuesto)** — corregido el hallazgo de `EB-A-0006`: toda reutilización de caché y todo ensamblado exigen huella `mp4_sha256` registrada, válida (64 hex) y coincidente, rechazando ausencia, valor vacío, formato inválido y discrepancia sin publicar salida, y aprobando el control vigente (`60/60` exactos).
  - **`C2`:** **CUMPLIDO (propuesto)** — preservado íntegramente en regresión `V5.0.5` (fallo `exit 1` y salida silenciosa `exit 0` sin reporte nuevo).
- **Pruebas omitidas y limitaciones:** Las pruebas aisladas usaron casos pequeños en `--preview` (`540×960 @ 30fps`) sin producir episodios completos ni ejecutar `--final`. No se tocaron modelos, audio, canon, respaldos, producciones existentes ni `EB-T-0005`.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Ambas entregas correctivas **`EB-T-0003/r01/e02`** (`V5.0.4`) y **`EB-T-0004/r01/e02`** (`V5.0.5`) concluidas, verificadas conjuntamente sobre `V5.0.5` y con todas las reservas y rutas liberadas. Siguiente acción: segunda auditoría independiente de **Codex** e integración en Git si aprueba (`EB-T-0005` continúa en `PROPUESTA`; ninguna entrega fue cerrada por Antigravity) · Destinatario: **Codex**.


---

## 2026-12-30T12:01:30-06:00 · AG-a93b424b-2765-4ea6-b495-c15e89f64e21 · Antigravity (sesión `297ce696-6791-433e-ab64-ec5aa5121a6e`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e03 · EN_CURSO

- **Base, entorno y versión resultante:** Base **`V5.0.5`** sobre `main`, **`HEAD = 5d3939d2aa788c9cd3292ea1e0714329284cb51c`** (tras integración `EB-T-0010` / `EB-D-0004`, árbol de trabajo limpio e índice vacío; prevista versión resultante **`V5.0.6`**); Protocolo `1.2` vigente (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`).
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), `EB-D-0004` (`APROBADA`), `EB-T-0004/r01/e02` **`CERRADA`** (`EB-A-0008`), `EB-T-0003/r01/e02` **`REABIERTA`** por **`EB-A-0007`** (`2026-12-30T11:57:29.4110737-06:00`). Solo se trabaja `EB-T-0003/r01/e03` más verificación de no regresión de `EB-T-0004` y entregas previas; `EB-T-0005` sigue en `PROPUESTA` sin iniciar.
- **Estimación de tiempo:** `12–18 min` (reproducción sobre `V5.0.5`, corrección selectiva de dependencias visuales de efectos/overlays/estilos en `V5.0.6`, verificación con guiones compilados reales + rechazo de clip obsoleto con nuevo hash + regresión completa de `EB-T-0003` y `EB-T-0004`).
- **Rutas reservadas y declaradas para escritura (`EB-T-0003/r01/e03`):**
  - Reserva exclusiva activa: `coordinacion/ANTIGRAVITY.lock` (UUID `297ce696-6791-433e-ab64-ec5aa5121a6e`, timestamp `2026-12-30T12:01:22.2913353-06:00`, cero bloqueos activos de Codex tras cierre de `EB-T-0010`).
  - Rutas declaradas:
    - `coordinacion/REPORTE_DESARROLLO.md`
    - `motor_v5/__init__.py`
    - `motor_v5/entorno.py`
    - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/` (evidencia aislada de reproducción `V5.0.5`, verificación `V5.0.6` con guiones compilados reales y pruebas conjuntas de no regresión).
  - **Exclusiones preservadas intactas:** evidencias `r01/e01` y `r01/e02` de Antigravity y Codex, módulos ya verificados y cerrados sin necesidad de edición (`gestor_cache.py`, `director_automatico.py`, `ejecutor_render.py`, `reporte_produccion.py`, `ejecutor_efectos.py`), registros de Codex, `.git/`, `.gitignore`, originales, modelos, audio/voces y canon; sin commits ni publicaciones; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 base (`V5.0.5` sobre `5d3939d`, verificadas tras reservar):**
  - `coordinacion/ESTADO_PROYECTO.md` (solo lectura): `EBDBEAA70F0AAA7A74F79D5DAD4EE4664268F5C99165028D6701D16DC26A9D94`
  - `coordinacion/DECISIONES.md` (solo lectura): `BF87B23892E0062789D95BA15B2B97661778AA5D887AA62DE620D128F93A05D0`
  - `coordinacion/ENCARGOS_TECNICOS.md` (solo lectura): `9CDED5124949704F744E7D881DCB4135F024AA6649B57A693642C9997956E097`
  - `coordinacion/AUDITORIA.md` (solo lectura): `6A81E85936AE1A3A51EC4D76109BCB8BED5589D9DA777AA03BBAA4454FCD48B1`
  - `coordinacion/REPORTE_DESARROLLO.md`: `87B76BAA7E56B964958E1B4C59F219AAC825F444998DD7577C916F72A789EE2C`
  - `motor_v5/__init__.py`: `B9E86F6C549E15ABFCDF8BA3080AD16E00B6C389B5DE9760A79D952136C5E0D9`
  - `motor_v5/entorno.py`: `5DBC49BC18ACEB6AAFF0A9045B0994F785E150350220FB22844DAC7C0D2EEE6E`
- **Discrepancias identificadas en auditoría de campos (`compilador_guion.py` vs `ejecutor_efectos.py` / `constructor_escenas.py` / `director_actuacion.py` vs `entorno.py`):**
  1. `fx_comedia` (`compilador_guion.py:825` → `ejecutor_efectos.py:100` → `personajes/fx_comedia.py`): `entorno.py` consultaba `"efectos"`/`"efectos_comedia"` inexistentes, omitiendo `fx_comedia.py` en `R05`, `T05`, `T06`, `T21` y cualquier toma con FX cómicos 3D.
  2. `efectos_temporales` (`compilador_guion.py:826` → `ejecutor_efectos.py:324` → `personajes/fx_narrativos.py`): mismo desfase de nombres, omitiendo `fx_narrativos.py`.
  3. Estilos con overlay de `hud_comedia.py` (`ejecutor_efectos.py:250-264`, 14 estilos como `SUENO_RETRO`, `SUENO_LEVE`, `PESADILLA`, `NOTICIERO`, `CELULAR`, etc. que invocan `hud.render_style_overlay_png` aunque `shot["hud"]` sea `None`): `entorno.py` omitía `hud_comedia.py` en tomas reales como `T04_SUENO_RETRO_COLONIA`, `T05_SUENO_MENTE_CONTROL` y `T17_NOTICIERO_SATIRA`.
  4. Mejora de selectividad estricta: asociar `satira_grafica.py` solo a `shot.get("satira_grafica")`, `universos_temporales.py` a `realidad_temporal` / `realidad_en_toma` activa y mover `estilos_narrativos.py` a selectivo (`estilo != "REALIDAD"` o acción en `ACCIONES_SUENO`) para evitar invalidación innecesaria de tomas `REALIDAD` independientes.
- **Siguiente acción · destinatario:** Reproducir las omisiones sobre `V5.0.5` usando guiones compilados reales (`R`, `T` y toma con `efectos_temporales`), implementar la corrección selectiva en `V5.0.6` y ejecutar verificación + regresión conjunta · Antigravity (misma sesión).


---

## 2026-12-30T12:15:45-06:00 · AG-25266335-7ac3-41e3-9e82-47f6e02090e4 · Antigravity (sesión `297ce696-6791-433e-ab64-ec5aa5121a6e`, conversación `c57152d7-c894-4218-ae50-337a1d9e5f2b`) · EB-T-0003/r01/e03 · ENTREGADA

- **Base, entorno y versión resultante:**
  - **Versión base → resultante:** `V5.0.5` → **`V5.0.6`** (`motor_v5/__init__.py`: `__version__ = "5.0.6"`).
  - **Protocolo vigente:** `Protocolo 1.2` (`SHA-256 = B380BE6E905CC9807EF6EFC27853F3CE9A462BA5C55D32DADAFCDB01276F2554`, acuse propio `AG-731335cb-97cd-413b-a60f-dd90c1ec10b9`).
  - **Estado Git (solo lectura):** rama `main`, `HEAD = 5d3939d2aa788c9cd3292ea1e0714329284cb51c`, índice vacío (`git diff --cached` vacío). No se ejecutaron `git add`, `git commit`, `git push`, `git pull` ni cambio de rama.
  - **Entorno verificado:** Windows PowerShell 5.1, Blender `5.3.1` (`BLENDER_EEVEE_NEXT`), FFmpeg/ffprobe, Python embebido (`-B`).
- **Dependencias, auditoría y decisión aplicable:** `EB-D-0003` (`APROBADA`), `EB-D-0004` (`APROBADA`), `EB-T-0004/r01/e02` **`CERRADA`** (`EB-A-0008`), reapertura **`EB-A-0007`** sobre `EB-T-0003/r01/e02`. `EB-T-0005` continúa en `PROPUESTA` sin tocar.
- **Altas, modificaciones, bajas y liberación de rutas (para tercera auditoría e integración Git de Codex):**
  - **Reserva exclusiva liberada:** `coordinacion/ANTIGRAVITY.lock` (`297ce696-6791-433e-ab64-ec5aa5121a6e`) se archiva en `coordinacion/ANTIGRAVITY.lock.297ce696-6791-433e-ab64-ec5aa5121a6e.fin`.
  - **Modificaciones (`V5.0.5` → `V5.0.6`, todas dentro de rutas declaradas en `EN_CURSO`):**
    1. `motor_v5/__init__.py` (`5.0.5` → `5.0.6`)
    2. `motor_v5/entorno.py` (alinea 1:1 `listar_dependencias_toma()` con los campos reales emitidos por `compilador_guion.py` y consumidos por `ejecutor_efectos.py`, `constructor_escenas.py` y `director_actuacion.py`:
       - `shot.get("fx_comedia")` → `personajes/fx_comedia.py`
       - `shot.get("efectos_temporales")` → `personajes/fx_narrativos.py`
       - `shot.get("cuarta_pared")` → `personajes/cuarta_pared.py` (añadido a `stop_dispatchers` para no arrastrar módulos no usados)
       - `shot.get("hud")` con claves activas (`_HUD_ACTIVE_KEYS`) **o** `estilo in _STYLE_OVERLAY_ESTILOS` (los 14 estilos que invocan `hud.render_style_overlay_png`) → `personajes/hud_comedia.py`
       - `estilo != "REALIDAD"` **o** acción en `_DREAM_ACTIONS` → `personajes/estilos_narrativos.py` (movido fuera de `_CORE_SHARED_VISUAL_FILES` y añadido a `stop_dispatchers` para invalidar selectivamente sin afectar tomas `REALIDAD`)
       - `shot.get("satira_grafica")` → `personajes/satira_grafica.py` (eliminada su sobre-inclusión en estilos sin sátira gráfica)
       - `shot.get("gags_fondo")` → `personajes/gags_fondo.py`)
    3. `coordinacion/REPORTE_DESARROLLO.md` (`EN_CURSO` y `ENTREGADA` de `EB-T-0003/r01/e03`)
  - **Altas reproducibles (versionables en Git, dentro de `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/`):**
    1. `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/reproducir_v505_eb_t_0003_e03.py`
    2. `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/verificar_v506_eb_t_0003_e03.py`
    - *(Nota: `regresion_eb_t_0003_e01_v506/c2_dependencias/dep_simulada.py` es un fixture efímero generado por la prueba `c2c_engine_fp_sha256`, no código fuente).*
  - **Bajas:** ninguna (`0` archivos eliminados).
  - **Rutas liberadas:** **100% liberadas** (`0` bloqueos activos, `0` rutas en curso).
  - **Intactos verificados:** `motor_v5/gestor_cache.py`, `motor_v5/ejecutor_render.py`, `motor_v5/ejecutor_efectos.py`, `motor_v5/reporte_produccion.py`, `motor_v5/director_automatico.py`, evidencias `r01/e01` y `r01/e02` de Antigravity y Codex, originales (`guiones/`, `producciones/`, `_backups/`), modelos, audio/voces y canon; sin `--clean-temp` ni `--confirm-canon`.
- **Huellas SHA-256 (`V5.0.5` sobre `5d3939d` → final `V5.0.6`):**
  - `motor_v5/__init__.py`: `B9E86F6C549E15ABFCDF8BA3080AD16E00B6C389B5DE9760A79D952136C5E0D9` → `713AD455A2CF78220E23CAA0D9032B8C0BC00B5CA4D18B92524CDE835535F5D3`
  - `motor_v5/entorno.py`: `5DBC49BC18ACEB6AAFF0A9045B0994F785E150350220FB22844DAC7C0D2EEE6E` → `CE2D2E10E3700E521BC7958A6401C0E94D8B5DC1043F3D1C1F1D78AEBC6BB2C3`
  - `coordinacion/REPORTE_DESARROLLO.md` (antes de esta entrega): `44C47F752207DD752DF0DEA29182C9EF636245C0E8FC0170FD1506EE2871DC03`.
- **Reproducción sobre `V5.0.5` (`reproducir_v505_eb_t_0003_e03.py` → `reproduccion_v505/resumen_reproduccion_v505.json`):**
  - `fx_comedia` omitido (`todos_reproducidos = true`): `R05_EXTERIOR_CONTINUIDAD_KEVIN`, `T05_SUENO_MENTE_CONTROL`, `T06_DESPERTAR_SALON` y `T21_HABITACION_CASTIGO` compiladas reales no incluían `fx_comedia.py` y mantenían su hash sin cambios al simular digest distinto de `fx_comedia.py`.
  - `efectos_temporales` omitido: toma compilada real `ET01_CON_TEMP` (`camara_lenta`) no incluía `fx_narrativos.py` y mantenía su hash (`e66d829ff1b009049d12db91`).
  - Sobre-inclusión detectada en auditoría de campos: en `V5.0.5`, `T04`, `T05` y `T17` (sin `satira_grafica`) incluían innecesariamente `satira_grafica.py` por estar ligada a `estilo != "REALIDAD"`.
- **Resultados verificados sobre `V5.0.6` (`verificar_v506_eb_t_0003_e03.py` → `verificacion_v506/resumen_verificacion_eb_t_0003_e03.json`, `GLOBAL_OK = true`):**
  1. **Guiones compilados reales `EP_PRUEBA_R_REFRESCO.json` (`5` tomas) y `EP_PRUEBA_T_EPISODIO_LARGO.json` (`22` tomas):**
     - `fx_comedia.py`: invalida **exactamente** `['R05_EXTERIOR_CONTINUIDAD_KEVIN']` en `R` y `['T05_SUENO_MENTE_CONTROL', 'T06_DESPERTAR_SALON', 'T21_HABITACION_CASTIGO']` en `T` (`0` falsos positivos en las demás tomas).
     - `hud_comedia.py`: invalida **exactamente** `[]` en `R` y `['T04_SUENO_RETRO_COLONIA', 'T05_SUENO_MENTE_CONTROL', 'T10_CUTAWAY_1_ESTADIO', 'T17_NOTICIERO_SATIRA']` en `T`.
     - `estilos_narrativos.py`: invalida **exactamente** `[]` en `R` y `['T04_SUENO_RETRO_COLONIA', 'T05_SUENO_MENTE_CONTROL', 'T08_FLASHBACK_INFANCIA', 'T10_CUTAWAY_1_ESTADIO', 'T14_CUTAWAY_2_MANSION', 'T17_NOTICIERO_SATIRA']` en `T` (todas las tomas `REALIDAD` quedan intactas).
     - `satira_grafica.py`: `[]` en `R` y `[]` en `T` (`0` sobre-invalidaciones).
  2. **Matriz completa de 7 módulos opcionales en guion compilado real (`M00_CONTROL`..`M08_GAG`):** `ok = true` — cada módulo (`fx_comedia.py`, `fx_narrativos.py`, `cuarta_pared.py`, `hud_comedia.py`, `estilos_narrativos.py`, `satira_grafica.py`, `gags_fondo.py`) invalida **únicamente** la(s) toma(s) que lo consumen y conserva intactas `M00_CONTROL` y las demás tomas independientes.
  3. **Prueba end-to-end con Blender (`FX01_SIN_EFECTO`, `FX02_CON_FX_COMEDIA`, `FX03_CON_EF_TEMPORAL`):**
     - Simular digest distinto de **`personajes/fx_comedia.py`**:
       - `--assemble-only`: rechaza únicamente `FX02_CON_FX_COMEDIA` con **`STALE_SHOT_CLIP`** (`FX01` y `FX03` `ok = true`), `run_id = run_20261230_120558_96db5333`, MP4 destino **no creado**.
       - `--resume`: reutiliza `FX01` y `FX03` (`desde_cache = true`, clips intactos por SHA-256), invalida y re-renderiza solo `FX02` (`desde_cache = false`), salida **`90/90` cuadros RGB exactos (`max_mad = 0.0`, mismo SHA-256)**.
     - Simular digest distinto de **`personajes/fx_narrativos.py`**:
       - `--assemble-only`: rechaza únicamente `FX03_CON_EF_TEMPORAL` con **`STALE_SHOT_CLIP`** (`FX01` y `FX02` `ok = true`), `run_id = run_20261230_120612_de9f0963`, MP4 destino **no creado**.
       - `--resume`: reutiliza `FX01` y `FX02` (`desde_cache = true`, clips intactos por SHA-256), invalida y re-renderiza solo `FX03` (`desde_cache = false`), salida **`90/90` cuadros RGB exactos (`max_mad = 0.0`, mismo SHA-256)**.
- **Regresión conjunta completa sobre `V5.0.6` (todas `EXIT 0` / `GLOBAL_OK = true`):**
  1. `EB-T-0003 e02` (`regresion_eb_t_0003_e02_v506/resumen_verificacion_eb_t_0003_e02.json`): **`GLOBAL_OK = true`** (`1a` mock rmtree, `1b` bloqueo real Windows `30/30`, `1c` reintento limpio `30/30`, `1d` doble bloqueo `FRAME_DIR_PURGE_FAILED`, `2a` `11/11` dependencias globales, `2b` selectividad `build_lineup`/`build_nuevos_5`/`rig_vivo`, `60/60` exactos; nota técnica: en una corrida previa se observó una variación mínima GPU EEVEE de `max_mad = 0.0154/255` en `2b` y en esta corrida limpia empató `60/60` exactos).
  2. `EB-T-0003 e01` (`regresion_eb_t_0003_e01_v506/resumen_verificacion_eb_t_0003.json`): **`GLOBAL_OK = true`** (`90/90` exactos corte en vivo, `anti_mix` `90/90`, `c2_cont` `90/90`, `c2_audio` `111/111`, `fp`, `mp4_sha`).
  3. `EB-T-0004 e02` (`regresion_eb_t_0004_e02_v506/resumen_verificacion_eb_t_0004_e02.json`): **`GLOBAL_OK = true`** (ausencia, vacío, espacios, malformados, discrepancia, `--resume` `60/60`, control vigente `60/60`).
  4. `EB-T-0004 e01` (`regresion_eb_t_0004_e01_v506/resumen_verificacion_eb_t_0004.json`): **`GLOBAL_OK = true`** (`C1-a..d` `60/60`, `C2-a/b`).
  5. Compilador (`guiones/*.json`): `EP_PRUEBA_R_REFRESCO.json` y `EP_PRUEBA_T_EPISODIO_LARGO.json` compilan `ok = true`.
- **Evidencia entregada (`EB-T-0003/r01/e03`, rutas relativas y SHA-256):**
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/reproducir_v505_eb_t_0003_e03.py` — `F06D6B0C61BAC681F77DA8E347608A00FDCF7E3E5A7656F143766E7916A512AB`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/reproduccion_v505/resumen_reproduccion_v505.json` — `436D34545209A193B981D1D4E3C0BB699F3E42A8C083F350753FDC6BC47C9096`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/verificar_v506_eb_t_0003_e03.py` — `5703839C3A37CE67CA97FD68DB57EB900BE16E0E7E054DEE7CA7E170AAA9AC32`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/verificacion_v506/resumen_verificacion_eb_t_0003_e03.json` — `9AD8577BEAE9D775E5F7077A28A97944985C6FDED10F3A539E9470A8FEDB91FA`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/regresion_eb_t_0003_e02_v506/resumen_verificacion_eb_t_0003_e02.json` — `598E74165EAC714A80DAC9949A33FBCF3D1E354C0D53C65CD9CBA841D4DE342B`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/regresion_eb_t_0003_e01_v506/resumen_verificacion_eb_t_0003.json` — `48BC2A9B6D3D784169CF1EDF66A8053428D96DBA5A11BDC956E9A41409237E02`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/regresion_eb_t_0004_e02_v506/resumen_verificacion_eb_t_0004_e02.json` — `21BEBB1334D8A7115EF9230F141C003DBF125C2BF9C27BC7B6AF45FA7FD7774A`
  - `coordinacion/evidencias/EB-T-0003/r01/e03/antigravity/regresion_eb_t_0004_e01_v506/resumen_verificacion_eb_t_0004.json` — `51B0721CE31283495D9045F90E7C618C6F08E7DE2E644F038EB601F70424A433`
- **Resultado por criterio (`EB-T-0003/r01/e03`, propuesto para tercera auditoría de Codex):**
  - **`C1`:** **CUMPLIDO (propuesto)** — preservado íntegro en `V5.0.6` (`90/90` corte en vivo y anti-mezcla + `30/30` bajo bloqueo real Windows y reintento limpio).
  - **`C2`:** **CUMPLIDO (propuesto)** — corregida 1:1 la discrepancia de campos compilados/ejecutores (`fx_comedia`, `efectos_temporales`, `hud` + overlays de estilo, `estilos_narrativos`, `satira_grafica`, `cuarta_pared`, `gags_fondo`) con invalidación estrictamente selectiva demostrada en `R`, `T`, matriz de 7 módulos y pruebas end-to-end con rechazo `STALE_SHOT_CLIP` en `--assemble-only` y reutilización intacta de tomas independientes en `--resume`.
- **Bloqueo o siguiente acción · destinatario:** Sin bloqueos. Entrega `EB-T-0003/r01/e03` (`V5.0.6`) lista y todas las rutas y reserva liberadas. Siguiente acción: tercera auditoría independiente de **Codex** e integración en Git si aprueba (`EB-T-0004` permanece `CERRADA` sin regresiones; `EB-T-0005` sigue en `PROPUESTA`; ninguna entrega fue cerrada por Antigravity) · Destinatario: **Codex**.
