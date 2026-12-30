# Fase 6 · Laboratorio local

Ejecuta Iniciar.cmd con Node 24 y abre http://127.0.0.1:41755/. Cola simulada con presupuesto de cero solicitudes a modelos. La vista de consumo es histórica. La parada de emergencia bloquea la siguiente transición y persiste al reiniciar. El límite es de 100 pasos por activación y tres entregas por revisión.

Ejecuta node verificar.cjs desde esta carpeta para probar concurrencia, parada, reinicios y recuperación en 41756. El ensayo daña únicamente su propia copia de prueba.

Para recuperar, detén el servidor del laboratorio y ejecuta node servidor.cjs --recuperar. Se selecciona la última copia íntegra en motor/ensayo-*/copias y se abre en otra carpeta. El puntero panel.local identifica la carpeta vigente. Comprueba el número de eventos recuperados. El respaldo se realiza al iniciar, tras acciones manuales y cada cinco pasos automáticos. Conserva las copias y las reservas pendientes para revisión.

Siguiente hito pendiente: Fase 7, integración controlada con producción.
