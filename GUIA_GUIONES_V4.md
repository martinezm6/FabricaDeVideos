# GUÍA DE FORMATO DE GUIONES DE PRODUCCIÓN v4.0 — "EL BRIAN"

> **Validador automático:** `personajes/guion_declarativo.py` (`validar_guion_json`).  
> **Índice de IDs exactos:** [RECURSOS_GUIONISTA.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/RECURSOS_GUIONISTA.json).

---

## 1. Estructura Completa de un Episodio JSON v4.0
Cualquier guionista (humano o IA) puede escribir un episodio completo sin conocer Python ni Blender:

```json
{
  "titulo": "La Inauguración del Bache #42",
  "numero_episodio": 1,
  "duracion_objetivo_s": 90,
  "tipo_continuidad": "CONTINUIDAD_PARCIAL",
  "tema_satirico": "Obras públicas cosméticas y oportunismo electoral",
  "modo_censura_subtitulos": "sin_censura",
  "consecuencias_permanentes": {
    "nivel_bache_principal": 2,
    "promesas_lic_trujillo_incumplidas": 15
  },
  "tomas": [
    {
      "id": "T01",
      "duracion_segundos": 5.5,
      "escenario": "inauguracion_obra",
      "estilo": "REALIDAD",
      "hora": "tarde",
      "clima": "despejado",
      "camara": "plano_abierto",
      "transicion_entrada": "corte_directo",
      "transicion_salida": "corte_abrupto_comico",
      "personajes": ["LicTrujillo", "ElBrian", "ElKevin"],
      "vestuario": {"ElBrian": "bryan_01", "ElKevin": "kevin_01"},
      "props": ["tijeras_gigantes", "carpeta"],
      "gags_fondo": ["GAG_05_BACHE_CRECIENTE", "GAG_09_DONA_CUBETAS"],
      "acciones": [
        {"personaje": "LicTrujillo", "accion": "discurso_politico", "intensidad": 1.2},
        {"personaje": "ElKevin", "accion": "desprecio_absoluto", "mirada": "LicTrujillo"}
      ],
      "dialogos": [
        {"hablante": "LicTrujillo", "t_ini": 0.2, "modo": "normal", "texto": "¡Hoy hacemos historia en San Judas!"},
        {"hablante": "ElKevin", "t_ini": 3.4, "modo": "normal", "texto": "Nomás le pintaron gis alrededor, no mames."}
      ],
      "pausas_comicas": [{"tipo": "silencio_post_remate", "duracion_s": 1.0}],
      "cuarta_pared": false,
      "cutaway": null,
      "instrucciones_especiales": []
    }
  ],
  "estado_final": "El bache sigue abierto y cuelgan lona de Segunda Etapa."
}
```

## 2. Reglas de Continuidad (`tipo_continuidad`)
- `AUTOCONCLUSIVO`: No modifica permanentemente el universo.
- `CONTINUIDAD_PARCIAL`: Solo conserva los cambios declarados en `consecuencias_permanentes`.
- `CONTINUIDAD_TOTAL`: Todos los acontecimientos principales afectan episodios posteriores.

## 3. Solicitar Recursos que Aún No Existen
Si una historia necesita un escenario, personaje o prop que todavía no figura en `RECURSOS_GUIONISTA.json`, basta activar `"permitir_recurso_nuevo": true` en la toma o listarlo en `"instrucciones_especiales"`. El validador aprobará el borrador y devolverá la lista exacta en `recursos_nuevos_requeridos` para construirlo antes del render.
