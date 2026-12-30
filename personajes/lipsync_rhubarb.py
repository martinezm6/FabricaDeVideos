"""
Helper de Lip-Sync real por fonemas usando Rhubarb Lip Sync (local, open-source).
Convierte cualquier archivo .wav en una curva exacta de apertura de boca (0.0..1.0)
lista para pasar al parametro talk_open de rig_vivo.apply_living_frame().

Uso:
    import lipsync_rhubarb
    cues = lipsync_rhubarb.analyze_wav("assets/linea1.wav")
    mouth_open = lipsync_rhubarb.mouth_open_at(cues, t_local)
"""

import json
import subprocess
from pathlib import Path

TOOLS_DIR = Path(__file__).parent.parent / "tools"

# Mapeo de formas de boca Rhubarb (A..H, X) a apertura visual de boca (0.0..1.0)
SHAPE_OPEN = {
    "X": 0.00,  # silencio / boca cerrada
    "A": 0.05,  # P, B, M (labios juntos)
    "B": 0.28,  # consonantes cerradas (K, S, T, N)
    "C": 0.58,  # vocales medias (E, EH)
    "D": 1.00,  # vocal abierta (A)
    "E": 0.72,  # vocal redondeada (O)
    "F": 0.42,  # U, W
    "G": 0.22,  # F, V
    "H": 0.48,  # L
}


def find_rhubarb() -> Path:
    exes = list(TOOLS_DIR.rglob("rhubarb.exe"))
    if not exes:
        raise FileNotFoundError(f"No se encontro rhubarb.exe dentro de {TOOLS_DIR}")
    return exes[0]


def analyze_wav(wav_path: str | Path, recognizer: str = "phonetic") -> list[dict]:
    """Ejecuta Rhubarb sobre un .wav (recognizer='phonetic' funciona excelente en español)."""
    exe = find_rhubarb()
    cmd = [str(exe), "-r", recognizer, "-f", "json", str(wav_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    return data.get("mouthCues", [])


def mouth_open_at(cues: list[dict], t: float) -> float:
    """Devuelve la apertura de boca (0.0..1.0) exacta en el instante t (segundos)."""
    for c in cues:
        if c["start"] <= t <= c["end"]:
            return SHAPE_OPEN.get(c["value"], 0.0)
    return 0.0


def mouth_shape_at(cues: list[dict], t: float) -> str:
    """Devuelve la forma exacta de fonema Rhubarb ('A'..'H' o 'X') en el instante t."""
    for c in cues:
        if c["start"] <= t <= c["end"]:
            return c["value"]
    return "X"
