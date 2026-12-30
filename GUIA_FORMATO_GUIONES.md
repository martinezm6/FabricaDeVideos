# GUÍA DE FORMATO DECLARATIVO DE GUIONES JSON v3.0 — "El Brian"

> **Validador oficial:** `personajes/guion_declarativo.py` (`validar_guion_json`, `cargar_y_validar_guion`)
> **Objetivo:** Permitir al guionista diseñar episodios completos (cortos o largos) combinando estilos narrativos, realidades temporales, cámaras, vestuarios, actuaciones, efectos, HUDs y transiciones SIN escribir código Python.

## Estructura Oficial del Archivo JSON

```json
{
  "titulo": "El Examen del Siglo",
  "episodio_id": "EP_04",
  "semilla_global": 2026,
  "tomas": [
    {
      "id": "TOMA_01",
      "duracion_segundos": 5.5,
      "escenario": "COLONIA_CALLE_BRIAN",
      "hora": "atardecer",
      "clima": "despejado",
      "estilo": "SUENO_RETRO",
      "intensidad": 0.9,
      "realidad_temporal": "SUENO_BRIAN_01",
      "personajes": ["ElBrian", "ElKevin"],
      "vestuario": {
        "ElBrian": "pijama",
        "ElKevin": "jersey"
      },
      "props": {
        "ElBrian": "celular"
      },
      "camara": "seguimiento_lateral",
      "acciones": [
        {"personaje": "ElBrian", "accion": "CORRER_SIN_AVANZAR"},
        {"personaje": "ElKevin", "accion": "DESLIZARSE_SIN_CAMINAR"}
      ],
      "expresiones": {
        "ElBrian": "pupilas_reducidas"
      },
      "miradas": {
        "ElBrian": "ElKevin"
      },
      "efectos": ["FX_Question", "NIEBLA_SUAVE"],
      "hud": {
        "stats": [
          {"nombre": "Miedo", "valor": 140, "max": 100}
        ]
      },
      "transicion_entrada": "cerrar_ojos",
      "transicion_salida": "despertar_repentino",
      "continuidad": {"mantener_vestuario": false},
      "excepciones_visuales": ["DREAM_SURREAL_OK"],
      "dialogo_futuro": [
        {"personaje": "ElBrian", "texto": "¿Por qué no avanzo, Kevin?", "inicio_s": 1.2}
      ]
    }
  ]
}
```

## Referencias Rápidas de Identificadores Válidos
- **Personajes (24 humanos + 6 animales):** `ElBrian`, `ElKevin`, `ElMike`, `ElGuero`, `LaChayo`, `Ximena`, `ElSanti`, `Mama`, `DonRicardo`, `DonaLety`, `DonTono`, `TioRafa`, `SenoraPatricia`, `MaestraVero`, `LaValeria`, `LaYuli`, `DonaMeche`, `AbueLupita`, `DonChepe`, `TioBeto`, `DonBeto`, `ElFlaco`, `ElChuy`, `ElGuicho`, `Tyson_Pitbull`, `Princesa_Chihuahua`, `ElMicho`, `LaManchitas`, `ElSolovino`, `ElPrieto`.
- **Escenarios:** `COLONIA_CALLE_BRIAN`, `COLONIA_GUADALUPANA`, `COLONIA_CALLEJON`, `COLONIA_CANCHA`, `COLONIA_PLACITA`, `COLONIA_KIOSCO`, `interior_tortilleria`, `interior_casa_brian_sala_cocina`, `interior_la_guadalupana`, `interior_salon_clases`, `interior_habitacion_brian`, `interior_habitacion_ximena`, `interior_casa_kevin`, `interior_papeleria`, `interior_estetica_karen`, `interior_taller_bicicletas`, `mente_sala_control`, `mente_vacia`.
- **Estilos (21):** ver [CATALOGO_ESTILOS_NARRATIVOS.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_ESTILOS_NARRATIVOS.md).
- **Cámaras (57 totales):** 10 presets base (`camaras_preset.py`) + 7 variantes de encuadre + 40 cámaras especiales ([CATALOGO_CAMARAS_ESPECIALES.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_CAMARAS_ESPECIALES.md)).
- **Transiciones (29):** ver [CATALOGO_TRANSICIONES.md](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/CATALOGO_TRANSICIONES.md).
- **Vestuarios (9):** `base`, `uniforme_escolar` (Secundaria Diurna CDMX), `uniforme_conalep`, `jersey` (auto-equipo Liga MX), `pijama` (oculta mochilas/bolsas/gorra), `invierno`, `deportivo`, `fiesta`, `trabajo`.
- **Actuaciones (83 + 6 acciones de sueño):** las 17 emociones base + 16 actuaciones cinematográficas + 48 actuaciones narrativas v3.0 + `CORRER_SIN_AVANZAR`, `DESLIZARSE_SIN_CAMINAR`, `FLOTAR_GRAVEDAD_BAJA`, `SALTO_GRAVEDAD_REDUCIDA`, `CAMINAR_EN_EL_AIRE`, `CALLE_INTERMINABLE`.

## Validación Previa Obligatoria
```python
import guion_declarativo as gd
guion, reporte = gd.cargar_y_validar_guion("episodios/ep04.json")
# Verifica IDs de personajes, escenarios, estilos, cámaras, vestuarios, acciones, transiciones y tiempos.
```
