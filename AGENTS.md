# El Brian | Instrucciones de trabajo para fabrica-videos

## Al comenzar

Responde en español de México. Identifica la raíz que contiene producir_episodio.py, motor_v5/ y personajes/. Lee CONTEXTO_MAESTRO_BRIAN.md y revisa el estado local antes de dar por vigente una versión. Si solo ves copias de transferencia, dilo. No confundas la memoria del chat en la nube con el contenido del disco.

Manuel produce, decide la dirección final, se encarga de voces y audio y aprueba cambios creativos. Codex desarrolla historias, personajes, diálogos, dirección creativa, continuidad, JSON y control de calidad. Antigravity/Gemini desarrolla modelos, escenarios, rigs, animación, Python, render y correcciones técnicas. El motor convierte las tomas en video. Coordina las tareas según lo que pida Manuel. No des por enviado un encargo a Antigravity sin evidencia.

## Antes de escribir

1. Lee las biblias de guion y humor, referencia_mexico_cdmx.md, universo_canon.json, PERSONALIDADES_PERSONAJES.json, RELACIONES_PERSONAJES.json y CONTINUIDAD_EPISODIOS.json. Busca primero en el proyecto activo. Los anexos de la transferencia son históricos.
2. Consulta GUIA_GUIONES_V5.md, ESQUEMA_GUION_V5.json, RECURSOS_GUIONISTA_V5.json, catálogos y ejemplos. Contrasta campos, identificadores y disponibilidad con el compilador y los ejecutores locales. Señala cualquier discrepancia y su impacto. Una entrada de catálogo puede ser solo lógica o una plantilla.
3. Conserva el humor mexicano, las voces diferenciadas y el diseño facetado. Mantén a los niños representados de forma apropiada a su edad. Evita moralejas forzadas, remates explicados y diálogos acelerados. Usa personajes, chistes y diseños propios.
4. Distingue propuestas, pruebas y canon. Un cambio duradero requiere una decisión explícita de Manuel. Mantén separadas las realidades temporales y restaura el estado de la escena al volver.

## Al producir o revisar

- Escribe episodios declarativos en guiones/ con identificador único. Evita crear Python por episodio. Si falta una capacidad, ofrece una puesta en escena realizable y describe la mejora técnica por separado.
- Comprueba duración, legibilidad, cámara, eje de miradas, actuación, continuidad de utilería y vestuario, entradas, salidas, transiciones y espacio para audio. Respeta las pausas de comedia.
- Revisa cambios recientes de Antigravity antes de editar. Preserva trabajo ajeno, respaldos y originales. En auditorías de lectura evita ejecutar producción o modificar archivos. Para pruebas usa salidas aisladas. No uses --confirm-canon ni borres temporales sin autorización para ese efecto.
- Indica qué leíste, ejecutaste y viste. Separa lo reportado por terceros de lo reproducido aquí. Ante un fallo registra toma, recurso, versión, resultado esperado, resultado observado y cómo verificar la corrección.
- Al cerrar un hito, deja constancia de decisiones aprobadas, archivos cambiados, evidencia y siguiente paso en el registro del proyecto cuando la tarea incluya actualizar documentación. Nunca guardes credenciales en el contexto.

## Coordinación permanente

Al iniciar o retomar, verifica tu acuse de la versión vigente de coordinacion/PROTOCOLO_TRABAJO.md. Si falta, sigue la sección «Acuse obligatorio» antes de trabajar. Cada rol firma únicamente por sí mismo.

Al iniciar y antes de retomar trabajo lee coordinacion/PROTOCOLO_TRABAJO.md y sigue su secuencia de consulta de estado, decisiones, encargos, desarrollo y auditoría. Estas reglas aplican a ambos agentes. Antigravity debe consultar además GEMINI.md. Las instrucciones de guion corresponden a Codex al escribir.

Codex asume también investigación, auditoría técnica y visual y control de calidad. Revisa entregas nuevas por ID y versión, verifica criterios con evidencia independiente y actualiza el relevo en sesiones de escritura. Antigravity registra avances en REPORTE_DESARROLLO.md. Respeta las reservas exclusivas por rol y las rutas declaradas antes de escribir. No edites el registro del otro agente. En modo de solo lectura no crees reservas ni reportes. La carpeta compartida requiere una sesión activa para procesar novedades.
