"""
Sistema oficial de Chistes de Corte (Cutaways) v4.0 para "El Brian".
Inspirado en los mecanismos narrativos de comedia satirica (interrupcion repentina
para mostrar una escena absurda/contradictoria y regreso exacto al instante original).

Construido sobre universos_temporales.RealidadTemporal + escenarios_v4 +
estilos_narrativos + transiciones_narrativas:
  - Soporta duraciones de 1 a 20+ segundos
  - Escenarios distintos bajo demanda (se eliminan al terminar el cutaway)
  - Vestuario temporal, clones, cambios de estilo visual y epoca
  - Anidable dentro de suenos o recuerdos
  - Regreso 100% exacto a la escena principal (cero filtracion de ropa/props/camara)
  - Persistencia opcional de consecuencias si se declara explicitamente
"""

import universos_temporales as ut
import estilos_narrativos as est
import escenarios_v4 as esc4


class CutawayComedia:
    """
    Context manager para ejecutar un chiste de corte limpio y reversible.

    Uso:
        with CutawayComedia("mentira_brian", scene=scene, escenario="mansion_lujo",
                            estilo="FANTASIA_EPICA", ocultar_colonia=True) as cw:
            # construir/animar cutaway en cw.origin
            ...
        # Al salir: el escenario temporal se destruye y la escena principal regresa exacta!
    """

    def __init__(
        self,
        nombre: str,
        scene=None,
        escenario: str | None = None,
        estilo: str | None = None,
        origin=(120.0, 120.0, 0.0),
        ocultar_objetos: list | None = None,
        seed: int | None = None,
        consecuencias_persistentes: dict | None = None,
    ):
        self.nombre = nombre
        self.scene = scene
        self.escenario_id = escenario
        self.estilo = estilo
        self.origin = origin
        self.ocultar_objetos = ocultar_objetos or []
        self.seed = seed
        self.consecuencias_persistentes = consecuencias_persistentes or {}
        self._rt = None
        self._esc_col = None
        self._esc_root = None
        self.anchors = {"centro": origin}
        self._hidden_prev = []

    def __enter__(self):
        self._rt = ut.RealidadTemporal(f"CUTAWAY_{self.nombre}", scene=self.scene, seed=self.seed)
        self._rt.__enter__()
        ut.registrar_excepcion_narrativa("CUTAWAY_COMEDIA", f"{self.nombre} (esc={self.escenario_id}, est={self.estilo})")

        for ob in self.ocultar_objetos:
            if ob is None:
                continue
            self._hidden_prev.append((ob, ob.hide_viewport, ob.hide_render))
            ob.hide_viewport = True
            ob.hide_render = True

        if self.escenario_id:
            self._esc_col, self._esc_root, self.anchors = esc4.load_escenario(self.escenario_id, origin=self.origin)
            self._rt._extra_collections.append(self._esc_col.name)

        if self.estilo and self.estilo != "REALIDAD":
            est.aplicar_estilo_narrativo(self.scene, self.estilo, subject_loc=self.origin)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._esc_col is not None:
            try:
                esc4.unload_escenario(self._esc_col)
            except Exception:
                pass
        for ob, hv, hr in reversed(self._hidden_prev):
            try:
                ob.hide_viewport = hv
                ob.hide_render = hr
            except Exception:
                pass
        if self._rt is not None:
            self._rt.__exit__(exc_type, exc_val, exc_tb)
        return False


def insertar_cutaway_en_secuencia(
    clip_antes,
    clip_cutaway,
    clip_despues,
    out_mp4,
    trans_entrada="corte_abrupto_comico",
    trans_salida="corte_abrupto_comico",
):
    """Inserta un clip de cutaway entre dos mitades de la escena principal usando transiciones_narrativas."""
    import transiciones_narrativas as trn
    return trn.ensamblar_secuencia_con_transiciones(
        [clip_antes, clip_cutaway, clip_despues],
        [trans_entrada, trans_salida],
        out_mp4,
    )
