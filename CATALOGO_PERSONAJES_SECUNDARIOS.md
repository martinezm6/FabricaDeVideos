# CATÁLOGO DE NUEVOS PERSONAJES SECUNDARIOS PARA SÁTIRA v4.0 — "EL BRIAN"

> **Módulo:** `personajes/build_satiricos_10.py` (integrado en `estudio_showcase.build_character()` y `rig_vivo.py` v2.1).  
> **Estado:** 10 personajes nuevos implementados con coherencia estética 100% low-poly/mid-poly facetada y perfiles de 48 campos en [PERSONALIDADES_PERSONAJES.json](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/PERSONALIDADES_PERSONAJES.json).  
> **Regla de viviendas:** No alteran las 94 viviendas oficiales de `universo_canon.json`; usan inmuebles disponibles o ubicaciones temporales.  
> **Validación visual:** [validacion_P_nuevos_personajes.mp4](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/validacion_P_nuevos_personajes.mp4) · [comparativa_satiricos_10.png](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/comparativa_satiricos_10.png) · [comparativa_satiricos_vs_elenco.png](file:///C:/Users/jaque/OneDrive/Desktop/ANTIGRAVITY/fabrica-videos/comparativa_satiricos_vs_elenco.png).

| # | ID | Nombre / Apodo | Edad | Escala | Ocupación / Rol satírico | Objetos distintivos | Ubicación habitual |
|---:|---|---|---:|---:|---|---|---|
| 1 | `LicTrujillo` | Licenciado Aurelio Trujillo | 48 | `1.12` | Político local ficticio (*MPT*) | `carpeta`, `tijeras_gigantes`, pin MPT | Ubicación temporal (Alcaldía / Templetes) |
| 2 | `ElMaster` | Sebastián "El Máster" Morales | 31 | `1.10` | Supuesto empresario y coach vendehumo | Reloj dorado gigante, `microfono`, `celular`, lentes | Ubicación temporal (Cafés / Auditorios) |
| 3 | `DonaConchita` | Concepción "Doña Conchita" Vargas | 58 | `0.98` | Administradora del grupo vecinal WhatsApp | `celular`, lentes, `bolsa_mandado` | `CASA_AV01_219` (disponible) |
| 4 | `OficialRamirez` | Oficial Arnulfo Ramírez | 44 | `1.12` | Policía ficticio de la colonia (sin insignias reales) | Uniforme ficticio, radio, `libreta`, `patrulla_ficticia` | Ubicación temporal (Patrulla / Av. Principal) |
| 5 | `BrandonFitness` | Brandon "El Fitness" Paredes | 23 | `1.14` | Influencer aficionado al gimnasio de barrio | `botella_agua`, `tripie`, `celular`, audífonos neón | `CASA_AV01_221` / `gimnasio_barrio` |
| 6 | `DonEustaquio` | Don Eustaquio Mondragón | 74 | `0.97` | Adulto mayor nostálgico ("en el 74...") | `periodico`, lentes, tirantes | `CASA_ZAP_112` (disponible) |
| 7 | `DonaCubetas` | Doña Herlinda "Doña Cubetas" | 56 | `1.00` | Vecina territorial que aparta toda la calle | `cubeta`, `escoba`, `silla_plegable`, `sombrilla` | `CASA_AV01_209` (disponible) |
| 8 | `ElLicenciado` | Primo Germán "El Licenciado" | 39 | `1.09` | Cursó 3 semestres de Derecho; demanda por todo | `portafolio`, documentos, lentes, corbata floja | `CASA_MAD_114` (disponible) |
| 9 | `ElRegio` | Mauricio "El Regio" Garza | 30 | `1.12` | Vecino recién llegado de Monterrey (carne asada) | Polo norteña, botas, `vaso`, asador | `CASA_AV01_223` (disponible) |
| 10 | `ElNomadaDigital` | Kyle "El Nómada Digital" | 29 | `1.13` | Extranjero remoto ("so authentic" vs ruido) | `laptop`, `mochila`, termo, `bicicleta` | `CASA_AV01_225` (disponible) |

## Generador de Personajes Incidentales (`personajes/generador_incidentales.py`)
Para multitudes y personajes de un solo episodio sin clones repetidos:
- **17 roles listos:** `vecino`, `cliente`, `estudiante`, `maestro`, `conductor`, `reportero`, `fotografo`, `funcionario`, `manifestante`, `comerciante`, `oficinista`, `turista`, `influencer`, `deportista`, `arbitro`, `trabajador`, `publico`.
- **Promoción a recurrente:** `promover_a_recurrente(spec, nombre_nuevo)` guarda el ADN paramétrico exacto para reutilizarlo en futuros episodios.
