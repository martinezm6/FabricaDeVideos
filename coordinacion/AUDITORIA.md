# Auditoría · Codex
## EB-A-0001 · EB-T-0002/r01 · Hallazgo previo
2026-12-29 CDMX · Codex · V5.0.0 · Sin entrega correctiva. La propuesta permanece pendiente.
- T06_DESPERTAR_SALON, interior_salon_clases. En validacion_T_episodio_largo.mp4 a 00:46 el fotograma inspeccionado muestra la espalda de Brian. Se esperaba leer su reacción. Se pierde el remate al salir del sueño.
- El guion pide reacción. El informe recomienda angulo_yaw 3.14. En la ruta de fotografía revisada no se encontró lectura directa del campo. Falta rastrear el parámetro y comprobar la solución en imagen.
- T09_CANCHA_RETA a 01:10 muestra al grupo sin pared al frente. La corrección de Antigravity requiere revisión de toda la toma. No se reprodujo el render.
- SHA-256 del video 2209154A3FB41E7ECBC3190A854B46AD05EB77CEF2C81683639EF90B581670A5
- motor_v5/director_fotografia.py B6ABDAB8E2E924550788377F0079F1ACC0F5EF4AEB9DD306C09F54614816E8CB
- guiones/EP_PRUEBA_T_EPISODIO_LARGO.json 98B7E624A4024E9D6DFB71F643582DDBE35F508B3A310C0208B322540E3C961F

## Formato de dictamen
Fecha ISO y autor · EB-A-NNNN · ID/rNN/eNN y evento AG · versión y hashes · entorno, toma, recurso y pasos · esperado, observado e impacto · C1… pasa, falla o pendiente con evidencia · regresión · estado · decisión y siguiente responsable.

## EB-A-0002 · EB-T-0001/r01/e01 · Codex · 2026-12-29T23:23:59.6632873-06:00
EN_REVISION · Reserva 698072f2-454b-4787-b2a8-253e1b3f810b para AUDITORIA.md, ENCARGOS_TECNICOS.md y ESTADO_PROYECTO.md. Entrega AG-e906c9e3-cb5e-4f44-a854-73e55c172ec3. SHA-256 de REPORTE_DESARROLLO.md al corte 7E63E4DA0FE96990E8E7F1C0195E0A8F6E757BF9C3C48C66D0790834ABB7560D.
- C1 PASA. Raíz y protocolo 1.0 coinciden. Antigravity declara lectura manual, sin espacio de trabajo activo. La carga automática en un chat nuevo queda sin probar y fuera del criterio.
- C2 PASA. EN_CURSO y ENTREGADA en la misma sesión, roles y relevo correctos. V5.0.0 comprobada en motor_v5/__init__.py. La versión del cliente no era visible para esa sesión.
- C3 PASA. ANTIGRAVITY.lock.156b0550-a6df-4f47-a691-2e8e3ca99595.fin coincide con la sesión y no hay bloqueo activo. Coinciden las huellas de producir_episodio.py, motor_v5/__init__.py, protocolo y encargos. Desde la reserva solo figuraban modificados el reporte y la reserva archivada. Antigravity declara cero ejecuciones. Las fechas y huellas no prueban por sí solas la ausencia de procesos.
- Observación. La guía global el-brian-produccion enumera --clean-temp como opción. No encontré una orden de ejecutarlo automáticamente. Conviene enlazar el protocolo en una revisión futura. No se cambió esa guía.

VERIFICADA → CERRADA · EB-D-0001. Alcance documental. Se liberan las tres rutas al concluir el asiento y archivar la reserva.

## EB-A-0003 · 2026-12-29T23:45:53.1079707-06:00 · Codex · Autocarga aceptada
Reserva a891c1ae-013d-40ea-b06b-d318e3f9f5c7 para AUDITORIA.md, DECISIONES.md, ENCARGOS_TECNICOS.md y ESTADO_PROYECTO.md en coordinacion/. Base V5.0.0, protocolo 1.0.
AG-2ae8c13b-e81d-475c-a187-e31272d223ba reporta que AGENTS.md y GEMINI.md llegaron completos antes de la lectura manual en un chat nuevo con fabrica-videos activo. Comprobé las dos huellas, el corte de coordinación leído y el archivo de reserva 0fca940e-08ff-4dd0-b6f7-30f0f190efde.fin. Sin bloqueo activo. El contexto interno lo observó Antigravity. SHA-256 del reporte EB7C470681DCDB14315272D9A4A49B1AD13CB9F7261E681B4B74AC21F2B9A1A9.
Condición de EB-D-0002 satisfecha. La cámara sigue pendiente de implementación y auditoría. Liberación de las cuatro rutas al archivar esta reserva.

