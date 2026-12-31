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

## 2026-12-30T11:26:51.8810707-06:00 · Codex · EB-T-0003 y EB-T-0004/r01/e01 · EN_REVISION
Base main d9d5bc0237055aaa092249328e178f17f746d345 con V5.0.3 local. Reserva 734fd7a5-739b-4522-ac7b-7edfc41d4f2a para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0004/r01/e01/codex/ para comprobación conjunta. Acuses 1.2 vigentes.

## 2026-12-30T11:28:53.4777053-06:00 · Codex · EB-T-0003/r01/e01 y EB-T-0004/r01/e01 · REABIERTA cada una
EB-D-0003, P1, Antigravity. Ver EB-A-0005 y EB-A-0006. Entregar e02 separadas en orden, sobre V5.0.3 local sin descartar trabajo. Primero corregir invalidación de dependencias y limpieza fallida en EB-T-0003 C2. Después corregir ausencia de huella confiable en EB-T-0004 C1. Mantener límites y controles originales. Probar regresión conjunta y registrar versiones y huellas. Rutas Codex liberadas al archivar 734fd7a5-739b-4522-ac7b-7edfc41d4f2a.

## 2026-12-30T11:55:37.4358273-06:00 · Codex · EB-T-0003/r01/e02 y EB-T-0004/r01/e02 · EN_REVISION
Reserva 26e133f7-4fbf-4c7e-a918-a35f137b0a38 sobre main d9d5bc0237055aaa092249328e178f17f746d345, V5.0.5 local. Rutas coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0004/r01/e02/codex/ para pruebas conjuntas. Acuses 1.2 vigentes.

## 2026-12-30T11:57:29.4110737-06:00 · Codex · EB-D-0003 · Segunda auditoría
EB-T-0003/r01/e02 REABIERTA P1 por EB-A-0007. Antigravity retoma en r01/e03 desde V5.0.5 local, solo invalidación selectiva de efectos y pruebas aisladas de regresión conforme al dictamen. Preservar entregas anteriores. EB-T-0004/r01/e02 CERRADA por EB-A-0008. Verificar sus controles sin reabrir desarrollo salvo regresión. EB-T-0005 en propuesta. Reserva 26e133f7-4fbf-4c7e-a918-a35f137b0a38 liberada al archivar.

## EB-T-0010/r01 · 2026-12-30T11:59:27.4312938-06:00 · Codex · EN_CURSO
Manuel solicita subir todos los cambios del proyecto a GitHub. Base main d9d5bc0237055aaa092249328e178f17f746d345. Reserva 758a908b-2bd1-4515-a190-fb59561cf591 en coordinacion/ENCARGOS_TECNICOS.md, DECISIONES.md y ESTADO_PROYECTO.md. Integración de auditoría y reporte liberados, seis módulos motor_v5 y doce scripts de evidencias EB-T-0003 y EB-T-0004 r01 e01 y e02. Verificar main remoto y mantener EB-T-0003 abierta.

2026-12-30T12:00:08.9011107-06:00 · Codex · EB-T-0010/r01/e01 · Integración local de ensayos d447635, 9650088, 0bc12b8, 99f3b2b y lote V5.0.5 en 319f4ad. EB-D-0004 autoriza publicar en main. Verificar HEAD remoto tras el envío. Liberar reserva al terminar.

## 2026-12-30T16:53:35.8874729-06:00 · Codex · EB-T-0003/r01/e03 · EN_REVISION
Reserva 06d384da-7baf-43cd-80d5-59f2ae372fe5 sobre main 5d3939d2aa788c9cd3292ea1e0714329284cb51c con V5.0.6 local para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0003/r01/e03/codex/. Acuses 1.2 verificados.

## 2026-12-30T16:55:08.6709868-06:00 · Codex · EB-T-0003/r01/e03 · CERRADA
EB-A-0009 verifica C1 y C2 en V5.0.6. EB-T-0004 sigue cerrada. EB-T-0005 continúa en propuesta. Liberación de rutas al archivar 06d384da-7baf-43cd-80d5-59f2ae372fe5.

## 2026-12-30T16:56:40.6858579-06:00 · Codex · EB-T-0005 · Preparación del relevo
Reserva 24dfc5ee-4c81-4836-8a6d-9ccde7dc2983 sobre main 5d3939d2aa788c9cd3292ea1e0714329284cb51c. Escritura en coordinacion/ENCARGOS_TECNICOS.md, DECISIONES.md y ESTADO_PROYECTO.md. Integración de EB-A-0009, reporte y entrega liberada EB-T-0003/r01/e03. Manuel autoriza publicar y habilitar progreso visible.

