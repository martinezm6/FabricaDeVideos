# El Brian · Estudio Autónomo V1

Laboratorio local para Windows y Node.js 24.14.0 con SQLite experimental. Ejecuta desde esta carpeta en PowerShell.

```powershell
node fase2/coordinador.cjs demo
node fase2/verificar.cjs
Push-Location fase3
node demo.cjs
Pop-Location
```

La fase 2 prueba cola, monitores, duplicados y recuperación. flash.jsonl contiene una respuesta reducida de la fase 1. La fase 3 genera eventos SQLite, registros y evidencias ficticias por ensayo. Los bloqueos son parte de las pruebas. Ambas fases usan simuladores locales.

## Puente experimental

La fase 1 incluye sondas para Codex y Antigravity Desktop. Para uso manual crea fase1/exchange y configura BRIAN_EXCHANGE con su ruta absoluta en el entorno del sidecar. Con el puente activo, node fase1/enlace.cjs comprueba una señal. El proceso termina tras tres señales o diez minutos.

flash-once.cjs requiere contexto del sidecar, BRIAN_PROJECT_ID y BRIAN_DEADLINE en milisegundos Unix. Al activarse inicia una conversación real que consume cuota. Verifica antes el plan, los excedentes y el aislamiento del proyecto. meta.cjs requiere BRIAN_TEST_ID.
