# Fase 5 · Panel local de El Brian

En Windows con Node.js 24.14, ejecuta Iniciar.cmd y abre http://127.0.0.1:41753/ en el navegador. La cola inicia en pausa. Usa Ctrl+C en la terminal para detener el servidor.

El panel simula encargos y aprobaciones en SQLite dentro de motor/ensayo-panel. Consumo presenta totales históricos de LAB-4002 y LAB-4003. Los controles usan procesos locales de simulación.

Desde esta carpeta, ejecuta node verificar.cjs para probar creación, aprobación, bloqueo, recuperación y pausa en el puerto 41754 con datos independientes.
