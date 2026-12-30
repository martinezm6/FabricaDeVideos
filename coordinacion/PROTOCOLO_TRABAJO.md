# El Brian · Protocolo 1.0
Vigente desde el 29 de diciembre de 2026, CDMX. La memoria operativa está en disco. Ningún archivo despierta a otro agente. Al iniciar o retomar trabajo, cada agente consulta su bandeja y avanza dentro del alcance autorizado, sin pedirle a Manuel que retransmita reportes.

## Inicio y relevo
1. Confirma la raíz con producir_episodio.py, motor_v5/ y personajes/. Lee AGENTS.md, CONTEXTO_MAESTRO_BRIAN.md y este protocolo. Antigravity consulta también GEMINI.md.
2. Lee [estado](ESTADO_PROYECTO.md), [decisiones](DECISIONES.md), [encargos](ENCARGOS_TECNICOS.md), [desarrollo](REPORTE_DESARROLLO.md) y [auditoría](AUDITORIA.md). Cruza por ID y revisión. Repite antes de tomar trabajo y al entregar.
3. Si la sesión es de solo lectura, informa en chat sin escribir. En sesiones de trabajo registra cada cambio de etapa y deja el siguiente paso antes de salir. Si el resumen quedó atrás, manda el historial válido de cada ID. Ante contradicción material bloquea solo lo afectado.
4. Manuel dirige, aprueba cambios importantes, canon y publicación, y conserva voces y audio. Su instrucción explícita vigente prevalece. Una propuesta, un piloto o el silencio no autorizan cambios. Escala únicamente decisiones que lo requieran con opciones, impacto y recomendación.

## Autoridad y registros
| Archivo | Único editor habitual | Función |
|---|---|---|
| ENCARGOS_TECNICOS.md | Codex | Define alcance, prioridad, requisitos y autorización de inicio |
| REPORTE_DESARROLLO.md | Antigravity | Acusa recibo, reserva rutas y entrega versiones, bloqueos o hallazgos |
| AUDITORIA.md | Codex | Evidencia independiente, resultado por criterio, reapertura y cierre |
| DECISIONES.md | Codex | Transcribe decisiones de Manuel con origen y alcance, separa propuestas |
| ESTADO_PROYECTO.md | Codex | Resumen fechado, prioridades y enlaces al último corte |
| Protocolo, instrucciones y prompt | Codex | Mantiene reglas versionadas y registra cambios |

Codex lleva guion, dirección creativa, continuidad, investigación y calidad. Antigravity lleva programación, modelos, animación, render y correcciones técnicas. Una modificación cruzada exige transferencia explícita del archivo en ambos registros antes de editar. Antigravity propone nuevas tareas en su reporte. Codex las clasifica y referencia sin duplicarlas.