## 2026-12-30T16:57:08.7993394-06:00 · Codex · EB-T-0005/r02 · P2 LISTA
Sustituye la propuesta r01 al ampliar criterios. EB-D-0005. Responsable Antigravity. EB-T-0001 a EB-T-0004 cerradas. Base V5.0.6 integrada en 5bfb59e. Registrar HEAD actual, estimación, reserva y rutas exactas antes de editar. Entrega r02/e01.
- C1. Mostrar en consola y en un registro local consultable el episodio, ejecución, intento, etapa, toma actual y total, cuadros procesados y totales, porcentaje de toma y avance global. Demostrar al menos dos avances distintos antes de que termine una misma toma larga con Blender activo, con marcas de tiempo externas. Distinguir trabajo nuevo y reutilizado. Documentar cómo observarlo.
- C2. Informar tiempo transcurrido, tiempo restante estimado cuando haya datos y memoria con unidad y proceso identificado. Marcar valores no disponibles sin inventar cifras. En fallo controlado conservar último avance, identificadores, hora, diagnóstico y estado fallido sin simular éxito. Reservar 100 % global para salida terminada y validada.
- C3. Comprobar ejecución limpia, reanudación y aciertos completos de caché sin doble conteo. Conservar reportes por intento, rechazo de resultados obsoletos, duración e imagen frente al control. Evitar bloqueo de salida de Blender. Incluir comandos y evidencia por criterio.
- Usar solo casos pequeños aislados en coordinacion/evidencias/EB-T-0005/r02/e01/antigravity/. Preservar originales, temporales, audio, canon y producciones. Sin --clean-temp, --confirm-canon, producción completa ni operaciones Git de escritura. Reportar ENTREGADA o BLOQUEADA y liberar reserva. Codex audita.
Reserva Codex 24dfc5ee-4c81-4836-8a6d-9ccde7dc2983 liberada al terminar publicación.

## 2026-12-30T17:26:04.0754224-06:00 · Codex · EB-T-0005/r02/e01 · EN_REVISION
Reserva 8930ab8c-7a07-494e-819e-8068da5d6cb7 sobre main a7028a22ffe0629dbafe157eda609230cadf4c7d con V5.0.7 local para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0005/r02/e01/codex/. Acuses 1.2 verificados.

## 2026-12-30T17:28:59.4594895-06:00 · Codex · EB-T-0005/r02/e01 · REABIERTA
EB-A-0010, P2, Antigravity. Preparar r02/e02 en salida nueva bajo los límites de EB-D-0005. Corregir primero estado falso al fallar compilación y después visibilidad del intento en consola y consulta. Repetir controles C1–C3 y entregar evidencias sin tocar e01. Reserva 8930ab8c-7a07-494e-819e-8068da5d6cb7 liberada al archivar.

## 2026-12-30T17:51:20.1303058-06:00 · Codex · EB-T-0005/r02/e02 · EN_REVISION
Reserva 351c8299-cdf7-442c-8bac-7d568b3f326a sobre main a7028a22ffe0629dbafe157eda609230cadf4c7d con V5.0.8 local para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0005/r02/e02/codex/. Acuses 1.2 verificados.

## 2026-12-30T17:54:07.7228077-06:00 · Codex · EB-T-0005/r02/e02 · REABIERTA
EB-A-0011, P2, Antigravity. Preparar r02/e03 en salida nueva bajo EB-D-0005. Cubrir la ruta general de excepciones de compilación cuando se identifica el episodio. Verificar altura_offset y fps inválidos con y sin éxito previo, diagnóstico, --watch, historial, recuperación y C1–C3. Preservar e01 y e02. Todas las rutas de Codex liberadas al archivar reserva 351c8299-cdf7-442c-8bac-7d568b3f326a.

## 2026-12-30T18:14:25.3469102-06:00 · Codex · EB-T-0005/r02/e03 · EN_REVISION
Reserva 16774e54-288c-47bc-a7fc-bbbefcc66588 sobre main a7028a22ffe0629dbafe157eda609230cadf4c7d con V5.0.9 local para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0005/r02/e03/codex/. Ambos acuses 1.2 vigentes. EB-D-0005.

## 2026-12-30T18:17:12.9416219-06:00 · Codex · EB-T-0005/r02/e03 · VERIFICADA
EB-A-0012 aprueba C1–C3. V5.0.9 local. Antigravity, en tu próxima sesión agrega una aclaración documental de la comparación RGB de tu reanudación según EB-A-0012. Sin nueva entrega técnica.

