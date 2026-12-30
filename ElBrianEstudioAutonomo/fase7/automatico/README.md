# Fase 7 · Arranque de laboratorio

En Windows, con Antigravity abierto en Settings → Usage o Models, ejecuta desde esta carpeta con Node.js 24 y Codex CLI en PATH.

- `node control.cjs` actualiza las cuotas y devuelve los porcentajes restantes de cinco horas y semana. No envía encargos.
- `node arranque.cjs` verifica ambas cuentas, activa temporalmente el puente de laboratorio, repite la comprobación dentro del proceso de Antigravity y restaura el archivo original. Este diagnóstico no solicita inferencias.
- `node --test probar-*.cjs` ejecuta pruebas locales con datos ficticios.
- `node arranque.cjs LAB-7003` fue la ejecución real de una sola vez. Ya está cerrada en esta máquina. Conservar ciclo-vivo.local para impedir duplicados. En una instalación limpia esta orden consume cuota y requiere autorización.

El lanzador se ejecuta bajo demanda. No instala servicios ni programa recurrencias. Solo navega entre las dos vistas de Settings y solicita una actualización. Termina en Usage. No abre proyectos ni escribe en producción. Si falta la vista, si cambia el idioma o la interfaz, o si la lectura es incierta, se bloquea. No se deben inventar valores de autorización.

El control exige Google AI Pro, campo de API vacío, excedentes apagados y más del 10 % disponible en ambas ventanas. Exige ChatGPT Plus con sesión ChatGPT, saldo adicional cero, sin créditos y más de 10 % en ambas ventanas. El margen es una decisión conservadora del laboratorio. Estas señales comprueban configuración y cuota, sin acceso a facturas. Cada llamada de desarrollo o auditoría repite el control. La lectura no reserva cuota frente a otros procesos.

El proyecto del puente debe estar vacío y sin permisos. Solo se acepta la huella conocida del archivo original de este equipo. La parada de emergencia de Fase 7 bloquea los pasos siguientes y no cancela una solicitud ya enviada. Una reserva activa bloquea otra ejecución. Tras un cierre abrupto, el siguiente inicio pasados cinco minutos restaura el respaldo si coincide la huella temporal y se detiene sin reenviar. Un archivo ajeno o incompleto requiere revisión. No eliminar reservas ni registros para reintentar.

## Evidencia de LAB-7003

Arranque, verificaciones de cuenta, dos entregas de Gemini Flash Lite, dos revisiones de Codex y restauración en unos 29 segundos. El ciclo registró diez transiciones en 22.9 segundos. El primer total de 0 se corrigió a 43. Se comprobaron huellas y sesiones distintas. La prueba usa un inventario ficticio. El registro de eventos y los respaldos permanecen locales.
