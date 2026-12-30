# Encargos · Codex
Corte inicial 2026-12-29, CDMX · Codex · V5.0.0. Cada fila es r01, responsable Antigravity. Solo el acuse documental está habilitado cuando Manuel inicie la incorporación. Las propuestas quedan fuera de ejecución.

| ID | Prioridad y estado | Depende de | Alcance y criterios de aceptación |
|---|---|---|---|
| EB-T-0001 | P1 LISTA | EB-D-0001 | Incorporación. Solo REPORTE_DESARROLLO.md y reserva propia. C1 identificar raíz, reglas detectadas y protocolo. C2 registrar acuse con versión, roles y siguiente paso. C3 liberar reserva y no tocar producción. |
| EB-T-0002 | P1 PROPUESTA | EB-T-0001 | T06, cámara de reacción. C1 demostrar qué parámetro llega al ejecutor. C2 rostro y mirada legibles al despertar sin obstrucción. C3 comprobar T09 sin colisión y conservar eje. Ver EB-A-0001. |
| EB-T-0003 | P1 PROPUESTA | EB-T-0001 | Caché y reanudación. C1 comparar ejecución aislada interrumpida contra limpia. C2 cambiar una dependencia y demostrar invalidación selectiva sin cuadros obsoletos. |
| EB-T-0004 | P1 PROPUESTA | EB-T-0001 | Ensamblado y reportes. C1 rechazar clip desactualizado tras cambiar una toma. C2 ante fallo sin reporte nuevo, identificar el intento actual sin reutilizar éxito anterior. |
| EB-T-0005 | P2 PROPUESTA | EB-T-0001 | Progreso. C1 mostrar etapa y avance durante una toma larga. C2 registrar tiempos antes de terminar y conservar diagnóstico al fallar. |

## Alta o cambio
Fecha y autor · ID/rNN · estado y prioridad · responsable · dependencias · alcance y exclusiones · rutas reservadas o liberadas · versión base · permisos y decisión · criterios C1… · evidencia requerida · siguiente paso.

## 2026-12-29T23:23:59.6632873-06:00 · Codex · EB-T-0001/r01/e01 · CERRADA
Prevalece sobre LISTA del corte inicial. Ver EB-A-0002 en AUDITORIA.md. No repetir el acuse. EB-T-0002 a EB-T-0005 siguen en PROPUESTA.

## 2026-12-29T23:45:53.1079707-06:00 · Codex · EB-T-0002/r01 · P1 LISTA
Prevalece sobre PROPUESTA del corte inicial. Responsable Antigravity. EB-T-0001 cerrada, EB-D-0002 aprobada, EB-A-0003 aceptada. Base V5.0.0. Mantener C1–C3 del alta y referencia EB-A-0001.
- Reservar y registrar EN_CURSO con estimación y rutas exactas. Rastrear angulo_yaw desde JSON hasta cámara y corregir la orientación de forma reutilizable sin excepciones por toma. Documentar parámetro, unidad y comportamiento por defecto.
- Usar salida nueva aislada por entrega bajo coordinacion/evidencias/EB-T-0002/r01/e01/antigravity/. Primero PNG comparativos de T06, después revisar las tomas completas T06 y T09 en pruebas aisladas. Entregar evidencia de rostro, mirada, eje y ausencia de obstrucción, con rutas, versión, huellas y resultados por criterio. Preservar originales, canon, audio y temporales. Sin producción completa.
- Registrar ENTREGADA o BLOQUEADA en desarrollo y liberar reserva. Codex audita. EB-T-0003 a EB-T-0005 permanecen en PROPUESTA.

## 2026-12-30T00:05:35.7485098-06:00 · Codex · EB-T-0002/r01/e01 · CERRADA
Prevalece sobre LISTA. C1–C3 verificados en EB-A-0004, motor V5.0.1. EB-T-0003 a EB-T-0005 permanecen en PROPUESTA.

## 2026-12-30T00:08:59.6487196-06:00 · Codex · Lote de confiabilidad · EB-D-0003
Estas altas prevalecen sobre PROPUESTA. Responsable Antigravity. Dependencia común EB-T-0001 cerrada. Base inicial V5.0.1. Ejecutar en orden, sin trabajo paralelo ni cierre propio. Registrar EN_CURSO por ID con estimación, versión real, rutas exactas y huellas antes de editar. Usar reserva y directorios nuevos independientes en coordinacion/evidencias/<ID>/r01/e01/antigravity/. Conservar los criterios originales.

### EB-T-0003/r01 · P1 LISTA · Caché y reanudación
- C1. Con entradas equivalentes, comparar referencia limpia con un intento interrumpido durante una toma y luego reanudado. Interrumpir solo el proceso de prueba propio. Verificar orden, duración, cuadros faltantes o repetidos y contenido con huellas de cuadros decodificados o comparación visual cuantificada si hay variación de render.
- C2. Cambiar una dependencia real en copia aislada. Incluir una toma afectada y otra independiente. Mostrar qué se reutiliza y qué se invalida. Comparar la salida con una referencia limpia del cambio y descartar mezcla de cuadros anteriores.