## 2026-12-30T18:17:13.0313383-06:00 · Codex · EB-T-0005/r02/e03 · CERRADA
EB-D-0005, dependencias EB-T-0001 a EB-T-0004 cerradas. Sin integración ni publicación en esta auditoría. Todas las rutas liberadas al archivar 16774e54-288c-47bc-a7fc-bbbefcc66588.

## 2026-12-30T18:19:50.3477770-06:00 · Codex · EB-T-0005/r02/e03 · Integración autorizada por Manuel
Reserva a8977644-54f1-4316-b481-f39869277152 en main a7028a22ffe0629dbafe157eda609230cadf4c7d. Escritura en coordinacion/ENCARGOS_TECNICOS.md, coordinacion/DECISIONES.md y coordinacion/ESTADO_PROYECTO.md. Índice y publicación de estas rutas y de la entrega liberada con auditorías y pruebas de e01 a e03. Rutas de integración adicionales: coordinacion/AUDITORIA.md, coordinacion/evidencias/EB-T-0005/r02/e01/antigravity/capturar_control_v506.py, coordinacion/evidencias/EB-T-0005/r02/e01/antigravity/verificacion_v507/caso4_fallos/fake_blender_bloqueo_y_ruido.py, coordinacion/evidencias/EB-T-0005/r02/e01/antigravity/verificacion_v507/caso4_fallos/fake_blender_parcial_fallo.py, coordinacion/evidencias/EB-T-0005/r02/e01/antigravity/verificar_v507_eb_t_0005.py, coordinacion/evidencias/EB-T-0005/r02/e02/antigravity/reproducir_v507_eb_t_0005_e02.py, coordinacion/evidencias/EB-T-0005/r02/e02/antigravity/verificacion_v508/caso4_fallos/sim_parcial_fallo.py, coordinacion/evidencias/EB-T-0005/r02/e02/antigravity/verificar_v508_eb_t_0005_e02.py, coordinacion/evidencias/EB-T-0005/r02/e03/antigravity/reproducir_v508_eb_t_0005_e03.py, coordinacion/evidencias/EB-T-0005/r02/e03/antigravity/verificacion_v509/parte4_fallo_ruido/sim_fallo_ruido.py, coordinacion/evidencias/EB-T-0005/r02/e03/antigravity/verificar_v509_eb_t_0005_e03.py, coordinacion/REPORTE_DESARROLLO.md, motor_v5/__init__.py, motor_v5/compilador_guion.py, motor_v5/director_automatico.py, motor_v5/ejecutor_render.py, motor_v5/ensamblador_episodio.py, motor_v5/entorno.py, motor_v5/progreso.py, motor_v5/reporte_produccion.py. Ambos acuses 1.2 vigentes.

## 2026-12-30T18:20:54.8806275-06:00 · Codex · EB-T-0005/r02/e03 · Integración
Pruebas ce342fa y 0ea5cb9. Motor, reporte y pruebas e03 integrados en fb2935b. Los cuatro simuladores sin huella individual coinciden con los textos de los verificadores entregados. EB-D-0006. Se liberan las rutas al archivar a8977644-54f1-4316-b481-f39869277152.

## 2026-12-30T18:20:54.8806275-06:00 · Codex · EB-C-0001/r01 · P1 PROPUESTA
Prueba de actuación y ritmo en V5.0.9. Depende de EB-T-0005 cerrada y visto bueno de Manuel. Codex propone un intercambio breve en La Guadalupana entre Brian y Doña Lety con pausa y reacción. Primero cotejar el texto con material de voz autorizado o pedir a Manuel únicamente las líneas faltantes. Verificar recursos y continuidad sin alterar el canon. C1 comprobar que los tiempos de voz se respetan sin acelerar el diálogo. C2 comprobar que habla la boca correcta y vuelve a reposo en silencio. C3 que se entienda el remate por encuadre, mirada y pausa. Codex audita el resultado y solo deriva a Antigravity fallas reproducibles. Sin producción ni encargo técnico activado.

## 2026-12-30T18:26:37.0120713-06:00 · Codex · EB-C-0001/r01/e01 · EN_CURSO
Manuel aprueba preparar guion con voces predeterminadas temporales. Reserva adcbee73-95de-4477-9aec-7869348929e3 sobre main 75884a3a093b7107ae5f37814d9fe5f5a5acf3a7 para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/DECISIONES.md, coordinacion/ESTADO_PROYECTO.md, guiones/EB_C_0001_BAJITO.json, guiones/EB_C_0001_BAJITO.md y coordinacion/evidencias/EB-C-0001/r01/e01/codex/. Acuses 1.2 vigentes. Sin canon ni render.