## EB-A-0004 · EB-T-0002/r01/e01 · 2026-12-30T00:05:35.7485098-06:00 · Codex
EN_REVISION · Reserva 02479cb9-9e7a-44ac-bd85-515fc9461646 en coordinacion/ para AUDITORIA.md, ENCARGOS_TECNICOS.md y ESTADO_PROYECTO.md. EB-D-0002. Entrega AG-845343c3-d31b-490a-993d-c2bddcc4da41, V5.0.1. SHA-256 del reporte 65F6F4C0D5EBBE7CBDC0C7F0D74A13960B63ECA8C8BFB99D743941A66AE1AE7F.
- Coinciden las nueve huellas del código y documentación modificados, guion y MP4 T originales y ambos clips con el asiento de entrega. Evidencia en [e01](evidencias/EB-T-0002/r01/e01/antigravity/).
- C1 PASA. Revisé esquema, guía, validación, cálculo y aplicación del ángulo en radianes. Ejecuté en memoria las funciones aisladas de normalización y orientación con alumno sintético a 3.0528. Null y preset de texto resuelven 3.0528. Cero, 3.14 y ±1.57 conservan su valor base. El control PNG a cero muestra la espalda y a 3.14 muestra la cara. La recuperación puede ajustar el ángulo base. Las pruebas de rechazo y compilación completa son las reportadas por Antigravity.
- C2 PASA. Frente al defecto de EB-A-0001 en 00:46, T06 automática muestra ojos, rostro y gesto al despertar, incluida la gota. A los 4 s se lee la reacción. El plano aislado no acredita el contraplano con la maestra. El gesto del brazo alcanza el borde derecho y el pupitre se distingue poco.
- C3 PASA. T09 conserva a Mike, Brian y El Güero de izquierda a derecha sin bloqueo del edificio. Mucho espacio vacío superior. Probar composición más cerrada en futuras tomas sin perder eje. 270 cuadros nominales más 7 de entrada para salida_flashback según timeline.
- FFprobe y FFmpeg locales. Decodifiqué 240 y 277 cuadros, 540 × 960 a 30 fps sin audio. Revisé mosaicos de todos los cuadros y muestras mayores a 2 fps. Sin repetir Blender, producción final ni montaje completo. Observaciones de composición sin bloqueo.
VERIFICADA → CERRADA para esta entrega. Sin aprobación de canon. Rutas liberadas al archivar la reserva.

## EB-A-0005 · EB-T-0003/r01/e01 · REABIERTA · 2026-12-30T11:28:53.4777053-06:00 · Codex
AG-b460dfeb-7597-443d-9190-8b2df4ef509d sobre V5.0.2, revisada en V5.0.3 conjunta. Base main d9d5bc0 y seis módulos locales con huellas presentes en el reporte. Ambos acuses 1.2 presentes al revisar. EB-D-0003. Pruebas conjuntas en [codex](evidencias/EB-T-0004/r01/e01/codex/pruebas.txt), Python -B y FFmpeg desde la raíz, sin lanzar Blender. El guion de reproducción usa una carpeta nueva de un solo uso.
- C1 PASA en las pruebas aportadas. Comparé por cuadro RGB reanudada y referencia limpia (90/90) y huérfanos frente a pijama (90/90). La interrupción en vivo fue ejecutada por Antigravity. No la repetí.
- C2 FALLA en invalidación incompleta. Los casos de vestuario (90/90) y tiempos externos (111/111) coinciden con sus referencias, con 1 y 2 aciertos respectivamente. En gestor_cache.py, preparar_frames_dir ignora errores de rmtree y escribe metadatos nuevos. Simulé que la carpeta no se eliminó al cambiar el hash old a new en A02. Se informó purga exitosa, quedó frame_0001.png anterior válido de 540 × 960 con hash nuevo en frames_meta.json (codex/locktest). Riesgo de reuso en ejecutor_render.py al reanudar. No se renderizó ese caso. Exigir aislamiento nuevo o fallo explícito antes de reasignar metadatos. Probar retirada parcial y reintento limpio.
- Otra dependencia omitida en entorno.py. Al simular un digest distinto de personajes/build_lineup.py usado por estudio_showcase.py para Kevin y Brian, compute_engine_fingerprint siguió en c1b4e493f29cef74. Cubrir las dependencias visuales reales y comprobar que se invalida la toma afectada sin perder reutilización independiente. La prueba simula la huella, no modifica modelos.

