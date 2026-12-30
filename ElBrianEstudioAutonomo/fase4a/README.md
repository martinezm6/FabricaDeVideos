# Fase 4A · LAB-4001

Codex auditó dos entregas reales de Gemini 3.5 Flash Lite. El primer encargo pidió deliberadamente un total de cero. El puente recibió el dictamen de reapertura y envió el segundo encargo. Codex verificó la suma de 30 y registró el cierre.

La carpeta evidencias conserva las solicitudes, respuestas, huellas SHA-256, dictámenes y diez eventos. Se omitieron los identificadores locales de proyecto y conversación.

## Revisión local

Desde esta carpeta ejecuta `node verificar.cjs` con Node.js 24. La revisión reproduce ambos dictámenes en un directorio temporal con los datos guardados.

## Componentes experimentales

El puente requiere el entorno de un sidecar de Antigravity, BRIAN_PROJECT_ID del proyecto aislado y un vencimiento en milisegundos Unix como primer argumento. Ejecutarlo en ese contexto puede consumir cuota. Usa una carpeta nueva por ensayo. Codex ejecutó auditar.cjs con el número de entrega como argumento y asentó el cierre por separado. La activación desatendida del auditor corresponde a la fase 4B.