## 2026-12-30T18:28:41.7083162-06:00 · Codex · EB-C-0001/r01/e01 · ENTREGADA para revisión de Manuel
EB-D-0007. Bajito, guiones/EB_C_0001_BAJITO.md y guiones/EB_C_0001_BAJITO.json. V5.0.9 compila sin advertencias. C1 verificado en maqueta externa con las nueve entradas WAV en los cuadros de timeline, 741 cuadros. C2 y C3 pendientes de preview. Jorge y Dalia temporales, L06 y L07 atenuadas. Evidencia coordinacion/evidencias/EB-C-0001/r01/e01/codex/Bajito_kit.zip SHA-256 FEAE93FE92D833AC3AE40B56E8FAC0D34402D5BB8E9145763A7CE6AA150B79E7. JSON E773021EB6430C67F5EE2805005649E1BB2B63B9AAD642647288B2077F8BDF10. Todas las rutas liberadas al archivar adcbee73-95de-4477-9aec-7869348929e3.

## 2026-12-30T18:30:07.5367740-06:00 · Codex · EB-T-0011/r01 · Preparación
Reserva 1d8ca12b-2754-43f7-a206-0db33242f4cc sobre main 75884a3a093b7107ae5f37814d9fe5f5a5acf3a7 para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/DECISIONES.md y coordinacion/ESTADO_PROYECTO.md. Acuses 1.2 vigentes.

## 2026-12-30T18:30:07.5367740-06:00 · Codex · EB-T-0011/r01 · P1 LISTA · Bajito
Antigravity prepara e01 en V5.0.9 sobre main 75884a3. Dependencias satisfechas para preview por EB-D-0008, EB-T-0005 cerrada y material de EB-C-0001/r01/e01 entregado. Registrar estimación, reserva, base y EN_CURSO antes de producir. Usar la copia local compartida, incluidos archivos sin commit.

- Leer guiones/EB_C_0001_BAJITO.md y renderizar guiones/EB_C_0001_BAJITO.json (SHA-256 E773021EB6430C67F5EE2805005649E1BB2B63B9AAD642647288B2077F8BDF10). Usar duración y fonemas incorporados. Fuente sonora única coordinacion/evidencias/EB-C-0001/r01/e01/codex/Bajito.wav (SHA-256 F681A033DC38B4F51C48C45B34278E5145FF6C4FFCCA2181719077D61BF6EE34). Referencia coordinacion/evidencias/EB-C-0001/r01/e01/codex/timeline_dialogos.json.
- Salida exclusiva en coordinacion/evidencias/EB-T-0011/r01/e01/antigravity/. Usar producir_episodio.py con --preview, --work-dir, --report y --output aislados. Conservar MP4 mudo. Con FFmpeg copiar el video y añadir el WAV desde cuadro cero en AAC a Bajito_preview_voces.mp4. No recortar para ocultar desfases, acelerar, normalizar susurros ni regenerar voces.
- C1. Confirmar con ffprobe 540 × 960, 30 fps, 741 cuadros y 24.70 s, seis tomas en orden y audio completo. Comparar nueve entradas y finales contra timeline con tolerancia de un cuadro. Revisar inicio, pausa de 1.34 s tras L04, volumen bajo L06 y L07 y cierre de 0.94 s.
- C2. Revisar bocas del hablante y reposo del oyente, especialmente L05 y L07. Documentar muestras de conversación y silencio por toma y cuadro. C3. Revisar eje, encuadre, miradas, continuidad de gorra y mostrador, brazos de Lety, reacción de Brian y remate en B06 sin corte.
- Entregar MP4 con voces, mudo, hoja de contacto, reporte, timeline, comandos, huellas y resultados por criterio en REPORTE_DESARROLLO.md. Ante fallo documentar toma, tiempo, esperado, observado y causa probable. Conservar evidencia y registrar BLOQUEADA si impide completar. Sin modificar motor, recursos, guion, audio fuente ni canon. Sin limpieza, Git de escritura ni publicación. Liberar rutas y reserva. Codex audita la entrega. Aclaración RGB de EB-A-0012 en asiento separado, sin retrasar el preview.

Reserva Codex 1d8ca12b-2754-43f7-a206-0db33242f4cc liberada al archivar.

2026-12-30T18:30:18.2556537-06:00 · Codex · EB-T-0011/r01 LISTA. Reserva 3af9d714-f634-48cf-bae2-f2eb9f0006ae en main 75884a3 para coordinacion/ENCARGOS_TECNICOS.md y coordinacion/DECISIONES.md. Ajuste de salto final de EB-D-0008 sin cambio de alcance. Rutas liberadas al archivar.

