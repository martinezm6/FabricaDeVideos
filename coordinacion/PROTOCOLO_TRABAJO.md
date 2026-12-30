# El Brian · Protocolo 1.2
Vigente desde el 29 de diciembre de 2026, CDMX. La memoria operativa está en disco. Ningún archivo despierta a otro agente. Al iniciar o retomar trabajo, cada agente consulta su bandeja y avanza dentro del alcance autorizado, sin pedirle a Manuel que retransmita reportes.

## Inicio y relevo
1. Confirma la raíz con producir_episodio.py, motor_v5/ y personajes/. Lee AGENTS.md, CONTEXTO_MAESTRO_BRIAN.md y este protocolo. Antigravity consulta también GEMINI.md.
2. Lee [estado](ESTADO_PROYECTO.md), [decisiones](DECISIONES.md), [encargos](ENCARGOS_TECNICOS.md), [desarrollo](REPORTE_DESARROLLO.md) y [auditoría](AUDITORIA.md). Cruza por ID y revisión. Repite antes de tomar trabajo y al entregar.
3. Si la sesión es de solo lectura, informa en chat sin escribir. En sesiones de trabajo registra cada cambio de etapa y deja el siguiente paso antes de salir. Si el resumen quedó atrás, manda el historial válido de cada ID. Ante contradicción material bloquea solo lo afectado.
4. Manuel dirige, aprueba cambios importantes, canon y publicación, y conserva voces y audio. Su instrucción explícita vigente prevalece. Una propuesta, un piloto o el silencio no autorizan cambios. Escala únicamente decisiones que lo requieran con opciones, impacto y recomendación.

## Acuse obligatorio

Desde el 30 de diciembre de 2026 (EB-T-0009/r01), cada cambio del protocolo incrementa la versión y requiere **un acuse nuevo de cada rol**. El autor también acusa lectura del texto final.

1. Al iniciar, retomar, tomar un encargo y antes de entregar o integrar, compara la versión del encabezado con tu último acuse. Si coincide, continúa sin duplicarlo. Si cambió o falta, pausa el trabajo, lee el protocolo completo y revisa el relevo. Conserva los cambios en curso.
2. En sesión de escritura toma la reserva de tu rol, relee los registros, declara la ruta de tu registro y verifica su huella. Antes de editar otros archivos, ejecutar pruebas, entregar o integrar, agrega una entrada propia. Codex usa [encargos](ENCARGOS_TECNICOS.md) y Antigravity usa [desarrollo](REPORTE_DESARROLLO.md) con un evento AG-UUID nuevo. En solo lectura informa en chat y deja la firma pendiente para la siguiente sesión escritora.
3. Usa este formato sustituyendo todos los campos. Indica una regla concreta que aplicarás.

   `ACUSE_PROTOCOLO | versión | fecha ISO 8601 con zona | rol | UUID de sesión | ID de actualización | rama y HEAD leído | regla aplicada`

4. Verifica la entrada en disco y vuelve a comprobar la versión. Si cambió durante la lectura, repite el proceso. Nunca firmes por el otro rol. La publicación en GitHub y la presencia de un bloqueo no acreditan lectura.
5. Codex coteja ambos registros en cada relevo y señala qué rol sigue pendiente. Cada agente puede continuar su trabajo independiente tras su propio acuse. Para aceptar o integrar entregas del otro rol exige ambos acuses vigentes. Publicar el propio protocolo no requiere esperar al otro agente.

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

## Git en la carpeta compartida

Desde el 30 de diciembre de 2026, CDMX (EB-T-0008/r01). Ambos usan la misma copia de trabajo, rama e índice. **Ambos pueden editar rutas distintas. Solo Codex integra en Git**, salvo instrucción expresa de Manuel. La reserva CODEX.lock serializa las integraciones. Antigravity mantiene ANTIGRAVITY.lock y su registro. Desactiven en sus herramientas el cambio de rama, commit, pull y push automáticos.

### Antes de editar

