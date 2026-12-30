"""Extrae fonemas reales con Rhubarb Lip Sync para todas las lineas de assets/piloto_tiempos.json."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
PROJ = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lipsync_rhubarb as lr


def main():
    meta = json.loads((PROJ / "assets" / "piloto_tiempos.json").read_text(encoding="utf-8"))
    master = PROJ / "assets" / "piloto_master.wav"
    tmp = PROJ / "assets" / "_tmp_ls"
    tmp.mkdir(exist_ok=True)
    out = {}
    for c in meta["clips"]:
        seg = tmp / f"{c['id']}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(c["start"]), "-t", str(c["dur"]), "-i", str(master), "-ac", "1", "-ar", "24000", str(seg)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        cues = lr.analyze_wav(seg, recognizer="phonetic")
        out[c["id"]] = {"personaje": c["personaje"], "start": c["start"], "end": c["end"], "cues": cues}
        print(f"  {c['id']} [{c['personaje']}]: {len(cues)} fonemas")
    (PROJ / "assets" / "piloto_lipsync.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print("OK! assets/piloto_lipsync.json listo.")


if __name__ == "__main__":
    main()