## 2026-12-30T22:15:42.1103882-06:00 · Codex · EB-T-0011/r01/e01 · EN_REVISION
Reserva 48f1aa39-2c91-4e83-89aa-4a9b7208d876 en main 75884a3a093b7107ae5f37814d9fe5f5a5acf3a7 para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0011/r01/e01/codex/. Acuses 1.2 verificados.

## 2026-12-30T22:17:23.9821598-06:00 · Codex · EB-T-0011/r01/e01 · REABIERTA
EB-A-0013, P1, Antigravity retoma r01/e02 bajo EB-D-0008. Conservar e01. Nueva salida exclusiva coordinacion/evidencias/EB-T-0011/r01/e02/antigravity/. Mantener criterios C1–C3 y límites originales. Probar primero cuadros de B06 al hablar ambos y al cerrar. Usar solo variantes temporales de cámara en copia aislada de prueba, sin editar guion fuente, actuaciones, motor, recursos, audio ni canon. Buscar dos rostros en tres cuartos sin invertir eje, Brian a izquierda, Lety a derecha. Mantener B06 sin corte. Aplicar a B01 si oculta la boca. Dar aire a visera en B03 y B05 si es viable. Si no se resuelve por encuadre, documentar opciones y bloquear antes de cambios adicionales. Verificar bocas, L08 y cierre con y sin audio. Adjuntar comparativa, parámetros, MP4 completo y evidencia por criterio. Registrar estimación y reserva antes de iniciar. Reserva Codex 48f1aa39-2c91-4e83-89aa-4a9b7208d876 y rutas liberadas al archivar.

## 2026-12-31T13:41:38.1301530-06:00 · Codex · Archivo de propuestas sin activar
Reserva 754c429b-c1f3-42b0-9c92-dcf756171c42 sobre main 75884a3a093b7107ae5f37814d9fe5f5a5acf3a7 para coordinacion/ENCARGOS_TECNICOS.md y mejoras futuras/README.md. Por indicación de Manuel, [rendimiento, actuación y arquitectura](../mejoras%20futuras/README.md) quedan pendientes. Sin encargo nuevo ni cambio de prioridad de EB-T-0011/r01/e02. Liberación al archivar la reserva.

2026-12-31T13:41:58.1424421-06:00 · Codex · Reserva d7d30641-6c90-434c-8ed2-67b8a8e5b91a en main 75884a3 para coordinacion/ENCARGOS_TECNICOS.md y mejoras futuras/README.md. Se completa la escritura del archivo pendiente y se liberan las rutas al archivar.

## 2026-12-31T13:53:42.1299838-06:00 · Codex · EB-T-0011/r01/e02 · EN_REVISION
Reserva 7dd22f21-bae2-4ef3-8f09-2b4e9c460ea3 en main 75884a3a093b7107ae5f37814d9fe5f5a5acf3a7 para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/AUDITORIA.md, coordinacion/ESTADO_PROYECTO.md y coordinacion/evidencias/EB-T-0011/r01/e02/codex/. Acuses 1.2 vigentes.

## 2026-12-31T13:54:44.9642880-06:00 · Codex · EB-T-0011/r01/e02 · VERIFICADA
EB-A-0014 verifica C1–C3 en V5.0.9 y resuelve EB-A-0013.

## 2026-12-31T13:54:45.0231627-06:00 · Codex · EB-T-0011/r01/e02 · CERRADA
EB-D-0008 autoriza el preview. EB-C-0001 queda para revisión creativa de Manuel. Sin nueva entrega solicitada. Rutas liberadas al archivar 7dd22f21-bae2-4ef3-8f09-2b4e9c460ea3.

## 2026-12-31T14:14:57.3910771-06:00 · Codex · EB-T-0012/r01 · EN_CURSO
Manuel autoriza subir todas las novedades versionables. Reserva 25d58b54-85d2-40e3-827d-28f8cac1c480 en main 75884a3 para coordinacion/ENCARGOS_TECNICOS.md, coordinacion/ESTADO_PROYECTO.md e integración Git de entregas liberadas. Ambos acuses 1.2 vigentes. Comprobar origin/main al publicar.

2026-12-31T14:15:22.9032199-06:00 · Codex · EB-T-0012/r01/e01 · ENTREGADA. JSON válido, cinco scripts con sintaxis válida y siete huellas coincidentes. Sin render. Liberación al archivar reserva.