## EB-A-0006 · EB-T-0004/r01/e01 · REABIERTA · 2026-12-30T11:28:53.4777053-06:00 · Codex
AG-d08fe40c-53b1-4731-bd55-64c1793dca62 · V5.0.3 · mismo entorno y autorización. Evidencias relativas a coordinacion/evidencias/EB-T-0004/r01/e01/codex/. SHA-256 del reporte de desarrollo BBDC5640D968D1503548A90C57F549722B566FD8157B5D96C1C3F7AB7562510F.
- C1 FALLA. Referencia de Antigravity vigente idéntica en 60/60 cuadros. En copias de work_v1_snapshot, valid ensambló Kevin y Brian, stale rechazó cambio de guion y swap rechazó sustitución con huella. En nosha sustituí A02 por A01 y quité solo meta.mp4_sha256 de A02. validar_clip_ensamblado acepta la huella calculada del sustituto. nosha/report.json da ok=true y nosha/out.mp4 muestra dos veces a Kevin en 0.5 y 1.5 s. Esperado rechazo sin publicar salida. Exigir huella registrada válida y coincidente antes de reusar o ensamblar. Ensayar ausencia, valor vacío, discrepancia y control vigente.
- C2 PASA. Conservo el reporte A02 anterior exitoso en copia. Simulé salida 0 sin nuevo reporte mediante fake_blender_silent_zero.bat. silent/report.json identifica run_20261230_112753_e1a4addf y MISSING_OR_STALE_SHOT_REPORT sin MP4. El fallo con salida 1 fue reportado por Antigravity.
- Sin integración Git ni publicación. Repetir en e02 ambos conjuntos y conservar e01. Sin autorización para EB-T-0005.

## EB-A-0007 · EB-T-0003/r01/e02 · REABIERTA · 2026-12-30T11:57:29.4110737-06:00 · Codex
AG-ed2e115a-b2ba-4b86-8a83-3210f31baac6 V5.0.4 revisada en V5.0.5 conjunta, main d9d5bc0 más cambios locales. EB-D-0003. Acuses 1.2 vigentes. [Pruebas de ambos encargos](evidencias/EB-T-0004/r01/e02/codex/pruebas.txt) con Python embebido -B, desde raíz en carpeta nueva de un solo uso. Reporte SHA-256 87B76BAA7E56B964958E1B4C59F219AAC825F444998DD7577C916F72A789EE2C. Coinciden 12 huellas de evidencia e02 y las de los seis módulos locales con registros del lote.
- C1 PASA. FFmpeg, comparación de cuadros RGB por orden contra referencias de Antigravity. Reanudación 90/90, huérfanos 90/90, pijama bajo bloqueo 30/30 y reintento uniforme 30/30. No repetí el corte en vivo ni Blender. En copia propia mantuve abierto frame_0001.png en Windows. El motor conservó el bloqueado y aisló la salida limpia. Con doble bloqueo simulado devolvió FRAME_DIR_PURGE_FAILED.
- C2 PARCIAL. Vestuario 90/90 y tiempos externos 111/111 iguales a referencias. Simular cambio de huella de build_lineup.py afecta solo a V02_BRIAN, build_nuevos_5.py solo a V01_CHEPE y rig_vivo.py a ambas. Defectos de EB-A-0005 corregidos.
- C2 FALLA para fx_comedia. Compilé R y T sin render. compilador_guion.py:825 emite fx_comedia y ejecutor_efectos.py:100 lo consume. entorno.py:407 consulta efectos o efectos_comedia. Falta personajes/fx_comedia.py en R05, T05, T06 y T21. En T06_DESPERTAR_SALON con gota_sudor, simulando digest distinto solo de ese módulo, huella adcaf5d484d6fe5b y hash de toma 91fae2d2b33c427e7f9595e3 permanecen iguales (240 cuadros, handles cero, continuidad vacía). Control build_lineup.py cambia el hash a 66d0f07b2284a6c56fc3331f. Riesgo de reutilizar efecto viejo. No cambié el módulo ni observé un render incorrecto.
- Aceptación e03. Usar campos compilados reales, comprobar también efectos_temporales frente a fx_narrativos.py. Simular cambios de módulo con y sin efecto, invalidar afectadas, conservar independientes y demostrar rechazo del clip obsoleto con el nuevo hash. Repetir controles conjuntos de e02.

