# BIBLIA DE HUMOR, SÁTIRA Y DIRECCIÓN CREATIVA v4.0 — "EL BRIAN"

> **Referencia narrativa general:** Mecanismos de comedia satírica irreverente (al estilo *South Park*, *Family Guy*, *Los Simpson* y la comedia ácida mexicana), desarrollados con personajes, situaciones, diseños y cultura 100% originales de la Ciudad de México.
> **Contraste visual clave:** Mantener estrictamente la estética 3D low-poly/mid-poly facetada e inocente de los personajes para potenciar el contraste cómico frente a sus diálogos, contradicciones y comportamientos absurdos.

---

## 1. Espectro Creativo Oficial
El universo de **El Brian** está preparado para producir:
- **Comedia de barrio:** chismes, pleitos de banqueta, fiados negados, futbol en pavimento con baches, filas de tortillas, vecindad.
- **Sátira política y burocrática:** partidos ficticios (`MPT`, `PBC`, `PFA`), inauguraciones absurdas de obras inexistentes, promesas de "Segunda Etapa", encuestas manipuladas, trámites eternos.
- **Crítica social y económica:** gentrificación, coaches motivacionales vendehumo, influencers de barrio, cadenas falsas de WhatsApp, inflación, emprendimientos turbios escolares.
- **Humor negro, absurdo, incómodo, sarcasmo e ironía:** personajes moralmente cuestionables, egoístas, mentirosos improvisados, adultos imperfectos y familias disfuncionales.
- **Groserías naturales del español mexicano:** integradas orgánicamente según `nivel_de_groserias` de cada personaje en [PERSONALIDADES_PERSONAJES.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/PERSONALIDADES_PERSONAJES.json), con subtítulos configurables (`sin_censura` / `asteriscos` / `beep_tag` en `preparacion_voces_v4.py`).
- **Rupturas de la cuarta pared y meta-comedia:** chistes sobre presupuesto de render, subtítulos, HUD, modo wireframe temporal y encuentros con versiones low-poly (`cuarta_pared.py`).
- **Estructuras narrativas libres:** historias sin moraleja obligatoria, finales abruptos, finales anticlimáticos, consecuencias persistentes entre episodios (`CONTINUIDAD_EPISODIOS.json`).

## 2. Reglas de Oro del Tono
1. **No obligar a aprender una lección:** Los protagonistas pueden terminar igual de necios o peor que al inicio del capítulo.
2. **El humor físico es caricaturesco:** Tropezones, balonazos, resbalones y golpes con puertas son estilizados y sin gore ni lesiones gráficas.
3. **Política y marcas siempre ficticias:** Usar políticos originales (`LicTrujillo`), partidos ficticios (`MPT`, `PBC`, `PFA`) y uniformes/medios originales sin depender de figuras reales ni marcas registradas.
4. **Apariencia infantil apropiada:** Los menores conservan vestuario y proporciones acordes a su edad oficial; la irreverencia nace de la sátira, los diálogos, la ambición absurda y el contraste con el mundo adulto.
5. **Silencio > sobre-efectos:** No llenar cada línea de FX; muchas veces un silencio incómodo (`pausa_incomoda`) y una mirada muerta a cámara (`camara_post_estupidez`) son más graciosos que diez animaciones.

## 3. Motores de Comedia Disponibles
| Recurso | Módulo | Uso recomendado |
|---|---|---|
| Chistes de corte (Cutaways) | `personajes/cutaways_comedia.py` | Contradecir una mentira, exagerar un recuerdo o cortar a una escena absurda de 1–20 s con regreso exacto |
| Chistes de fondo persistentes | `personajes/gags_fondo.py` | 13 gags secundarios (bache creciente, cubetas, estacionamiento eterno, bici desvalijada) |
| Sátira gráfica dinámica | `personajes/satira_grafica.py` | Lonas de obra, periódicos ficticios, gráficas manipuladas, redes sociales, boletas |
| Ruptura de 4ta pared | `personajes/cuarta_pared.py` | Señalar subtítulos/UI, modo wireframe temporal, revelar estudio vacío, encuentro low-poly |
| Ritmo cómico programable | `personajes/ritmo_comico.py` | Pausas incómodas, reacción tardía, corte 2 frames después de palabra clave, post-créditos |
| Personalidades 48 campos | `PERSONALIDADES_PERSONAJES.json` | Cada personaje reacciona distinto ante el mismo evento (ver Prueba L) |