1. Cada agente revisa `git status -sb --untracked-files=all`, `git rev-parse HEAD`, `git diff --name-status` y `git diff --cached --name-status`. Anota rama, commit base y rutas en su registro. Si falta Git o la rama no es main, aclara la base antes de tocar archivos afectados. No cambies de rama en esta carpeta.
2. Aplica las reservas anteriores. Relee ambos registros después de anunciar rutas y antes de escribir. Si dos reservas coinciden, ambos pausan esa ruta hasta acordar responsable. Un archivo nuevo, ignorado o modificado sin dueño claro también se protege. No reformatees archivos ajenos.
3. Si cambia HEAD, compara `git diff --name-status BASE HEAD` sustituyendo BASE por el hash anotado. Revisa también los cambios locales y las huellas. Si no hay cruce ni cambio de dependencias, actualiza tu base y continúa. En otro caso pausa la parte afectada y concilia con el dueño.

### Entrega e integración

1. **Antigravity** registra en REPORTE_DESARROLLO.md el ID, revisión, entrega, base, lista exacta de altas, modificaciones y bajas, SHA-256 de archivos entregados, pruebas y evidencias locales. Marca qué rutas libera para integrar y cuáles siguen en curso. No usa add, commit ni push. Una corrección posterior requiere nueva entrega. Codex hace lo equivalente en su registro para sus propios cambios.
2. **Codex** confirma la reserva propia, la liberación de cada ruta ajena y la coincidencia de huellas. Revisa el contenido completo de archivos nuevos y el diff de los existentes. Si hay trabajo mezclado en un archivo, pide una entrega separada. No incluyas un registro que el otro agente siga editando. Si el índice ya contiene cambios, identifica al responsable y espera sin deshacerlos.
3. Con el índice vacío, prepara una sola entrega por commit mediante `git add -- ruta1 ruta2` con rutas de archivo explícitas. Nunca uses `git add .`, `git add -A`, `git commit -a` ni fuerces archivos ignorados. Revisa `git diff --cached --name-status`, `git diff --cached` y `git diff --cached --check`. Comprueba base y huellas de nuevo. Ante diferencias, detente y documenta el índice pendiente.
4. Usa un mensaje como `[EB-T-0003/r01/e01] Antigravity - Corrige encuadre`. Verifica el commit con `git show --stat HEAD` y repite el estado inicial. Cita el hash en el siguiente relevo junto con pruebas, cambios pendientes y responsable. Un commit no equivale a aprobación técnica, creativa ni de canon.

### GitHub y conflictos

- Codex publica solo con autorización de Manuel. Comprueba `git remote get-url --push origin` contra `https://github.com/martinezm6/FabricaDeVideos.git`, ejecuta `git fetch origin` y revisa `git log --oneline origin/main..main`. Cada commit saliente debe estar autorizado. Si origin/main es ancestro de main, usa `git push origin main` y compara `git ls-remote origin refs/heads/main` con `git rev-parse main`. Sin coincidencia registra pendiente de sincronización.
- Si solo falta actualizar la copia local, Codex puede usar `git merge --ff-only origin/main` únicamente con árbol e índice limpios, sin otra sesión escritora y con las rutas liberadas. Si hay divergencia, rechazo o conflicto de OneDrive, conserva ambas versiones y registra hashes, rutas, dueño y siguiente acción. Acuerda la conciliación antes de integrar.
- Nunca uses pull automático, reset --hard, clean, stash global, restauraciones masivas, rebase ni push forzado para despejar la carpeta. No borres bloqueos de Git o de otro agente. Ante falta de acceso, conserva el trabajo local e informa qué falta publicar.

## Evidencia
Usa rutas relativas, versión real y SHA-256 de insumos y salidas relevantes si no hay commit. Archiva evidencia nueva en coordinacion/evidencias/<ID>/<revision>/<entrega>/<rol>/ sin duplicar videos existentes. Cita ruta y segundo o fotograma. Separa lo reportado, lo leído y lo reproducido. Describe entorno, pasos, esperado, observado, impacto y regresión. No incluyas credenciales. Un reporte exitoso no sustituye la revisión visual. No ejecutar producción, borrar temporales ni confirmar canon por el solo hecho de encontrar un encargo.
