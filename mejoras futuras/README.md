# El Brian · Mejoras futuras

**Pendiente por decisión de Manuel.** Retomar únicamente cuando Manuel lo indique. La prioridad actual sigue siendo Bajito. No hay investigación ni migración en curso.

## Objetivos

Reducir tiempos de render y mejorar calidad y fluidez de las animaciones. A largo plazo explorar independencia de Blender conservando el estilo facetado, los personajes y los guiones JSON. Las fases y versiones son propuestas, sin calendario aprobado.

## V5.1 · Rendimiento de Blender y EEVEE

Medir diálogo, movimiento y varias tomas en el mismo equipo con caché fría y caliente. Registrar tiempo total, segundos por cuadro, CPU, GPU, RAM y VRAM. Separar arranque, carga de escenas, rigs y materiales, shaders, animación, render, escritura de cuadros y montaje.

Probar Blender persistente, reutilización de escenas, ajustes de EEVEE, transferencias CPU/GPU y paralelismo. Comparar un cambio a la vez. Meta experimental del 30 % menos de tiempo total sin pérdida visual apreciable. Verificar continuidad, caché y reanudación. No es una mejora ya demostrada.

## V5.2 · Calidad y fluidez

Auditar lo existente a 30 fps antes de evaluar 60. Investigar interpolación, anticipación, inercia, mezcla de poses, respiración, expresiones, miradas, sincronía labial, cinemática inversa, contactos de manos y pies, movimientos secundarios y captura de movimiento. Evaluar la intención con y sin audio.

## V5.3 · Rust experimental

Si el perfil señala un cuello de botella en Python, comparar una función aislada en Rust mediante PyO3 o un proceso externo. Incluir costo de intercambio, mantenimiento y compatibilidad con Windows. Mantener Python y bpy como referencia. Cambiar de lenguaje por sí solo no acelera el trabajo de GPU.

## V6 · El Brian Studio

Explorar núcleo híbrido Rust y Python, interfaz opcional Tauri y renderizadores intercambiables con el mismo JSON. Comparar Blender EEVEE optimizado con Godot, Unreal Engine y Bevy con wgpu. Valorar fidelidad de rigs, materiales, iluminación y cámaras, además del costo de migración. Distinguir previsualización en tiempo real (33.3 ms por cuadro a 30 fps) de exportación final.

Blood queda para investigación secundaria. Revisar madurez y soporte de Windows cuando se retome.

## Al reanudar

Referencia al archivar V5.0.9. Codex revisa la versión vigente y diseña una prueba reproducible. Manuel decide el alcance. Antigravity mide tras recibir un encargo habilitado. Codex compara tiempos y calidad antes de recomendar cambios.
