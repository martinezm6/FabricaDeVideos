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
