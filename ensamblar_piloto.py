"""
Ensambla el Reel final del Episodio Piloto: "La Escalade de la Valeria" (1080x1920 @ 30fps)
con subtitulos estilo karaoke (bloques de 2-4 palabras, palabra clave en #FFD633) en margenes seguros
y limpia automaticamente los frames temporales.
Salida: reel_piloto_escalade.mp4
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).parent
ASSETS = PROJ / "assets"
IS_V2 = "--v2" in sys.argv
FRAMES_DIR = PROJ / "personajes" / ("_tmp_piloto_v2_frames" if IS_V2 else "_tmp_piloto_frames")
AUDIO_WAV = ASSETS / "piloto_master.wav"
TIEMPOS_JSON = ASSETS / "piloto_tiempos.json"
ASS_FILE = ASSETS / "piloto_karaoke.ass"
OUT_MP4 = PROJ / ("reel_piloto_escalade_v2.mp4" if IS_V2 else "reel_piloto_escalade.mp4")


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(meta: dict, ass_path: Path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Arial Black,68,&H00FFFFFF,&H0033D6FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,70,70,460,1
Style: Gancho,Arial Black,62,&H00FFFFFF,&H0033D6FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,8,70,70,290,1
Style: CTA,Arial Black,64,&H00FFFFFF,&H0033D6FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,70,70,460,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    # Gancho inicial arriba (margen seguro >250px -> 290px) durante los primeros 3.5s
    events.append(f"Dialogue: 0,{ass_time(0.1)},{ass_time(3.5)},Gancho,,0,0,0,,Cuando te crees el {{\\c&H33D6FF&}}DUEÑO{{\\c&HFFFFFF&}} de la cuadra")

    # Subtitulos karaoke sincronizados en bloques de 3 palabras (margen seguro >400px -> 460px)
    for c in meta["clips"]:
        words = c["texto"].split()
        hi_set = {h.upper() for h in c.get("karaoke_hi", [])}
        chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
        dur = max(0.3, c["end"] - c["start"])
        step = dur / max(1, len(chunks))
        for idx, ch in enumerate(chunks):
            st = c["start"] + idx * step
            en = st + step
            styled = []
            for w in ch:
                clean_w = w.strip(".,¿?¡!...").upper()
                if clean_w in hi_set:
                    styled.append(f"{{\\c&H33D6FF&}}{w.upper()}{{\\c&HFFFFFF&}}")
                else:
                    styled.append(w)
            events.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Karaoke,,0,0,0,,{' '.join(styled)}")

    # CTA final en los ultimos 2.2s
    tot = meta["total_dur"]
    events.append(f"Dialogue: 0,{ass_time(tot - 2.2)},{ass_time(tot - 0.1)},CTA,,0,0,0,,¿Motoneta tuneada o {{\\c&H33D6FF&}}ESCALADE{{\\c&HFFFFFF&}}?")

    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def main():
    meta = json.loads(TIEMPOS_JSON.read_text(encoding="utf-8"))
    build_ass(meta, ASS_FILE)

    # Ruta ASS escapada para filtro ffmpeg en Windows
    ass_esc = str(ASS_FILE).replace("\\", "/").replace(":", "\\:")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", "30",
        "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-i", str(AUDIO_WAV),
        "-vf", f"ass='{ass_esc}'",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(OUT_MP4),
    ]
    subprocess.run(cmd, check=True)
    # Limpieza automatica de temporales
    shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    shutil.rmtree(ASSETS / "_tmp_piloto_audio", ignore_errors=True)
    print(f"OK! Reel piloto ensamblado en: {OUT_MP4}")


if __name__ == "__main__":
    main()
