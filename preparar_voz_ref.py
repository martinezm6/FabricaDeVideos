"""
Limpia y normaliza cualquier nota de voz o grabacion (WhatsApp .ogg/.m4a/.mp3/.wav)
de familiares o actuaciones y la guarda lista para clonar en assets/voces_ref/<nombre>.wav

Uso:
    python preparar_voz_ref.py ruta/al/audio.m4a kevin
"""
import subprocess
import sys
from pathlib import Path

REF_DIR = Path(__file__).parent / "assets" / "voces_ref"
REF_DIR.mkdir(parents=True, exist_ok=True)


def main():
    if len(sys.argv) < 3:
        print("Uso: python preparar_voz_ref.py <archivo_entrada> <nombre_personaje>")
        sys.exit(1)
    src = Path(sys.argv[1])
    name = sys.argv[2].lower().strip()
    dst = REF_DIR / f"{name}.wav"
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-ac", "1", "-ar", "24000",
        "-af", "highpass=f=80,silenceremove=start_periods=1:start_silence=0.1:start_threshold=-40dB,loudnorm=I=-16:TP=-1.5:LRA=11",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
    print(f"OK! Referencia lista en: {dst}")


if __name__ == "__main__":
    main()
