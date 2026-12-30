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
