# El Brian · Fase 7

Con Node.js 24, abre Iniciar.cmd si el servidor está apagado. Visita http://127.0.0.1:41757/ en esta computadora. Evita iniciar otra instancia mientras el panel responda.

Producción consulta cada 15 segundos los registros del proyecto y compara huellas de archivos. Detener monitor y cola pausa la supervisión local. Cerrar la pestaña deja el servidor activo. El historial de cambios se guarda en seguimiento.jsonl en el laboratorio.

La coincidencia de huellas verifica integridad. La auditoría del comportamiento del motor corresponde al chat de producción. El acuse de recepcion.cjs es local y manual. Su ejecución puede consumir cuota de Codex. El monitor por sí solo no activa modelos, cambia estados oficiales ni asigna trabajo a Antigravity.

Laboratorio usa encargos ficticios. Para repetir las pruebas locales desde esta carpeta ejecuta por separado node verificar.cjs y node probar-monitor.cjs. Conserva los acuses y marcadores .fin para evitar solicitudes duplicadas. Excluye registros, bases locales, acuses y réplicas de cualquier publicación.

## Ciclo aislado de dos entregas

El alcance es un inventario ficticio con suma verificable. No usa encargos oficiales. La primera entrega introduce un error controlado. La revisión calcula el resultado y la corrección recibe únicamente una indicación construida con datos validados. Se permiten dos entregas y dos dictámenes como máximo.

- `node --test probar-ciclo.cjs probar-agentes.cjs` prueba el flujo sin modelos con un perfil temporal y ejecutables simulados.
- `node ciclo.cjs` reproduce una vez los archivos privados de ../fase4b/continuo. Requiere las respuestas originales disponibles en esta máquina. No intenta invocar modelos si faltan. El registro local queda en ciclo-archivo.local/eventos.jsonl. El historial anterior mezcló LAB-4003 y LAB-4002 en el cierre. La reproducción reconstruye las transiciones a partir de solicitudes, entregas y revisiones sin cambiar el original.
- agentes.cjs contiene los adaptadores para LAB-7002. No están instalados en el sidecar ni conectados al panel. El inicio exige una función de verificación externa que debe acreditar proyecto, cuota incluida y ausencia de excedentes y claves en ambos servicios. Falta una fuente confiable para esa función. Ejecutar el archivo directamente se bloquea. Nunca usar la simulación como autorización real.
- La existencia de la carpeta de cada corrida impide repetirla incluso ante una interrupción. Conservarla y revisar la última transición antes de decidir sobre otro encargo. EMERGENCIA detiene los pasos siguientes, sin cancelar llamadas ya enviadas.
- Las pruebas no demuestran la facturación, la disponibilidad de modelos en vivo ni la calidad del motor. El panel de producción sigue en lectura y no inicia estos ensayos.

### Resultado del ensayo LAB-7002

El 30 de diciembre de 2026 el ciclo en vivo pasó de LISTA a CERRADA en 12.397 segundos. Flash Lite entregó los valores 6, 13 y 24 con un total deliberadamente incorrecto de 0. Codex reabrió el encargo. La segunda entrega sumó 43 y una segunda sesión de Codex la verificó. Las diez transiciones se completaron sin intervención tras el arranque.

Antes de iniciar se verificaron manualmente la cuota y los excedentes. Se restauró la configuración del puente al terminar. La publicación conserva los adaptadores de ese ensayo y pruebas con datos ficticios. Excluye las autorizaciones temporales, los lanzadores locales y las conversaciones. La operación permanente sigue pendiente.