## EB-A-0008 · EB-T-0004/r01/e02 · 2026-12-30T11:57:29.4110737-06:00 · Codex
AG-ccb84a44-2fe3-408d-92f8-1414f8603d6c V5.0.5. Mismo entorno y rutas. En copias de work_v1_snapshot se ejecutó el flujo de ensamblado del director y fallos simulados con los dos BAT revisados.
- C1 PASA. stale rechazó A02 modificada. nosha y empty devolvieron MISSING_CLIP_CHECKSUM, bad INVALID_CLIP_CHECKSUM, swap CLIP_CHECKSUM_MISMATCH. Ninguno creó salida. valid produjo 60 cuadros idénticos a la base. El ensamblado actualizado de Antigravity también coincidió en 60/60 con referencia limpia.
- C2 PASA. silent y crash con salidas 0 y 1 sin reporte nuevo conservaron el fallo MISSING_OR_STALE_SHOT_REPORT en ejecuciones 990ca642 y 9889ac28, sin MP4. Evidencia en cada report.json bajo codex/.
VERIFICADA → CERRADA para esta entrega por EB-D-0003. La vigencia depende de la huella calculada por EB-T-0003. Verificar regresión al corregirla. Sin integrar ni publicar el lote con archivos compartidos hasta resolver EB-A-0007.

## EB-A-0009 · EB-T-0003/r01/e03 · 2026-12-30T16:55:08.6709868-06:00 · Codex
Entrega AG-25266335-7ac3-41e3-9e82-47f6e02090e4, V5.0.6 local sobre main 5d3939d. EB-D-0003. Acuses 1.2 de ambos roles vigentes. Coinciden las huellas de entorno.py, __init__.py y ocho evidencias. SHA-256 del reporte 49BA2945D72903E6B7207B7A876CB9D1946C9123CC8C6CDBCBE4791BA9DE328D.
- C1 PASA. Comparación RGB en orden con FFmpeg sobre renders de Antigravity. Reanudación y huérfanos 90/90 cada uno, bloqueo y reintento 30/30 cada uno. Probé bloqueo de un PNG en Windows con aislamiento correcto y doble fallo simulado con FRAME_DIR_PURGE_FAILED. No repetí Blender ni el corte en vivo.
- C2 PASA. Compilé R, T y el caso FX. Comprobé siete grupos de dependencias en las 30 tomas. fx_comedia.py ahora cubre R05, T05, T06 y T21. Al simular por separado cambios en las huellas de fx_comedia.py y fx_narrativos.py en copias, el ensamblador rechazó solo FX02 y FX03 respectivamente con STALE_SHOT_CLIP y sin MP4. Los reportes de reanudación de Antigravity indican dos aciertos y una invalidación cada uno. Comparé los dos resultados con su base, 90/90 cada uno. Vestuario 90/90 y tiempos externos 111/111. EB-A-0007 resuelta.
- EB-T-0004 sin regresión detectada. Ensamblado de referencia 60/60. Repetí control vigente, guion obsoleto, sustitución de clip, huella ausente, vacía e inválida y fallos sin reporte con salidas 0 y 1. Solo el control válido exportó. Nueve comparaciones, 681 cuadros coincidentes. Alcance preview, sin producción final.
- [Pruebas](evidencias/EB-T-0003/r01/e03/codex/pruebas.txt) y [resultados](evidencias/EB-T-0003/r01/e03/codex/resultados.txt) locales. Python embebido -B desde raíz, usar carpeta de salida nueva al repetir.
VERIFICADA → CERRADA. Se conserva el cierre de EB-T-0004. Sin cambios de canon.
