"""
Reproduccion controlada sobre V5.0.3 de los dos hallazgos de EB-A-0005 (EB-T-0003 C2):
  1. Limpieza fallida o parcial en preparar_frames_dir() (rmtree ignorado / bloqueo real de archivo en Windows):
     deja frame_0001.png antiguo valido mientras reescribe frames_meta.json con el hash nuevo.
  2. Dependencia visual omitida (personajes/build_lineup.py) en compute_engine_fingerprint() y calcular_hash_toma():
     al simular un cambio de digest en build_lineup.py, ni la huella del motor ni el hash de la toma cambian.

Opera exclusivamente en coordinacion/evidencias/EB-T-0003/r01/e02/antigravity/reproduccion_v503/.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image
from motor_v5 import __version__ as MOTOR_VERSION
from motor_v5 import entorno as env
from motor_v5 import gestor_cache as gc

EVID_DIR = Path(__file__).resolve().parent
REPRO_DIR = EVID_DIR / "reproduccion_v503"


def _make_valid_png(path: Path, color: tuple[int, int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (540, 960), color)
    im.save(path, format="PNG")


def main() -> int:
    if REPRO_DIR.exists():
        shutil.rmtree(REPRO_DIR)
    REPRO_DIR.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1a. Repro estilo Codex: shutil.rmtree silenciosamente no borra nada
    # ------------------------------------------------------------------
    d1a = REPRO_DIR / "locktest_mock_rmtree"
    d1a.mkdir(parents=True, exist_ok=True)
    cache1a = gc.GestorCache(d1a)
    fd1a = cache1a.shot_frames_dir("A02", "preview")
    png1a = fd1a / "frame_0001.png"
    _make_valid_png(png1a, (200, 40, 40))

    with patch.object(shutil, "rmtree", return_value=None):
        ret_dir, purgado, motivo = cache1a.preparar_frames_dir("A02", "new_hash_001", "preview", 30, True, {"hash": "old_hash_001"})
    meta1a = env.read_json(fd1a / "frames_meta.json")
    png1a_valid = gc.validar_png_integro(png1a, (540, 960))
    repro1a_ok = (ret_dir.resolve() == fd1a.resolve()) and png1a_valid and (meta1a.get("hash") == "new_hash_001")

    # ------------------------------------------------------------------
    # 1b. Repro real en Windows (sin mocks): bloqueo real de archivo + retirada parcial
    # ------------------------------------------------------------------
    d1b = REPRO_DIR / "locktest_real_windows_partial"
    d1b.mkdir(parents=True, exist_ok=True)
    cache1b = gc.GestorCache(d1b)
    fd1b = cache1b.shot_frames_dir("A02", "preview")
    png1b_locked = fd1b / "frame_0001.png"
    png1b_free = fd1b / "frame_0002.png"
    _make_valid_png(png1b_locked, (200, 40, 40))
    _make_valid_png(png1b_free, (200, 40, 40))

    # Abrir sin permiso de borrado compartido en Windows (CreateFileW con FILE_SHARE_READ solamente)
    # o simplemente mantener archivo abierto en modo 'rb' en Python en Windows impide unlink()!
    with png1b_locked.open("rb"):
        ret_dir_b, purgado_b, motivo_b = cache1b.preparar_frames_dir("A02", "new_hash_002", "preview", 30, True, {"hash": "old_hash_002"})
        free_removed = not png1b_free.exists()
        locked_still_exists = png1b_locked.exists()
    meta1b = env.read_json(fd1b / "frames_meta.json")
    locked_valid = gc.validar_png_integro(png1b_locked, (540, 960))
    repro1b_ok = (ret_dir_b.resolve() == fd1b.resolve()) and free_removed and locked_still_exists and locked_valid and (meta1b.get("hash") == "new_hash_002")

    # ------------------------------------------------------------------
    # 2. Repro dependencia visual omitida: personajes/build_lineup.py
    # ------------------------------------------------------------------
    orig_sha = env.sha256_file
    fp_antes = env.compute_engine_fingerprint()
    with patch.object(env, "sha256_file", side_effect=lambda p: ("0" * 64) if Path(p).name == "build_lineup.py" else orig_sha(p)):
        fp_despues = env.compute_engine_fingerprint()
    repro2_ok = (fp_antes == fp_despues)

    resumen = {
        "version_motor": MOTOR_VERSION,
        "repro_1a_mock_rmtree_stamps_new_hash_over_stale_png": {
            "bug_reproducido": repro1a_ok,
            "returned_same_dir": (ret_dir.resolve() == fd1a.resolve()),
            "purgado_reportado": purgado,
            "motivo": motivo,
            "stale_png_integro": png1a_valid,
            "meta_hash_escrito": meta1a.get("hash"),
        },
        "repro_1b_real_windows_partial_lock": {
            "bug_reproducido": repro1b_ok,
            "returned_same_dir": (ret_dir_b.resolve() == fd1b.resolve()),
            "purgado_reportado": purgado_b,
            "motivo": motivo_b,
            "frame_0002_eliminado_parcialmente": free_removed,
            "frame_0001_bloqueado_sobrevivio": locked_still_exists,
            "frame_0001_integro": locked_valid,
            "meta_hash_escrito_en_dir_contaminado": meta1b.get("hash"),
        },
        "repro_2_build_lineup_omitido_de_fingerprint": {
            "bug_reproducido": repro2_ok,
            "fp_antes": fp_antes,
            "fp_despues_sim_build_lineup": fp_despues,
        },
    }
    env.write_json(REPRO_DIR / "resumen_reproduccion_v503.json", resumen)
    print(f"[REPRO V5.0.3 EB-T-0003 e02] 1a={repro1a_ok} 1b={repro1b_ok} 2={repro2_ok} (fp={fp_antes}=={fp_despues})")
    return 0 if (repro1a_ok and repro1b_ok and repro2_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