### EB-T-0004/r01 · P1 LISTA · Ensamblado y reportes
Iniciar tras registrar ENTREGADA de EB-T-0003, sin esperar cierre intermedio. Si queda bloqueada la primera, informar y pausar el lote. Registrar la nueva base de partida.
- C1. Conservar el clip previo, cambiar una toma en copia y probar --assemble-only. Debe identificar y rechazar el clip obsoleto sin publicar éxito. Repetir con clips vigentes y comprobar ensamblado correcto.
- C2. Conservar un reporte previo exitoso y simular un fallo controlado sin reporte nuevo. Comprobar que el intento actual falla y puede identificarse sin heredar el éxito anterior.

### Entrega y límites
Reproducir primero, corregir solo fallos demostrados y repetir pruebas. Usar casos pequeños, sin producir episodios completos ni tocar originales, audio, canon, respaldos o producciones existentes. Sin --clean-temp ni --confirm-canon. Al terminar comprobar que la versión conjunta conserva los resultados de ambos encargos, especialmente si comparten archivos. Guardar evidencia por versión, comandos, logs, huellas, esperado y observado por criterio. Registrar ENTREGADA o BLOQUEADA por ID en REPORTE_DESARROLLO.md, liberar rutas y reserva. Codex auditará ambas entregas. EB-T-0005 sigue en PROPUESTA.

## EB-T-0006/r1 · Codex · EN_CURSO · 2026-12-30T00:11:46.6470982-06:00
Manuel solicita Git y su repo GitHub. Reserva b10672c6-9544-4bfa-b42c-818708d5ce58 sobre .git/, .gitignore y coordinacion/ENCARGOS_TECNICOS.md. Base sin Git. C1 verificar rama y exclusiones. C2 verificar destino e historial antes de sincronizar.

EB-T-0006/r1 · 2026-12-30T00:12:38.9963753-06:00 · C1 main inicializada, git check-ignore confirma exclusiones de .env, MP4, respaldos y reservas. C2 origin martinezm6/FabricaDeVideos sin referencias en git ls-remote. Se libera la edición de archivos. Siguiente paso verificar el primer commit contra origin/main con git ls-remote.

## EB-T-0007/r1 · Codex · EN_CURSO · 2026-12-30T00:17:50.8592409-06:00
Manuel autoriza segundo commit sin reescritura. Base ce4a8cc. Reserva 5d5c99ae-c9c1-4d53-8448-997ce80ddce8 sobre .git/, .gitignore y coordinacion/ENCARGOS_TECNICOS.md. C1 excluir resultados generados solo del índice. C2 preservar pruebas reproducibles y comprobar archivos locales y rama remota.

EB-T-0007/r1 · 2026-12-30T00:18:16.8243075-06:00 · C1 y C2 locales comprobados con git diff --cached y Test-Path. Los 576 PNG y 230 JSON retirados siguen en disco. Se conservan scripts, guiones e informes Markdown. Rutas liberadas al archivar reserva. Comprobar publicación comparando git rev-parse HEAD y git ls-remote origin refs/heads/main.

## EB-T-0008/r01 · Codex · EN_CURSO · 2026-12-30T00:19:41.3951217-06:00
Manuel solicita coordinar Git entre agentes. Base ee8f759, protocolo 1.0. Reserva 4715676b-cb40-4686-9dab-409b6fea2503 en coordinacion/ para PROTOCOLO_TRABAJO.md, ENCARGOS_TECNICOS.md y ESTADO_PROYECTO.md. C1 separar rutas e índice. C2 definir integración, conflictos y relevo.

2026-12-30T00:20:18.3033654-06:00 · Codex · EB-T-0008/r01/e01 · ENTREGADA para revisión de Manuel. Protocolo 1.1 SHA-256 7A34568DBDF2E85EE0C637BB4ED9FF89A312683ED684F765814D011E3EE7B345. C1 y C2 documentados. Solo cambios de documentación. Rutas liberadas al archivar la reserva.

## EB-T-0009/r01 · Codex · EN_CURSO · 2026-12-30T00:28:15.1253759-06:00
Manuel autoriza acuse obligatorio para ambos y publicación en GitHub. Base main 98b60f8. Reserva 6cccfc42-7cd1-4a0f-9e0e-a9f60676a702 para AGENTS.md, GEMINI.md, coordinacion/PROTOCOLO_TRABAJO.md, coordinacion/ESTADO_PROYECTO.md, coordinacion/ENCARGOS_TECNICOS.md. C1 exigir acuse por versión. C2 distinguir acuses y verificar publicación.

ACUSE_PROTOCOLO | 1.2 | 2026-12-30T00:28:48.5637071-06:00 | Codex | 6cccfc42-7cd1-4a0f-9e0e-a9f60676a702 | EB-T-0009/r01 | main 98b60f858dff1c98d46f234c71783a6cb323d05b | Verificaré ambos acuses antes de integrar entregas de Antigravity.

2026-12-30T00:28:48.5637071-06:00 · Codex · EB-T-0009/r01/e01 · ENTREGADA para revisión. C1 protocolo y entradas de ambos roles actualizados. C2 acuse propio registrado. Rutas liberadas al archivar reserva.
