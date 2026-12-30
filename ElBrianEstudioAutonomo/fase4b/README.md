# Fase 4B · Auditor desatendido

Ejecuta **node verificar.cjs** desde esta carpeta para comprobar localmente las cuatro entregas, sus dictámenes y los veinte eventos. Requiere Node.js 24. Los registros omiten identificadores de conversaciones y proyectos.

LAB-4002 requirió reanudar el auditor después de admitir un bloque JSON en Markdown. LAB-4003 completó el ciclo continuo. Ambos recibieron la misma primera entrega con un total erróneo deliberado.

## Incidencia histórica

En LAB-4003 los eventos 9 y 10 quedaron etiquetados como LAB-4002 por una constante del auditor. Sus huellas corresponden a la entrega e02 de LAB-4003 y coinciden con revision2.json. El verificador comprueba esta excepción en el historial conservado. El código publicado toma el ID del evento en revisión y valida la entrega antes de cerrar.

## Ejecución experimental

ciclo.ps1 es la versión adaptada para PowerShell 7 del ensayo continuo LAB-4003. Requiere el puente original de fase 1 instalado, Codex CLI con ChatGPT Plus y el parámetro -Proyecto con el UUID del proyecto aislado del sidecar. Verifica permisos, cuotas y facturación antes de ejecutarlo. Cambia temporalmente el comando del puente, consume cuota real y guarda resultados en run-*. El ensayo admite dos entregas y espera una reapertura seguida de una verificación. La adaptación de publicación se comprobó localmente con evidencia archivada.
