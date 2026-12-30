# GUÍA DE CHISTES DE CORTE (CUTAWAYS) v4.0 — "EL BRIAN"

> **Módulo:** `personajes/cutaways_comedia.py` (basado en `universos_temporales.RealidadTemporal` + `escenarios_v4.py` + `estilos_narrativos.py`).

---

## 1. Qué es un Chiste de Corte en El Brian
Es una interrupción repentina de la escena principal (de **1 a 20+ segundos**) para mostrar una escena absurda, contradictoria, imaginaria, de otra época o de otro estilo visual — y **regresar exactamente al mismo segundo narrativo** sin que quede ningún resto de vestuario, prop, escenario o filtro.

## 2. Cómo Pedirlo desde un Guion (sin Python ni Blender)
Dentro de una toma o entre dos tomas en el guion declarativo (`GUIA_GUIONES_V4.md`), basta añadir el bloque `cutaway`:

```json
{
  "id": "CW_01",
  "tipo": "cutaway",
  "disparador_dialogo": "Brian: 'Mi papá es el hombre más serio de la colonia.'",
  "duracion_segundos": 4.5,
  "escenario": "azotea",
  "estilo": "REALIDAD",
  "transicion_entrada": "corte_abrupto_comico",
  "transicion_salida": "corte_abrupto_comico",
  "personajes": ["DonRicardo"],
  "vestuario": {"DonRicardo": "pijama"},
  "acciones": [{"personaje": "DonRicardo", "accion": "discutir_manos"}],
  "consecuencia_persistente": false
}
```

## 3. Reglas Técnicas Garantizadas
1. **Regreso 100% limpio:** `CutawayComedia` restaura posición, ropa, cámara, iluminación, compositor y elimina el escenario temporal automáticamente (incluso si ocurre un error interno).
2. **Anidable:** Puedes meter un cutaway dentro de un sueño retro o dentro de un recuerdo incierto.
3. **Continuidad segura:** Lo ocurrido en un cutaway **nunca** altera `universo_canon.json` ni `CONTINUIDAD_EPISODIOS.json` salvo que el guion declare explícitamente `"consecuencia_persistente": true`.
4. **Validado visualmente en:** [validacion_N_cutaways.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_N_cutaways.mp4) (5 cutaways distintos con 0 objetos/ropa residuales al regresar).
