"""
Ensambla el Episodio Coral "El Dia Que Se Fue la Luz en la Colonia" (1080x1920 @ 30fps)
usando los timestamps EXACTOS PALABRA POR PALABRA de Faster-Whisper (assets/apagon_whisper.json)
para karaoke al milisegundo en margenes seguros (>250px arriba / >400px abajo).
Salida: reel_el_apagon_colonia.mp4
"""

import json
import shutil
import subprocess
from pathlib import Path

PROJ = Path(__file__).parent
ASSETS = PROJ / "assets"
FRAMES_DIR = PROJ / "personajes" / "_tmp_apagon_frames"
AUDIO_WAV = ASSETS / "apagon_master.wav"
TIEMPOS_JSON = ASSETS / "apagon_tiempos.json"
WHISPER_JSON = ASSETS / "apagon_whisper.json"
ASS_FILE = ASSETS / "apagon_karaoke.ass"
OUT_MP4 = PROJ / "reel_el_apagon_colonia.mp4"


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def build_whisper_karaoke_ass(meta: dict, w_lines: list[dict], ass_path: Path):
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
    events = [
        f"Dialogue: 0,{ass_time(0.1)},{ass_time(3.4)},Gancho,,0,0,0,,Cuando se va la {{\\c&H33D6FF&}}LUZ{{\\c&HFFFFFF&}} en tu colonia"
    ]

    # Agrupar palabras de Whisper de 3 en 3 iluminando la palabra activa exactamente en su timestamp!
    for line in w_lines:
        words = line.get("words", [])
        if not words:
            continue
        chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
        for ch in chunks:
            for active_idx, aw in enumerate(ch):
                st = aw["start"]
                en = ch[active_idx + 1]["start"] if active_idx + 1 < len(ch) else aw["end"]
                if en <= st + 0.04:
                    en = st + 0.12
                rendered = []
                for j, w in enumerate(ch):
                    txt = w["word"].upper() if (j == active_idx or w.get("hi")) else w["word"]
                    if j == active_idx:
                        rendered.append(f"{{\\c&H33D6FF&}}{txt}{{\\c&HFFFFFF&}}")
                    else:
                        rendered.append(txt)
                events.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Karaoke,,0,0,0,,{' '.join(rendered)}")

    tot = meta["total_dur"]
    events.append(f"Dialogue: 0,{ass_time(tot - 2.2)},{ass_time(tot - 0.1)},CTA,,0,0,0,,¿A qué vecino te pareces {{\\c&H33D6FF&}}MÁS{{\\c&HFFFFFF&}}?")
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def main():
    meta = json.loads(TIEMPOS_JSON.read_text(encoding="utf-8"))
    w_lines = json.loads(WHISPER_JSON.read_text(encoding="utf-8"))
    build_whisper_karaoke_ass(meta, w_lines, ASS_FILE)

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
    shutil.rmtree(FRAMES_DIR, ignore_errors=True)
    print(f"OK! Episodio Coral ensamblado en: {OUT_MP4}")


if __name__ == "__main__":
    main()