## Identidad y ciclo
- ID inmutable EB-T-0001 para trabajo técnico, EB-C-0001 para creativo, EB-D-0001 para decisiones y EB-A-0001 para auditorías. Codex asigna el siguiente consecutivo libre del tipo bajo reserva. Nunca reciclar. Antigravity identifica eventos con AG- seguido de un UUID nuevo. Vincula cada evento a su tarea o marca HALLAZGO nuevo.
- Registra fecha ISO 8601 con zona, autor, ID, revisión r01, estado, dependencias, rutas, versión base y siguiente acción. Cambiar alcance o criterios genera revisión nueva que requiere otra entrega. Correcciones de la misma revisión incrementan la entrega e01, e02. No borres entradas. Rectifica con otra que cite la anterior.
- P0 riesgo de pérdida o bloqueo general, P1 impide el siguiente hito, P2 mejora necesaria, P3 exploración. Primero dependencias cerradas, luego prioridad y antigüedad. Un ciclo de dependencias se bloquea y se devuelve a Codex.
- Codex publica PROPUESTA o LISTA. Solo LISTA con permisos y dependencias satisfechas permite iniciar. Antigravity registra EN_CURSO antes de editar, luego ENTREGADA o BLOQUEADA con motivo y condición de salida. Codex reactiva con LISTA al resolver el bloqueo. Para trabajo creativo Codex registra avance en encargos y Manuel revisa las decisiones creativas.
- Codex toma ENTREGADA y registra EN_REVISION. Dictamina por criterio C1, C2… con evidencia propia. Si falta prueba queda PENDIENTE_VERIFICACION. Si falla, REABIERTA con reproducción y criterio incumplido. Antigravity retoma una REABIERTA dentro del alcance autorizado. Si todos pasan, VERIFICADA. Solo Codex registra CERRADA después de verificar la misma revisión y entrega y citar las aprobaciones necesarias. Una entrega nueva invalida el visto bueno anterior. No autocertificar trabajo propio. Para entregables de Codex registrar revisión de Manuel o contraste independiente según corresponda.
- Una regresión reabre el ID si repite el defecto. Un defecto distinto lleva ID nuevo ligado al original. CANCELADA requiere motivo y autoridad. El último evento válido de la revisión vigente determina el estado. Eventos fuera de orden se conservan y se aclaran antes de seguir.

## Exclusión y recuperación
Solo una sesión escritora por rol en la misma carpeta local. Para reservar, sustituye ROL por CODEX o ANTIGRAVITY y ejecuta desde la raíz en PowerShell. La creación exclusiva falla si otra sesión tiene la reserva. Conserva el UUID durante la sesión.

~~~powershell
$rol = 'ROL'
$sesion = [guid]::NewGuid().ToString()
$ruta = Join-Path (Resolve-Path coordinacion) "$rol.lock"
$flujo = [IO.File]::Open($ruta,'CreateNew','Write','None')
try {
  $datos = [Text.Encoding]::UTF8.GetBytes("$sesion $(Get-Date -Format o)")
  $flujo.Write($datos,0,$datos.Length)
} finally { $flujo.Dispose() }
~~~

1. Si falla, detente sin escribir. Si queda una reserva tras una caída, confirma que la sesión terminó y revisa cambios incompletos antes de archivarla. La antigüedad sola no basta. Si hay duda, consulta al dueño. No uses dos réplicas de OneDrive como bloqueo distribuido.
2. Relee registros después de reservar. Declara ID, rutas exactas de escritura y base en tu propio registro. Respeta áreas ajenas y rutas reservadas, incluso subcarpetas. Si hay traslape o sincronización pendiente, espera. Para pruebas autorizadas usa salidas únicas por ID y entrega. Nunca compartas temporales.
3. Compara SHA-256 antes de guardar contra el leído al comenzar, o confirma ausencia para archivos nuevos. Si cambió, conserva ambas versiones, relee y concilia sin sobrescribir. Haz cambios puntuales. Verifica el resultado en disco. No restaures carpetas completas.
4. Al pausar, entregar o bloquear deja constancia de rutas liberadas, pendientes y evidencia. Archiva solo tu reserva con el mismo UUID, sin sobrescribir. Una reserva de rutas pendiente sigue vigente hasta liberación expresa.

~~~powershell
if ((Get-Content -LiteralPath $ruta -Raw).StartsWith("$sesion ")) {
  [IO.File]::Move($ruta, "$ruta.$sesion.fin")
}
~~~

## Evidencia
Usa rutas relativas, versión real y SHA-256 de insumos y salidas relevantes si no hay commit. Archiva evidencia nueva en coordinacion/evidencias/<ID>/<revision>/<entrega>/<rol>/ sin duplicar videos existentes. Cita ruta y segundo o fotograma. Separa lo reportado, lo leído y lo reproducido. Describe entorno, pasos, esperado, observado, impacto y regresión. No incluyas credenciales. Un reporte exitoso no sustituye la revisión visual. No ejecutar producción, borrar temporales ni confirmar canon por el solo hecho de encontrar un encargo.
