"""
Genera el audio maestro (~40s) y tiempos exactos del Episodio Piloto: "La Escalade de la Valeria"
Usa Chatterbox es-MX (ResembleAI/Chatterbox-Multilingual-es-mx-latam) + pitch/timbre temporal
para los personajes masculinos y es-MX-DaliaNeural para Valeria, mezclado con ambiente CDMX.
Salida:
  - assets/piloto_master.wav
  - assets/piloto_tiempos.json
"""

import json
import math
import random
import struct
import subprocess
import sys
import wave
from pathlib import Path

PROJ = Path(__file__).parent
ASSETS = PROJ / "assets"
TMP = ASSETS / "_tmp_piloto_audio"
TMP.mkdir(parents=True, exist_ok=True)
EDGE_TTS = r"C:\Users\jaque\AppData\Local\Python\pythoncore-3.15-64\Scripts\edge-tts.exe"

if str(PROJ) not in sys.path:
    sys.path.insert(0, str(PROJ))

import generar_voz_chatterbox as gvc

# Guion piloto (~38-42s) — 6 tomas mostrando toda la Colonia San Judas del Sur
LINES = [
    {"id": "L1", "toma": "T1", "personaje": "BRIAN", "texto": "A ver, chavos, sean honestos... ¿en toda la colonia hay alguien con mejor nave que mi motoneta?", "pausa_post": 0.35, "karaoke_hi": ["HONESTOS", "COLONIA", "MOTONETA"]},
    {"id": "L2", "toma": "T1", "personaje": "KEVIN", "texto": "Pues la neta no, Brian, sí te quedó bien chida.", "pausa_post": 0.30, "karaoke_hi": ["NETA", "CHIDA"]},
    {"id": "L3", "toma": "T2", "personaje": "MIKE", "texto": "No manches, Brian, date la vuelta tantito y mira allá por la cancha.", "pausa_post": 0.35, "karaoke_hi": ["VUELTA", "CANCHA"]},
    {"id": "L4", "toma": "T3", "personaje": "VALERIA", "texto": "Ay, permiso, niños, que voy a sacar la camioneta y no me vayan a rayar el rin.", "pausa_post": 0.40, "karaoke_hi": ["NIÑOS", "CAMIONETA", "RIN"]},
    {"id": "L5", "toma": "T4", "personaje": "KEVIN", "texto": "Uy... esa sí es nave, güey.", "pausa_post": 0.25, "karaoke_hi": ["NAVE"]},
    {"id": "L6", "toma": "T4", "personaje": "BRIAN", "texto": "Puro gasto en gasolina, compa... la mía cabe hasta en el callejón.", "pausa_post": 0.35, "karaoke_hi": ["GASOLINA", "CALLEJÓN"]},
    {"id": "L7", "toma": "T5", "personaje": "DON_BETO", "texto": "La vida es como el tráfico de la ciudad, mijo... unos en camioneta y otros aquí en la fogata.", "pausa_post": 0.45, "karaoke_hi": ["TRÁFICO", "CAMIONETA", "FOGATA"]},
    {"id": "L8", "toma": "T6", "personaje": "BRIAN", "texto": "Bueno... al menos a mí no me cobran pensión. ¿O sí?", "pausa_post": 1.20, "karaoke_hi": ["PENSIÓN"]},
]


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def trim_and_pitch(src: Path, dst: Path, pitch_factor: float = 1.0, rate: float = 1.0):
    """Recorta silencios extremos, ajusta timbre temporal y normaliza a 44.1kHz mono 16-bit."""
    sr_new = int(24000 * pitch_factor)
    atempo = max(0.5, min(2.0, rate / pitch_factor))
    af = (
        f"silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,areverse,"
        f"asetrate={sr_new},aresample=44100,atempo={atempo:.4f},"
        f"loudnorm=I=-15:TP=-1.5:LRA=11"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", "-af", af, str(dst)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gen_chatterbox_validado(model, texto: str, ref_path: Path, out_raw: Path, exag=0.60, cfg=0.65):
    """Valida duracion (~13 chars/s) y reintenta con distinta semilla si se pasa o balbucea."""
    import torch
    import soundfile as sf
    expected = max(1.4, len(texto) / 13.0)
    best_path = None
    best_err = 999.0
    for attempt in range(5):
        torch.manual_seed(100 + attempt * 17)
        wav = model.generate(
            texto, language_id="es", audio_prompt_path=str(ref_path),
            exaggeration=exag, cfg_weight=cfg,
        )
        arr = wav.squeeze(0).detach().cpu().numpy()
        dur = len(arr) / float(model.sr)
        err = abs(dur - expected) / expected
        tmp_try = out_raw.with_suffix(f".try{attempt}.wav")
        sf.write(str(tmp_try), arr, model.sr)
        if err < best_err:
            best_err = err
            best_path = tmp_try
        if 0.55 * expected <= dur <= 1.55 * expected:
            break
    best_path.replace(out_raw)
    for f in out_raw.parent.glob(out_raw.stem + ".try*.wav"):
        f.unlink(missing_ok=True)


def main():
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = gvc.load_chatterbox_mx(device=device, use_mx=True)
    ref_wav = ASSETS / "mi_voz.wav"

    # Perfiles temporales de pitch/ritmo mientras graban voces reales mañana
    pitch_map = {
        "BRIAN": (1.06, 1.04),     # preadolescente agil
        "KEVIN": (1.20, 1.08),     # mas agudo y rapido
        "MIKE": (0.94, 1.00),      # un poco mas relajado/grave
        "DON_BETO": (0.82, 0.92),  # señor mayor pausado y grave
    }

    clips = []
    cur_t = 0.45  # aire inicial para gancho visual
    for item in LINES:
        lid = item["id"]
        pers = item["personaje"]
        raw = TMP / f"{lid}_raw.wav"
        clean = TMP / f"{lid}.wav"
        if pers == "VALERIA":
            mp3 = TMP / f"{lid}.mp3"
            subprocess.run([
                EDGE_TTS, "--voice", "es-MX-DaliaNeural",
                "--rate", "+4%", "--pitch", "+12Hz",
                "--text", item["texto"], "--write-media", str(mp3),
            ], check=True)
            trim_and_pitch(mp3, clean, pitch_factor=1.0, rate=1.0)
        else:
            gen_chatterbox_validado(model, item["texto"], ref_wav, raw, exag=0.62, cfg=0.65)
            pf, rt = pitch_map[pers]
            trim_and_pitch(raw, clean, pitch_factor=pf, rate=rt)

        dur = wav_duration(clean)
        entry = {
            **item,
            "file": str(clean),
            "start": round(cur_t, 3),
            "end": round(cur_t + dur, 3),
            "dur": round(dur, 3),
        }
        clips.append(entry)
        print(f"  {lid} [{pers}] {entry['start']:.2f}s -> {entry['end']:.2f}s ({dur:.2f}s)")
        cur_t += dur + item["pausa_post"]

    total_dur = round(cur_t + 0.4, 3)

    # Calcular rangos exactos por toma (T1..T6)
    tomas = {}
    for tname in ("T1", "T2", "T3", "T4", "T5", "T6"):
        t_clips = [c for c in clips if c["toma"] == tname]
        tomas[tname] = {
            "start": t_clips[0]["start"] if tname != "T1" else 0.0,
            "end": round(t_clips[-1]["end"] + t_clips[-1]["pausa_post"], 3),
        }
    tomas["T6"]["end"] = total_dur

    # Mezclar master WAV: ambiente CDMX + cumbia suave + crepitar fogata en T5 + silencio en cierre T6 + voces
    sr = 44100
    n_tot = int(total_dur * sr)
    mix = [0.0] * n_tot
    rng = random.Random(42)
    lp = 0.0
    t5_s, t5_e = tomas["T5"]["start"], tomas["T5"]["end"]
    t6_s = tomas["T6"]["start"]
    for i in range(n_tot):
        t = i / sr
        w = rng.uniform(-1.0, 1.0)
        lp = 0.96 * lp + 0.04 * w
        amb = lp * 0.08
        # Cumbia instrumental muy bajita de fondo; baja en T5 (fogata) y pausa breve al final
        env_m = 0.14 if (t < t5_s or t > t5_e) else 0.05
        if t > total_dur - 1.5:
            env_m = 0.03
        beat = (t * 1.72) % 1.0
        bass_f = 98.0 if int(t * 1.72) % 2 == 0 else 130.8
        bass = math.sin(2 * math.pi * bass_f * t) * math.exp(-beat * 6.0) * env_m
        guiro = w * (0.025 * env_m / 0.14 if (0.45 < beat < 0.56) else 0.0)
        # Crepitar suave de fogata durante T5
        fire = (w * 0.12 if rng.random() < 0.008 else lp * 0.04) if (t5_s <= t <= t5_e) else 0.0
        # Claxon lejano breve en T1
        horn = (math.sin(2 * math.pi * 415 * t) * 0.035) if (1.8 < t < 1.95) else 0.0
        mix[i] = amb + bass + guiro + fire + horn

    # Superponer voces limpias al 92% de volumen
    for c in clips:
        with wave.open(c["file"], "rb") as wf:
            raw_b = wf.readframes(wf.getnframes())
            samples = struct.unpack("<" + "h" * (len(raw_b) // 2), raw_b)
        off = int(c["start"] * sr)
        for k, s in enumerate(samples):
            if off + k < n_tot:
                mix[off + k] += (s / 32768.0) * 0.92

    # Fade out final y guardar WAV maestro
    out_wav = ASSETS / "piloto_master.wav"
    pcm = []
    for i, v in enumerate(mix):
        t = i / sr
        fade = min(1.0, t / 0.12) * min(1.0, (total_dur - t) / 0.30)
        v = max(-0.96, min(0.96, v * fade))
        pcm.append(int(v * 32767))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack("<" + "h" * len(pcm), *pcm))

    meta = {"total_dur": total_dur, "fps": 30, "total_frames": int(math.ceil(total_dur * 30)), "tomas": tomas, "clips": clips}
    out_json = ASSETS / "piloto_tiempos.json"
    out_json.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nOK! Audio piloto maestro: {out_wav} ({total_dur:.2f}s | {meta['total_frames']} frames)")


if __name__ == "__main__":
    main()
