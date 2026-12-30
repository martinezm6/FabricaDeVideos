# GUÍA DE TIMELINE PARA INTEGRACIÓN EXTERNA DE AUDIO Y FONEMAS — EL BRIAN V5.0

El motor visual V5.0 es **100% independiente** de los sistemas de voz, clonación, música y mezcla de audio:
- No modifica `voces_cast.json`, `generar_voz_chatterbox.py`, `preparacion_voces_v4.py` ni `assets/voces_ref/`.
- Todos los videos exportados por V5.0 llevan `-an` (`0` pistas de audio).
- Por cada episodio compilado se genera automáticamente `producciones/<episodio_id>/timeline_dialogos.json`.

---

## 1. Formato de `timeline_dialogos.json`

```json
{
  "version": "5.0.0",
  "episodio_id": "EP_EJEMPLO_V4_LA_TANDA",
  "fps": 30,
  "sin_audio": true,
  "duracion_total_segundos": 28.0,
  "frames_totales": 840,
  "total_dialogos": 6,
  "censura_subtitulos": "sin_censura",
  "interfaz_fonemas_externos": {
    "formato_esperado": [{"t_inicio_s": 0.0, "t_fin_s": 0.12, "forma": "A"}],
    "formas_validas": ["X", "A", "B", "C", "D", "E", "F", "G", "H"],
    "comportamiento_sin_fonemas": "boca_en_reposo_X"
  },
  "dialogos": [
    {
      "episodio_id": "EP_EJEMPLO_V4_LA_TANDA",
      "toma_id": "T01_AV_PLAN",
      "dialogo_id": "T01_AV_PLAN_D01",
      "personaje": "ElBrian",
      "texto_original": "Mira Kevin, con esta TANDA nos hacemos millonarios antes del viernes.",
      "intencion": "dialogo",
      "emocion": "neutral",
      "modo_interpretacion": "normal",
      "tiempo_local_inicio_s": 0.4,
      "tiempo_local_fin_s": 5.988,
      "tiempo_global_inicio_s": 0.4,
      "tiempo_global_fin_s": 5.988,
      "duracion_s": 5.588,
      "frame_local_inicio": 12,
      "frame_local_fin_excl": 180,
      "frame_inicial": 12,
      "frame_final": 179,
      "pausa_despues_s": 0.0,
      "interrumpe": false,
      "estado_duracion": "provisional",
      "fonemas_externos": null
    }
  ]
}
```

### Estados de duración (`estado_duracion`)
- `"provisional"`: calculada automáticamente (~13 caracteres/s ajustados por modo de entrega) cuando el guion no incluye duración ni archivo externo.
- `"explicita"`: definida manualmente en el campo `duracion_s` del guion JSON.
- `"definitiva"`: importada desde un archivo externo de duraciones medidas de clips reales.

---

## 2. Importar duraciones reales externas (cuando las voces estén listas)

Cuando el pipeline de voces externo genere los WAV definitivos, basta crear un mapa JSON `{dialogo_id: duracion_s}`:

```json
{
  "T01_AV_PLAN_D01": 4.12,
  "T01_AV_PLAN_D02": 4.65
}
```

Y ejecutar:

```powershell
python producir_episodio.py guiones/EP001.json --final --audio-durations duraciones_reales.json
```

El planificador (`planificador_timeline.recalcular_guion_con_duraciones_externas`) ajustará automáticamente los inicios, finales, duración de las tomas afectadas y volverá a renderizar **solo las tomas cuya caché haya cambiado**.

---

## 3. Inyectar fonemas externos (Rhubarb Lip Sync)

Cuando existan fonemas Rhubarb por diálogo, pueden adjuntarse en el campo `fonemas` de cada entrada de `dialogos`:

```json
"fonemas": [
  {"t_inicio_s": 0.00, "t_fin_s": 0.08, "forma": "A"},
  {"t_inicio_s": 0.08, "t_fin_s": 0.21, "forma": "D"},
  {"t_inicio_s": 0.21, "t_fin_s": 0.30, "forma": "X"}
]
```

`director_actuacion.py` lee automáticamente esas formas (`A`–`H` y `X`) y las envía a `rig_vivo.py` (`mouth_shape`). Si `fonemas` es `null`, las bocas permanecen limpiamente en reposo `"X"`.
